"""Model comparison end to end with mock profiles (no network). Also used to render a demo report."""
from __future__ import annotations

import csv
import json
import re
import textwrap
from pathlib import Path

import pytest

from evals.compare import main as compare_main, pick_sample
from evals.deterministic import evaluate, expected_outputs
from evals.judge import assign_judge
from llm import get_client
from llm.mock_client import MockClient
from tools.dataset import dataset_dir
from tools.evidence import load_case_data

pytestmark = pytest.mark.skipif(not (dataset_dir() / "sample_output.csv").exists(), reason="dataset not present")

MOCK_MODELS = textwrap.dedent("""
    defaults: {cache: false, max_retries: 1}
    profiles:
      agent_good:   {provider: mock, model: careful-planner}
      agent_sloppy: {provider: mock, model: sloppy-planner}
      agent_broken: {provider: mock, model: broken-planner}
      vision:       {provider: mock, model: vision-mock}
      judge:        {provider: mock, model: judge-mock}
      judge_same:   {provider: mock, model: careful-planner}
    pricing:
      "mock:careful-planner": {input: 3.0, output: 15.0}
      "mock:sloppy-planner":  {input: 0.5, output: 2.0}
      "mock:judge-mock":      {input: 1.0, output: 5.0}
""")


def _expected_plan(case_id):
    e = expected_outputs()[case_id]
    return {"allocations": json.loads(e["allocations_json"]), "decision_metrics": json.loads(e["decision_metrics_json"]),
            "creative_recommendations": json.loads(e["creative_recommendations_json"]),
            "comparisons": json.loads(e["comparisons_json"]), "evidence_refs": json.loads(e["evidence_refs_json"]),
            "rationale": e["rationale"]}


def _sloppy_plan(case_id):
    """Spends the whole budget on the first eligible scope with any campaign ad; cites a made-up id."""
    d = load_case_data(case_id)
    scope = next((s for s in d.scopes if s["eligible"] == 1), d.scopes[0])
    ad = next((x["ad_id"] for x in d.deliveries if d.ads.get(x["ad_id"], {}).get("ad_source") == "campaign"), "ad_1")
    return {"allocations": [{"ad_variant_id": ad, "scope": {"scope_id": scope["scope_id"]}, "allocation_usd": d.budget}],
            "decision_metrics": [], "creative_recommendations": [], "comparisons": [],
            "evidence_refs": [{"source_id": "outcome-report_99999", "detail": "made up"}],
            "rationale": "Put everything on the first market."}


def agent(kind):
    def respond(messages, _tools, _opts):
        case_id = re.search(r"Plan request (case_\d+)", messages[1].text).group(1)
        if kind == "broken":
            raise RuntimeError("model returned nothing usable")
        if messages[-1].role != "tool":
            return MockClient.tool_call("get_case_evidence", {"case_id": case_id}, call_id=f"ev_{case_id}")
        return MockClient.json(_expected_plan(case_id) if kind == "good" else _sloppy_plan(case_id))
    return respond


def judge(messages, _tools, _opts):
    findings = json.loads(messages[-1].text)["deterministic_findings"]
    if findings["decision_ok"]:
        return MockClient.json({"evidence": 5, "reasoning": 4, "decision": 5, "verdict": "pass", "notes": "Sound."})
    return MockClient.json({"evidence": 1, "reasoning": 2, "decision": 1, "verdict": "fail",
                            "notes": "Breaks caps or the secondary limit; cites unknown ids."})


def setup_mocks(cfg_path: Path, monkeypatch=None, env=None):
    cfg_path.write_text(MOCK_MODELS, encoding="utf-8")
    if monkeypatch:
        monkeypatch.setenv("LLM_CONFIG", str(cfg_path))
    elif env is not None:
        env["LLM_CONFIG"] = str(cfg_path)
    for name, kind in (("agent_good", "good"), ("agent_sloppy", "sloppy"), ("agent_broken", "broken")):
        get_client(name).respond_with(agent(kind))
    for j in ("judge", "judge_same"):
        get_client(j).respond_with(judge)


@pytest.fixture
def mocks(tmp_path, monkeypatch):
    setup_mocks(tmp_path / "models.yaml", monkeypatch)
    return tmp_path


# ----------------------------------------------------------------------------- pieces
def test_sample_is_deterministic_small_and_covers_every_objective():
    from tools.evidence import request_row
    a, b = pick_sample(12, seed=7), pick_sample(12, seed=7)
    assert a == b and len(a) == 12 and len(set(a)) == 12 and set(a) <= set(expected_outputs())
    assert {request_row(c)["objective"] for c in a} == {request_row(c)["objective"] for c in expected_outputs()}
    assert pick_sample(12, seed=8) != a


def test_expected_plans_pass_every_deterministic_check():
    """Calibration: the worked answers must not fail our own rules."""
    for case_id, row in expected_outputs().items():
        ev = evaluate(case_id, row)
        assert ev.decision_ok and ev.evidence_valid == 1 and ev.alloc_agreement == 1, (case_id, ev.issues)


def test_judge_is_never_the_agents_model(mocks):
    a = assign_judge("agent_good", ["judge_same", "judge"])
    assert a.independent and a.judge_profile == "judge"          # skips the same-model judge
    b = assign_judge("agent_good", ["judge_same"])
    assert not b.independent and b.judge_profile is None          # nothing independent: no LLM judging
    c = assign_judge("agent_sloppy", ["judge_same"])
    assert c.independent and c.judge_model == "mock:careful-planner"


# ----------------------------------------------------------------------------- end to end
def test_compare_command_ranks_models_and_writes_reports(mocks):
    out, traces = mocks / "reports", mocks / "traces"
    rc = compare_main(["--profiles", "agent_good,agent_sloppy,agent_broken", "--judge", "judge_same,judge",
                       "--sample", "6", "--out", str(out), "--trace-dir", str(traces)])
    assert rc == 0
    (run_dir,) = out.iterdir()
    rows = {r["profile"]: r for r in csv.DictReader((run_dir / "report.csv").open(encoding="utf-8"))}
    good, sloppy, broken = rows["agent_good"], rows["agent_sloppy"], rows["agent_broken"]

    assert float(good["decision_ok_pct"]) == 100 and float(good["alloc_agreement"]) == 1.0
    assert float(good["evidence_coverage"]) == 1.0 and float(good["failed_pct"]) == 0
    assert float(good["retrieval_ok_pct"]) == 100 and float(good["judge_pass_pct"]) == 100
    assert good["judge_profile"] == "judge" and good["judge_independent"] == "True"   # judge_same was skipped
    assert float(sloppy["evidence_valid"]) == 0 and float(sloppy["quality"]) < float(good["quality"])
    assert float(broken["failed_pct"]) == 100 and broken["gate_passed"] == "False"
    assert float(good["cost_usd"]) > 0 and float(good["tokens_per_request"]) > 0 and float(good["latency_mean_s"]) >= 0

    summary = json.loads((run_dir / "summary.json").read_text())
    assert summary["winner"] == "agent_good"
    md = (run_dir / "report.md").read_text(encoding="utf-8")
    assert "a model never grades itself" in md and "python main.py --profile agent_good" in md
    assert "| agent_good | mock:careful-planner | judge | mock:judge-mock | yes |" in md

    cases = list(csv.DictReader((run_dir / "cases.csv").open(encoding="utf-8")))
    assert len(cases) == 18 and all(c["issues"] for c in cases if c["profile"] == "agent_broken")
    run_traces = sorted(p.name for p in traces.iterdir())
    assert any(n.endswith("-agent_good") for n in run_traces) and any(n.endswith("-agent_good-judge") for n in run_traces)


def test_no_independent_judge_is_recorded_not_silently_skipped(mocks):
    out = mocks / "reports"
    compare_main(["--profiles", "agent_good", "--judge", "judge_same", "--cases", "case_01,case_02",
                  "--out", str(out), "--trace-dir", str(mocks / "traces")])
    (run_dir,) = out.iterdir()
    row = next(csv.DictReader((run_dir / "report.csv").open(encoding="utf-8")))
    assert row["judge_independent"] == "False" and row["judged"] == "0" and row["judge_score"] == ""
    assert "no judge profile with a different model" in (run_dir / "report.md").read_text(encoding="utf-8")
