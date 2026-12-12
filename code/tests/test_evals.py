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
        assert "<case_evidence" in messages[1].text and messages[-1].role == "user"  # preloaded as text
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
    # the guard fixes every final plan, raw compliance still tells the models apart
    assert float(good["raw_ok_pct"]) == 100 and int(good["guard_adjustments"]) == 0
    assert float(sloppy["decision_ok_pct"]) == 100 and float(sloppy["raw_ok_pct"]) < 50
    assert int(sloppy["guard_adjustments"]) > 6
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


# ----------------------------------------------------------------------------- guard + preloaded evidence
def _plan(case_id, allocations, refs=("case_01",)):
    from agent.planner import CampaignPlan
    return CampaignPlan(allocations=allocations, decision_metrics=[], creative_recommendations=[], comparisons=[],
                        evidence_refs=[{"source_id": r, "detail": "x"} for r in refs], rationale="r")


def test_guard_never_changes_a_correct_plan():
    from agent.guard import enforce
    from agent.planner import CampaignPlan
    for case_id in expected_outputs():
        p = _expected_plan(case_id)
        _, notes = enforce(case_id, CampaignPlan(**p))
        assert notes == [], (case_id, notes)


def test_guard_enforces_every_hard_limit_on_case_01():
    from agent.guard import enforce
    a = lambda ad, scope, usd: {"ad_variant_id": ad, "scope": {"scope_id": scope}, "allocation_usd": usd}  # noqa: E731
    plan = _plan("case_01", [a("ad_12", "scope_110", 90),       # ad limit $55
                              a("ad_13", "scope_110", 40),       # settled uninstalls 12% > 10%: not fundable
                              a("ad_13", "scope_29", 70), a("ad_13", "scope_29", 60),  # duplicate; scope cap $110
                              a("ad_99", "scope_29", 10),        # not a campaign ad that ran here
                              a("ad_12", "scope_29", 5)],        # no settled secondary data at cutoff
                 refs=("case_01", "outcome-report_02", "outcome-report_999999"))
    out, notes = enforce("case_01", plan)
    got = {(x.ad_variant_id, x.scope.scope_id): x.allocation_usd for x in out.allocations}
    assert got == {("ad_12", "scope_110"): 55, ("ad_13", "scope_29"): 110}
    assert sum(got.values()) <= 180 and [e.source_id for e in out.evidence_refs] == ["case_01", "outcome-report_02"]
    text = " | ".join(notes)
    for expected in ("ad limit", "fails <= 10%", "merged duplicate", "scope cap $110", "not a campaign ad",
                     "no settled secondary data", "outcome-report_999999"):
        assert expected in text, (expected, notes)
    assert evaluate("case_01", __import__("agent.planner", fromlist=["plan_to_row"]).plan_to_row("case_01", 180, out)
                    ).decision_ok


def test_planner_preloads_evidence_and_traces_the_guard(mocks):
    from agent.planner import GUARD_STEP, plan_case
    from traces import Tracer, load_case
    get_client("agent_sloppy")  # its responder answers at once: the evidence is already in the conversation
    path = mocks / "t.jsonl"
    with Tracer(path, run_id="r", case_id="case_02"):
        row = plan_case("case_02", "agent_sloppy")
    ct = load_case(path)
    assert [t.name for t in ct.tool_calls] == ["get_case_evidence", GUARD_STEP]
    assert ct.tool_calls[0].step is None and json.loads(ct.tool_calls[0].result)["request"]["case_id"] == "case_02"
    assert len(ct.agent_calls()) == 1                                   # one model turn, not two
    adjustments = json.loads(ct.tool_calls[1].result)["adjustments"]
    assert adjustments and "Code-enforced limits adjusted the plan" in row["rationale"]
    assert evaluate("case_02", row, trace=ct).decision_ok and evaluate("case_02", row, trace=ct).retrieval_ok


def test_guard_normalizes_the_contract_errors_seen_in_the_live_run(tmp_path):
    """The exact validator errors from the first real run are fixed by code, then the row validates."""
    from agent.guard import enforce
    from agent.planner import CampaignPlan, plan_to_row
    from evals.validate_output import validate
    from main import write_csv

    p = CampaignPlan(**_expected_plan("case_01"))
    m = p.decision_metrics[0]
    m.secondary.status, m.secondary.value = "pending", 5.52                   # pending with a value
    p.decision_metrics[1].primary.status, p.decision_metrics[1].primary.value = "confirmed", None
    analyzed, proposed = p.comparisons[0], p.comparisons[1]
    analyzed.comparison_id = None                                             # analyzed without its id (arms tell)
    proposed.comparison_id = "ab-test_01"                                     # proposed with an id
    extra = proposed.model_copy(deep=True)
    extra.decision_rule = None                                                # proposed without a rule: dropped
    p.comparisons.append(extra)

    out, notes = enforce("case_01", p)
    assert out.decision_metrics[0].secondary.value is None and out.decision_metrics[0].secondary.meets_limit is None
    assert out.decision_metrics[1].primary.status == "unavailable"
    assert out.comparisons[0].comparison_id == "ab-test_01" and out.comparisons[1].comparison_id is None
    assert len(out.comparisons) == 2 and all(n.startswith(("normalized", "dropped")) for n in notes)

    row = plan_to_row("case_01", 180.0, out)
    write_csv(tmp_path / "o.csv", {"case_01": row}, ["case_01"])
    req = tmp_path / "req.csv"
    req.write_text("case_id,budget_usd\ncase_01,180\n", encoding="utf-8")
    rep = validate(tmp_path / "o.csv", req)
    assert rep.ok, rep.errors
