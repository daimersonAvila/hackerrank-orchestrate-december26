"""Write evaluation/evaluation.md and evaluation/usage_report.md for the submitted output.csv.

    python -m evals.report_run                       # ../output.csv + traces/runs/main-*/
    python -m evals.report_run --output ../output.csv --runs traces/runs

For every scored request it takes the most recent successful trace from the main.py runs (rows can
come from several resumed runs or from cache replays) and runs the deterministic evaluator on the
row in output.csv. No model is called. evaluation.md gets one verdict per case_id with the reason and
the relevant steps; usage_report.md gets providers, models, calls, tokens and estimated cost.

Verdicts
  PASS  row valid, evidence retrieved, every hard limit met, citations valid
  WARN  final row passes, but code had to move money (guard) or the plan cites little evidence
  FAIL  missing/invalid row, evidence not retrieved, or a hard limit still broken
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.planner import GUARD_STEP  # noqa: E402
from evals.deterministic import evaluate  # noqa: E402
from llm import load_pricing  # noqa: E402
from llm.base import Usage, estimate_cost  # noqa: E402
from tools.evidence import all_case_ids, load_case_data  # noqa: E402
from traces import CaseTrace, load_case  # noqa: E402

CODE = Path(__file__).resolve().parents[1]
REPO = CODE.parent
MONEY = ("removed", "merged", "capped", "trimmed")


def latest_traces(runs_dir: Path, pattern: str = "main-*") -> dict[str, CaseTrace]:
    """Most recent successful trace per case across every main.py run directory."""
    best: dict[str, tuple[str, CaseTrace]] = {}
    for run in sorted(runs_dir.glob(pattern)):
        for f in run.glob("*.jsonl"):
            try:
                ct = load_case(f)
            except ValueError:
                continue
            if not (ct.start and ct.end and ct.end.status == "ok" and ct.case_id):
                continue
            if ct.case_id not in best or ct.start.ts > best[ct.case_id][0]:
                best[ct.case_id] = (ct.start.ts, ct)
    return {c: ct for c, (_, ct) in best.items()}


def _guard(ct: CaseTrace | None) -> list[str]:
    if ct is None:
        return []
    g = [t for t in ct.tool_calls if t.name == GUARD_STEP and t.result]
    return json.loads(g[-1].result)["adjustments"] if g else []


def verdict(case_id: str, row: dict | None, ct: CaseTrace | None) -> tuple[str, str, list[str]]:
    ev = evaluate(case_id, row, trace=ct, error=None if row else "no row in output.csv")
    adj = _guard(ct)
    money = [a for a in adj if a.startswith(MONEY)]
    steps: list[str] = []
    if ct is not None:
        d = load_case_data(case_id)
        withheld = sum(d.withheld_after_cutoff.values())
        prof = sorted({e.profile or f"{e.provider}:{e.model}" for e in ct.llm_calls})
        cached = sum(e.cached for e in ct.llm_calls)
        steps.append(f"evidence retrieved by code for {case_id} (as_of {d.as_of}; "
                     f"{len(d.deliveries)} deliveries, {len(d.outcome_reports)} outcome and "
                     f"{len(d.secondary_reports)} secondary reports visible; {withheld} records after the cutoff withheld)")
        creatives = [f"{t.arguments.get('ad_id')}" + (f" {t.arguments.get('timestamps_s')}s"
                                                      if t.arguments.get("timestamps_s") else "")
                     for t in ct.tool_calls if t.name == "inspect_creative"]
        if creatives:
            steps.append(f"inspected creatives: {', '.join(creatives)}")
        steps.append(f"{len(ct.llm_calls)} model call(s) via {', '.join(prof)}"
                     + (f" ({cached} replayed from cache)" if cached else "")
                     + (f"; {ct.end.fallbacks} fallback(s)" if ct.end.fallbacks else ""))
        steps.append("guard: " + ("; ".join(adj[:4]) + (" ..." if len(adj) > 4 else "") if adj else "no changes needed"))
    checks = {"budget": ev.budget_ok, "eligibility": ev.eligibility_ok, "caps": ev.caps_ok,
              "guardrail": ev.guardrail_ok, "citations": ev.evidence_valid == 1}
    if row is not None:
        steps.append("checks: " + ", ".join(f"{k} {'ok' if v else 'FAIL'}" for k, v in checks.items()))

    if ev.failed or row is None:
        return "FAIL", ev.error or "; ".join(ev.issues) or "row missing or unparseable", steps
    if ct is None:
        return "FAIL", "no successful trace for this row (evidence retrieval cannot be verified)", steps
    if not ev.decision_ok or ev.retrieval_ok is False:
        return "FAIL", "; ".join(ev.issues) or "a hard limit is still broken", steps
    if money:
        return "WARN", f"final plan meets every limit after code moved money ({len(money)} change(s))", steps
    if ev.evidence_valid is not None and ev.evidence_valid < 1 or not json.loads(row["evidence_refs_json"]):
        return "WARN", "plan meets every limit but cites little or no evidence", steps
    return "PASS", "plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited", steps


def usage_markdown(traces: dict[str, CaseTrace], n_requests: int) -> str:
    pricing = load_pricing()
    rows: dict[tuple[str, str], dict] = defaultdict(lambda: {"calls": 0, "cached": 0, "usage": Usage()})
    for ct in traces.values():
        for e in ct.llm_calls:
            r = rows[(e.provider, e.model)]
            r["calls"] += 1
            r["cached"] += e.cached
            r["usage"] = r["usage"] + Usage(**e.usage.model_dump())
    lines = ["# Token usage and cost", "",
             f"Run that produced the submitted `output.csv`: the latest successful trace of each of the "
             f"{len(traces)} planned requests (out of {n_requests}); resumed runs and cache replays included. "
             "Calls replayed from the response cache keep the token counts of the original call.", "",
             "| Provider | Model | Model calls | of which replayed from cache | Input tokens | Cache-read tokens | "
             "Output tokens | Total tokens | Est. cost (USD) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    total, calls, cost, known = Usage(), 0, 0.0, True
    for (prov, model), r in sorted(rows.items()):
        u = r["usage"]
        c = estimate_cost(u, pricing.get(f"{prov}:{model}"))
        known &= c is not None
        cost += c or 0
        total, calls = total + u, calls + r["calls"]
        lines.append(f"| {prov} | {model} | {r['calls']} | {r['cached']} | {u.input_tokens:,} | "
                     f"{u.cache_read_tokens:,} | {u.output_tokens:,} | {u.total_tokens:,} | "
                     f"{'n/a' if c is None else f'{c:.4f}'} |")
    n = max(len(traces), 1)
    cost_txt = f"{cost:.4f}" if known else f"{cost:.4f} (some models have no price in config)"
    lines += [f"| **Total** | | {calls} | | {total.input_tokens:,} | {total.cache_read_tokens:,} | "
              f"{total.output_tokens:,} | {total.total_tokens:,} | {cost_txt} |", "",
              f"- Requests in the run: {len(traces)}",
              f"- Average model calls per request: {calls / n:.2f}",
              f"- Average tokens per request: {total.total_tokens / n:,.0f}",
              f"- Estimated total cost (USD): {cost_txt}",
              f"- Estimated cost per request (USD): {cost / n:.5f}",
              "- Prices: `pricing` in the model config (USD per million tokens); a free-tier model is priced at 0.", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--output", type=Path, default=REPO / "output.csv")
    ap.add_argument("--runs", type=Path, default=CODE / "traces" / "runs")
    ap.add_argument("--dest", type=Path, default=CODE / "evaluation")
    ap.add_argument("--cases", help="comma-separated case ids (default: every scored request)")
    args = ap.parse_args(argv)

    rows = {}
    if args.output.exists():
        with args.output.open(encoding="utf-8") as fh:
            rows = {r["case_id"]: r for r in csv.DictReader(fh)}
    cases = args.cases.split(",") if args.cases else all_case_ids()
    traces = {c: ct for c, ct in latest_traces(args.runs).items() if c in set(cases)}
    results = {c: verdict(c, rows.get(c), traces.get(c)) for c in cases}
    counts = Counter(v for v, _, _ in results.values())

    lines = ["# Evaluation", "",
             f"One verdict per scored request ({len(cases)}). Produced by `python -m evals.report_run` from "
             "`output.csv` and the agent traces in `traces/runs/`; no model is called. Each verdict lists the "
             "evidence retrieval, creative inspection, model calls, the code-enforced guard and the deterministic "
             "checks (budget, eligibility, caps, secondary limit, citations visible at as_of).", "",
             f"**Summary:** {counts.get('PASS', 0)} PASS · {counts.get('WARN', 0)} WARN · {counts.get('FAIL', 0)} FAIL", "",
             "Verdicts: PASS = valid row, evidence retrieved, every hard limit met, citations valid. WARN = final "
             "row passes but code had to move money or the plan cites little evidence. FAIL = missing or invalid "
             "row, evidence not retrieved, or a hard limit still broken.", ""]
    for c in cases:
        v, reason, steps = results[c]
        lines.append(f"## {c} — {v}")
        lines.append(f"{reason}.")
        lines += [f"- {s}" for s in steps]
        lines.append("")
    args.dest.mkdir(parents=True, exist_ok=True)
    (args.dest / "evaluation.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (args.dest / "usage_report.md").write_text(usage_markdown(traces, len(cases)), encoding="utf-8", newline="\n")
    print(f"evaluation.md: {counts.get('PASS', 0)} PASS, {counts.get('WARN', 0)} WARN, {counts.get('FAIL', 0)} FAIL "
          f"over {len(cases)} requests ({len(rows)} rows, {len(traces)} traces) -> {args.dest}")
    return 0 if counts.get("FAIL", 0) == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
