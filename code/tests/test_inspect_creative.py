"""inspect_creative + agent through get_client(profile) with mock profiles. No API, no network."""
from __future__ import annotations

import json
import textwrap

import pytest

from agent import AGENT_PROFILE, run_agent_loop
from llm import ImagePart, Message, TextPart, get_client
from llm.mock_client import MockClient
from tools import inspect_creative, registry
from tools.dataset import dataset_dir
from tools.inspect_creative import VISION_PROFILE, VisionFindings, ffmpeg_exe, fmt_ts, pick_timestamps

pytestmark = pytest.mark.skipif(not (dataset_dir() / "ads.sqlite").exists(), reason="dataset not present")


def _ffmpeg_available() -> bool:
    try:
        ffmpeg_exe()
        return True
    except RuntimeError:
        return False


needs_ffmpeg = pytest.mark.skipif(not _ffmpeg_available(), reason="ffmpeg not installed (pip install imageio-ffmpeg)")


@pytest.fixture(autouse=True)
def mock_profiles(tmp_path, monkeypatch):
    cfg = tmp_path / "models.yaml"
    cfg.write_text(textwrap.dedent(f"""
        defaults: {{cache: false}}
        profiles:
          {AGENT_PROFILE}: {{provider: mock, model: agent-mock}}
          {VISION_PROFILE}: {{provider: mock, model: vision-mock}}
    """), encoding="utf-8")
    monkeypatch.setenv("LLM_CONFIG", str(cfg))


def vision_echo():
    """Mock vision model: one observation per labelled image it received."""
    seen: list[list[str]] = []

    def responder(messages, _tools, _opts):
        parts = messages[-1].content
        labels = [p.text.strip("[]") for p, nxt in zip(parts, parts[1:])
                  if isinstance(p, TextPart) and isinstance(nxt, ImagePart)]
        seen.append(labels)
        return MockClient.json(VisionFindings(
            observations=[{"reference": lab, "detail": f"frame {lab}"} for lab in labels],
            answer=f"Saw {len(labels)} visual(s)."))

    get_client(VISION_PROFILE).respond_with(responder)
    return seen


# ----------------------------------------------------------------------------- media kinds
def test_single_image_ad():
    seen = vision_echo()
    r = inspect_creative("ad_28", question="Is the offer visible?")
    assert r.media_kind == "image" and r.brand == "AT&T" and r.cta == "Shop Now"
    assert seen == [["image"]] and r.inspected == ["image"] and r.observations[0].reference == "image"
    sent = get_client(VISION_PROFILE).sent()
    assert sent[0].role == "system" and "Question: Is the offer visible?" in sent[1].content[-1].text
    assert get_client(VISION_PROFILE).calls[0]["response_schema"] is VisionFindings


def test_carousel_respects_max_frames_and_numbers_images():
    seen = vision_echo()
    r = inspect_creative("ad_36", max_frames=3)
    assert r.media_kind == "carousel" and seen == [["image 1/8", "image 2/8", "image 3/8"]]
    assert any("first 3 of 8" in x for x in r.limitations)


@needs_ffmpeg
def test_video_frames_at_requested_timestamps():
    seen = vision_echo()
    r = inspect_creative("ad_13", question="When does the phone appear?", timestamps_s=[3.0, 4.0])
    assert r.media_kind == "video" and r.video_duration_s and r.video_duration_s > 4
    assert seen == [["00:03.0", "00:04.0"]] and r.inspected == ["00:03.0", "00:04.0"]
    assert any("audio not analysed" in x for x in r.limitations)
    frames = [p for p in get_client(VISION_PROFILE).sent()[1].content if isinstance(p, ImagePart)]
    assert all(f.media_type == "image/jpeg" and len(f.data_b64) > 1000 for f in frames)


@needs_ffmpeg
def test_video_window_is_sampled_evenly():
    seen = vision_echo()
    inspect_creative("ad_13", window_start_s=0, window_end_s=3, max_frames=3)
    assert seen == [["00:00.5", "00:01.5", "00:02.5"]]


def test_text_only_ad_does_not_call_the_vision_model():
    vision_echo()
    r = inspect_creative("ad_12")
    assert r.media_kind == "text_only" and r.observations[0].reference == "copy"
    assert r.observations[1].detail == "Install Now" and get_client(VISION_PROFILE).calls == []


def test_unknown_ad():
    with pytest.raises(ValueError, match="Unknown ad_id"):
        inspect_creative("ad_99999")


def test_timestamp_helpers():
    assert fmt_ts(3) == "00:03.0" and fmt_ts(65.25) == "01:05.2"
    assert pick_timestamps(10, [12, 3, 3], None, None, 6) == [3, 9.95]  # clamped, deduped, sorted
    assert pick_timestamps(10, None, None, None, 2) == [2.5, 7.5]


# ----------------------------------------------------------------------------- agent + tool, both via profiles
def test_agent_profile_calls_inspect_creative_tool():
    seen = vision_echo()
    agent = get_client(AGENT_PROFILE).queue(
        MockClient.tool_call("inspect_creative", {"ad_id": "ad_28", "question": "What is the CTA?"}, call_id="t1"),
        MockClient.text("ad_28 asks shoppers to 'Shop Now'."))
    result = run_agent_loop(AGENT_PROFILE, [Message.user("Check ad_28's call to action.")], registry())

    assert result.final.text.startswith("ad_28") and result.tools_used == ["inspect_creative"] and seen == [["image"]]
    tool_msg = agent.sent(1)[-1]
    payload = json.loads(tool_msg.text)
    assert tool_msg.tool_call_id == "t1" and payload["ad_id"] == "ad_28" and payload["media_kind"] == "image"
    assert [t.name for t in agent.calls[0]["tools"]] == ["inspect_creative"]
    agent.assert_exhausted()


def test_tool_failure_is_reported_to_the_agent():
    agent = get_client(AGENT_PROFILE).queue(
        MockClient.tool_call("inspect_creative", {"ad_id": "ad_nope"}, call_id="t1"), MockClient.text("ok"))
    result = run_agent_loop(AGENT_PROFILE, [Message.user("x")], registry())
    assert result.trace[0].ok is False and "Unknown ad_id" in agent.sent(1)[-1].text


@needs_ffmpeg
def test_smoke_live_script_runs_end_to_end_with_mocks(monkeypatch, tmp_path, capsys):
    """Dry run of scripts/smoke_live.py against mock profiles so the script itself can't rot."""
    import importlib.util
    from pathlib import Path

    vision_echo()

    def agent_responder(messages, _tools, _opts):
        if messages[-1].role != "tool":
            return MockClient.tool_call("inspect_creative", {"ad_id": "ad_13", "window_start_s": 2, "window_end_s": 5})
        return MockClient.json({"ad_id": "ad_13", "reference": "00:03.5", "summary": "phone shot"})

    get_client(AGENT_PROFILE).respond_with(agent_responder)
    path = Path(__file__).resolve().parents[1] / "scripts" / "smoke_live.py"
    spec = importlib.util.spec_from_file_location("smoke_live", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "__file__", str(tmp_path / "scripts" / "smoke_live.py"))
    monkeypatch.setattr("sys.argv", ["smoke_live.py"])
    mod.main.trace_dir = tmp_path / "traces"
    (tmp_path / "scripts").mkdir()
    assert mod.main() == 0
    out = capsys.readouterr().out
    assert out.count("[OK]") == 6 and "[FAIL]" not in out
    assert (tmp_path / "smoke_live_output.json").exists()
    from traces import load_run
    (run_dir,) = (tmp_path / "traces").iterdir()
    run = load_run(run_dir)
    agent = run["smoke_3_agent"]
    assert agent.tools_used == ["inspect_creative"]
    assert any(e.parent_call_id and e.profile == "vision" for e in agent.llm_calls)  # nested vision call traced
