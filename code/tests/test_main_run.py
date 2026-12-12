"""main.py on mock profiles: cache replay, profile pool, quota exhaustion, incremental saves."""
from __future__ import annotations

import csv
import json
import textwrap

import pytest

import main as main_mod
from evals.deterministic import expected_outputs
from llm import QuotaExhaustedError, get_client
from llm.mock_client import MockClient

CASES = sorted(expected_outputs(), key=lambda c: int(c.split("_")[1]))[:8]


def plan_for(case_id):
    e = expected_outputs()[case_id]
    return {"allocations": json.loads(e["allocations_json"]), "decision_metrics": json.loads(e["decision_metrics_json"]),
            "creative_recommendations": json.loads(e["creative_recommendations_json"]),
            "comparisons": json.loads(e["comparisons_json"]), "evidence_refs": json.loads(e["evidence_refs_json"]),
            "rationale": e["rationale"]}


def planner(calls: list, name: str, quota_after: int | None = None):
    def respond(messages, _tools, _opts):
        if quota_after is not None and len(calls) >= quota_after:
            raise QuotaExhaustedError("429 requests per day limit exceeded", status=429)
        case_id = messages[1].text.split("Plan request ")[1].split(" ")[0]
        calls.append((name, case_id))
        return MockClient.json(plan_for(case_id))
    return respond


def mock(name):
    c = get_client(name)
    return getattr(c, "inner", c)  # profiles here are cached: script the mock inside the CachedClient


@pytest.fixture
def env(tmp_path, monkeypatch):
    cfg = tmp_path / "models.yaml"
    cfg.write_text(textwrap.dedent(f"""
        defaults: {{cache: true, cache_dir: {tmp_path / 'cache'}, max_retries: 0}}
        profiles:
          fast_a: {{provider: mock, model: model-a}}
          fast_b: {{provider: mock, model: model-b}}
          vision: {{provider: mock, model: vision-mock}}
    """), encoding="utf-8")
    monkeypatch.setenv("LLM_CONFIG", str(cfg))
    return tmp_path


def run(env, *extra):
    out = env / "output.csv"
    rc = main_mod.main(["--cases", ",".join(CASES), "--out", str(out), "--trace-dir", str(env / "traces"), *extra])
    rows = list(csv.DictReader(out.open(encoding="utf-8"))) if out.exists() else []
    return rc, rows


def test_pool_keeps_going_when_one_profile_runs_out_of_quota(env, capsys):
    calls: list = []
    mock("fast_a").respond_with(planner(calls, "a", quota_after=3))   # a: daily quota gone after 3 cases
    mock("fast_b").respond_with(planner(calls, "b"))
    rc, rows = run(env, "--profile", "fast_a,fast_b")
    out = capsys.readouterr().out
    assert rc == 0 and [r["case_id"] for r in rows] == CASES                 # complete, in request order
    assert {n for n, _ in calls} == {"a", "b"} and len({c for _, c in calls}) == len(CASES)
    assert "quota exhausted for fast_a" in out and "cases/min" in out and "ETA" in out


def test_finished_cases_replay_from_cache_without_api_calls(env, capsys):
    calls: list = []
    mock("fast_a").respond_with(planner(calls, "a"))
    assert run(env, "--profile", "fast_a")[0] == 0 and len(calls) == len(CASES)
    (env / "output.csv").unlink()                                          # lose the output, keep the cache
    from llm import registry
    registry.reset()
    replay_calls: list = []
    mock("fast_a").respond_with(planner(replay_calls, "a"))
    rc, rows = run(env, "--profile", "fast_a,fast_b")
    assert rc == 0 and len(rows) == len(CASES) and replay_calls == []       # no model call at all
    assert f"replayed {len(CASES)} case(s) from the cache" in capsys.readouterr().out


def test_all_profiles_exhausted_saves_partial_output_and_resumes(env, capsys):
    calls: list = []
    mock("fast_a").respond_with(planner(calls, "a", quota_after=2))
    mock("fast_b").respond_with(planner(calls, "b", quota_after=3))
    rc, rows = run(env, "--profile", "fast_a,fast_b", "--no-replay")
    out = capsys.readouterr().out
    assert rc == 1 and len(rows) == 3 and f"pending (quota): {len(CASES) - 3}" in out   # 2 (a) + 1 (b)
    assert "Rerun the same command" in out
    # quota resets: the same command finishes only what is missing
    from llm import registry
    registry.reset()
    more: list = []
    mock("fast_b").respond_with(planner(more, "b"))
    rc, rows = run(env, "--profile", "fast_b", "--no-replay")
    assert rc == 0 and len(rows) == len(CASES) and len(more) == len(CASES) - 3


def test_output_is_written_after_every_case(env):
    seen_sizes = []
    real = main_mod.write_csv

    def spy(path, rows, order):
        real(path, rows, order)
        seen_sizes.append(sum(1 for _ in csv.DictReader(path.open(encoding="utf-8"))))
    main_mod.write_csv = spy
    try:
        calls: list = []
        mock("fast_a").respond_with(planner(calls, "a"))
        run(env, "--profile", "fast_a", "--no-replay")
    finally:
        main_mod.write_csv = real
    assert seen_sizes == list(range(1, len(CASES) + 1))



def test_report_run_writes_one_verdict_per_case_and_usage(env):
    from evals.report_run import main as report
    from test_evals import _sloppy_plan

    calls: list = []

    def respond(messages, _tools, _opts):
        case_id = messages[1].text.split("Plan request ")[1].split(" ")[0]
        calls.append(case_id)
        # one case gets a plan that breaks caps: the guard fixes it -> WARN
        return MockClient.json(_sloppy_plan(case_id) if case_id == CASES[1] else plan_for(case_id))
    mock("fast_a").respond_with(respond)
    assert run(env, "--profile", "fast_a")[0] == 0

    out = env / "output.csv"
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    with out.open("w", encoding="utf-8", newline="") as fh:   # drop one row -> FAIL
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows([r for r in rows if r["case_id"] != CASES[2]])

    dest = env / "evaluation"
    rc = report(["--output", str(out), "--runs", str(env / "traces"), "--dest", str(dest),
                 "--cases", ",".join(CASES)])
    md = (dest / "evaluation.md").read_text(encoding="utf-8")
    assert rc == 1                                                  # one FAIL
    assert sum(md.count(f"## {c} — ") for c in CASES) == len(CASES)  # exactly one verdict per case
    assert f"## {CASES[0]} — PASS" in md and f"## {CASES[1]} — WARN" in md and f"## {CASES[2]} — FAIL" in md
    import re
    assert "evidence retrieved by code" in md and "checks: budget ok" in md
    assert re.search(rf"## {CASES[1]} — WARN\n.*\n(?:- .*\n)*- guard: (removed|trimmed|capped|merged)", md)
    usage = (dest / "usage_report.md").read_text(encoding="utf-8")
    assert "| mock | model-a |" in usage and "Average tokens per request" in usage
    assert "Estimated cost per request" in usage
