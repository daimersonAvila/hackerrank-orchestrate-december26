"""Compare model profiles on the same small sample of requests, with the same evaluator.

    python -m evals.compare --profiles agent_main,agent_alt --judge judge,judge_alt --sample 12

Each profile plans the same sample cases (sample requests, which have worked expected plans),
then every plan goes through the same deterministic checks and the same rubric judged by a
model different from the agent's. Writes evals/reports/<run>/report.md, report.csv and
cases.csv, keeps a JSONL trace per case, and prints the command for the full run with the winner.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import statistics
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evals.deterministic import CaseEval, evaluate, expected_outputs  # noqa: E402
from agent.planner import GUARD_STEP  # noqa: E402
from evals.judge import JudgeAssignment, assign_judge, judge_case, model_id, rubric  # noqa: E402
from llm import load_pricing, profile, registry  # noqa: E402
from llm.base import Usage, estimate_cost  # noqa: E402
from main import run_cases  # noqa: E402
from tools.evidence import request_row  # noqa: E402
from traces import DEFAULT_DIR, Tracer, load_case, load_run  # noqa: E402

CODE = Path(__file__).resolve().parents[1]
REPORTS = CODE / "evals" / "reports"
GATE_MAX_FAILED = 0.20
GATE_MIN_COMPLIANCE = 0.80
WEIGHTS = {"alloc_agreement": 0.35, "evidence_coverage": 0.15, "decision_ok": 0.1, "raw_ok": 0.2, "judge": 0.2}


# ----------------------------------------------------------------------------- sampling
def pick_sample(n: int, seed: int) -> list[str]:
    """Deterministic sample of cases that have expected outputs; every objective is represented."""
    ids = sorted(expected_outputs(), key=lambda c: int(c.split("_")[1]))
    rng = random.Random(seed)
    by_obj: dict[str, list[str]] = {}
    for c in ids:
        by_obj.setdefault(request_row(c)["objective"], []).append(c)
    chosen = [rng.choice(v) for _, v in sorted(by_obj.items())][:n]
    rest = [c for c in ids if c not in chosen]
    chosen += rng.sample(rest, max(0, min(n, len(ids)) - len(chosen)))
    return sorted(chosen, key=lambda c: int(c.split("_")[1]))


# ----------------------------------------------------------------------------- per-model results
@dataclass
class CaseResult:
    case_id: str
    det: CaseEval
    judge: dict | None = None
    judge_error: str | None = None
    tokens: int = 0
    cost: float | None = None
    latency_ms: int = 0
    llm_calls: int = 0
    fallbacks: int = 0
    guard_adjustments: list[str] | None = None  # None: no guard step in the trace (e.g. the agent failed)

    @property
    def raw_ok(self) -> bool:
        """The model's own allocations already respected every hard limit (guard moved or removed no money)."""
        return self.guard_adjustments is not None and not any(
            a.startswith(("removed", "merged", "capped", "trimmed")) for a in self.guard_adjustments)


@dataclass
class ModelResult:
    profile: str
    model: str
    assignment: JudgeAssignment
    run_id: str
    cases: list[CaseResult] = field(default_factory=list)
    judge_tokens: int = 0
    judge_cost: float = 0.0
    judge_cost_known: bool = True


def _trace_costs(ct, pricing) -> tuple[int, float | None]:
    tokens, cost, known = 0, 0.0, True
    for e in ct.llm_calls:
        u = Usage(**e.usage.model_dump())
        tokens += u.total_tokens
        c = estimate_cost(u, pricing.get(f"{e.provider}:{e.model}"))
        known &= c is not None or u.total_tokens == 0
        cost += c or 0.0
    return tokens, (cost if known else None)


def run_profile(prof: str, cases: list[str], judges: list[str], stamp: str, *, use_judge: bool, workers: int,
                trace_dir: Path) -> ModelResult:
    run_id = f"compare-{stamp}-{prof}"
    assignment = assign_judge(prof, judges)
    res = ModelResult(prof, model_id(prof), assignment, run_id)
    print(f"\n== {prof} ({res.model}) on {len(cases)} cases; judge: {assignment.judge_profile or 'none'}")
    rows, errors = run_cases(cases, prof, run_id, workers, trace_dir=trace_dir, no_fallback=True)
    traces = load_run(trace_dir / run_id) if (trace_dir / run_id).exists() else {}
    pricing = load_pricing()
    for c in cases:
        ct = traces.get(c)
        det = evaluate(c, rows.get(c), error=errors.get(c), trace=ct)
        cr = CaseResult(c, det)
        if ct and ct.end:
            cr.tokens, cr.cost = _trace_costs(ct, pricing)
            cr.latency_ms, cr.llm_calls, cr.fallbacks = ct.end.duration_ms, ct.end.llm_calls, ct.end.fallbacks
            guard = [t for t in ct.tool_calls if t.name == GUARD_STEP]
            if guard and guard[-1].result:
                cr.guard_adjustments = json.loads(guard[-1].result)["adjustments"]
        if use_judge and assignment.independent and c in rows:
            jpath = trace_dir / f"{run_id}-judge" / f"{c}.jsonl"
            try:
                with Tracer(jpath, run_id=f"{run_id}-judge", case_id=c, metadata={"judge_for": prof}):
                    verdict = judge_case(assignment.judge_profile, c, rows[c], det.as_dict(),
                                         expected_outputs().get(c))
                cr.judge = verdict.model_dump()
            except Exception as e:  # noqa: BLE001
                cr.judge_error = f"{type(e).__name__}: {e}"[:300]
            if jpath.exists():
                jt, jc = _trace_costs(load_case(jpath), pricing)
                res.judge_tokens += jt
                res.judge_cost += jc or 0.0
                res.judge_cost_known &= jc is not None
        res.cases.append(cr)
        raw = "raw-ok" if cr.raw_ok else f"guard:{len(cr.guard_adjustments or [])}"
        print(f"  {c}: {'OK ' if det.decision_ok else 'ERR'} {raw:8} agreement={_r(det.alloc_agreement)} "
              f"judge={cr.judge and cr.judge['verdict']} "
              f"{(det.error or '; '.join(det.issues or cr.guard_adjustments or []))[:160]}")
    return res


def _r(v):
    return None if v is None else round(v, 2)


# ----------------------------------------------------------------------------- aggregation
def _mean(xs):
    xs = [x for x in xs if x is not None]
    return statistics.fmean(xs) if xs else None


def _p95(xs):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, round(0.95 * (len(xs) - 1)))] if xs else None


def summarize(m: ModelResult) -> dict:
    n = len(m.cases)
    ok = [c for c in m.cases if not c.det.failed]
    rate = lambda attr: sum(bool(getattr(c.det, attr)) for c in m.cases) / n if n else None  # noqa: E731
    judged = [c.judge for c in m.cases if c.judge]
    judge_norm = [((j["evidence"] + j["reasoning"] + j["decision"]) / 3 - 1) / 4 for j in judged]
    costs = [c.cost for c in m.cases]
    cost_total = None if any(x is None for x in costs) else sum(costs)
    per_case_quality = []
    for c in m.cases:
        parts = {"alloc_agreement": c.det.alloc_agreement or 0.0, "evidence_coverage": c.det.evidence_coverage or 0.0,
                 "decision_ok": float(c.det.decision_ok), "raw_ok": float(c.raw_ok)}
        if c.judge:
            parts["judge"] = ((c.judge["evidence"] + c.judge["reasoning"] + c.judge["decision"]) / 3 - 1) / 4
        w = {k: WEIGHTS[k] for k in parts}
        per_case_quality.append(0.0 if c.det.failed else sum(parts[k] * w[k] for k in parts) / sum(w.values()))
    s = {
        "profile": m.profile, "model": m.model, "requests": n,
        "failed_pct": 100 * (n - len(ok)) / n if n else None,
        "budget_ok_pct": 100 * rate("budget_ok"), "eligibility_ok_pct": 100 * rate("eligibility_ok"),
        "caps_ok_pct": 100 * rate("caps_ok"), "guardrail_ok_pct": 100 * rate("guardrail_ok"),
        "guardrail_unverified": sum(c.det.guardrail_unverified for c in m.cases),
        "decision_ok_pct": 100 * rate("decision_ok"),
        "raw_ok_pct": 100 * sum(c.raw_ok for c in m.cases) / n if n else None,
        "guard_adjustments": sum(len(c.guard_adjustments or []) for c in m.cases),
        "retrieval_ok_pct": 100 * rate("retrieval_ok"),
        "evidence_valid": _mean([c.det.evidence_valid for c in m.cases]),
        "evidence_coverage": _mean([c.det.evidence_coverage for c in m.cases]),
        "alloc_agreement": _mean([c.det.alloc_agreement for c in m.cases]),
        "funded_jaccard": _mean([c.det.funded_jaccard for c in m.cases]),
        "judge_profile": m.assignment.judge_profile or "", "judge_model": m.assignment.judge_model or "",
        "judge_independent": m.assignment.independent, "judged": len(judged),
        "judge_score": _mean(judge_norm), "judge_pass_pct": 100 * sum(j["verdict"] == "pass" for j in judged) / len(judged)
        if judged else None,
        "tokens_total": sum(c.tokens for c in m.cases), "tokens_per_request": _mean([c.tokens for c in m.cases]),
        "cost_usd": cost_total, "cost_per_request_usd": cost_total / n if cost_total is not None and n else None,
        "judge_tokens": m.judge_tokens,
        "judge_cost_usd": m.judge_cost if m.judge_cost_known and m.judge_tokens else (0.0 if not m.judge_tokens else None),
        "fallbacks": sum(c.fallbacks for c in m.cases),
        "latency_mean_s": (_mean([c.latency_ms for c in m.cases]) or 0) / 1000,
        "latency_p95_s": (_p95([c.latency_ms for c in m.cases]) or 0) / 1000,
        "quality": _mean(per_case_quality),
    }
    compliance = min(s["budget_ok_pct"], s["eligibility_ok_pct"], s["caps_ok_pct"], s["guardrail_ok_pct"]) / 100
    s["gate_passed"] = s["failed_pct"] / 100 <= GATE_MAX_FAILED and compliance >= GATE_MIN_COMPLIANCE
    return s


def recommend(summaries: list[dict]) -> tuple[dict | None, str]:
    gated = [s for s in summaries if s["gate_passed"]]
    if not gated:
        return None, ("No profile passed the gate (failed requests <= 20% and budget/eligibility/caps/guardrail "
                      ">= 80%). Fix the failures before a full run.")
    best = max(s["quality"] for s in gated)
    near = [s for s in gated if s["quality"] >= best - 0.02]  # within noise of a small sample: prefer cheaper
    key = lambda s: (s["cost_per_request_usd"] if s["cost_per_request_usd"] is not None else float("inf"),  # noqa: E731
                     s["latency_mean_s"])
    win = min(near, key=key) if len(near) > 1 else near[0]
    why = (f"{win['profile']} ({win['model']}) has the best quality score among profiles that passed the gate"
           + (" (tie within 0.02 broken by lower cost, then latency)" if len(near) > 1 else "") + ".")
    return win, why


# ----------------------------------------------------------------------------- reports
CSV_FIELDS = ["profile", "model", "requests", "failed_pct", "budget_ok_pct", "eligibility_ok_pct", "caps_ok_pct",
              "guardrail_ok_pct", "guardrail_unverified", "decision_ok_pct", "raw_ok_pct", "guard_adjustments",
              "retrieval_ok_pct", "evidence_valid",
              "evidence_coverage", "alloc_agreement", "funded_jaccard", "judge_profile", "judge_model",
              "judge_independent", "judged", "judge_score", "judge_pass_pct", "tokens_total", "tokens_per_request",
              "cost_usd", "cost_per_request_usd", "judge_tokens", "judge_cost_usd", "fallbacks", "latency_mean_s",
              "latency_p95_s", "quality", "gate_passed"]


def _fmt(v, pct=False, money=False, digits=2):
    if v is None or v == "":
        return "n/a"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if money:
        return f"${v:.4f}"
    if isinstance(v, float):
        return f"{v:.0f}%" if pct else f"{v:.{digits}f}"
    return str(v)


def write_reports(out: Path, summaries: list[dict], results: list[ModelResult], cases: list[str], args,
                  winner: dict | None, why: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with (out / "report.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_FIELDS, lineterminator="\n")
        w.writeheader()
        for s in summaries:
            w.writerow({k: ("" if s[k] is None else s[k]) for k in CSV_FIELDS})
    with (out / "cases.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["profile", "case_id", "failed", "raw_ok", "guard_adjustments", "decision_ok", "budget_ok", "eligibility_ok", "caps_ok",
                    "guardrail_ok", "evidence_valid", "evidence_coverage", "alloc_agreement", "judge_verdict",
                    "judge_evidence", "judge_reasoning", "judge_decision", "tokens", "cost_usd", "latency_s", "issues"])
        for m in results:
            for c in m.cases:
                j = c.judge or {}
                w.writerow([m.profile, c.case_id, c.det.failed, c.raw_ok, " | ".join(c.guard_adjustments or []),
                            c.det.decision_ok, c.det.budget_ok, c.det.eligibility_ok,
                            c.det.caps_ok, c.det.guardrail_ok, c.det.evidence_valid, c.det.evidence_coverage,
                            c.det.alloc_agreement, j.get("verdict", c.judge_error or ""), j.get("evidence"),
                            j.get("reasoning"), j.get("decision"), c.tokens, c.cost, c.latency_ms / 1000,
                            " | ".join(c.det.issues or ([c.det.error] if c.det.error else []))])

    vision = profile("vision") if "vision" in registry.get_config().profiles else None
    lines = [
        "# Model comparison", "",
        f"- Date: {time.strftime('%Y-%m-%d %H:%M')}  ·  config: `{registry.config_path().name}`  ·  seed {args.seed}",
        f"- Sample: {len(cases)} sample requests with worked expected plans: {', '.join(cases)}",
        f"- Same deterministic checks and rubric v{rubric().get('version')} for every model"
        + (f"; `inspect_creative` uses the shared `vision` profile ({vision.provider}:{vision.model})" if vision else ""),
        "",
        "## Judge assignment (a model never grades itself)", "",
        "| Agent profile | Agent model | Judge profile | Judge model | Independent | Note |", "|---|---|---|---|---|---|",
    ]
    for m in results:
        a = m.assignment
        lines.append(f"| {a.agent_profile} | {a.agent_model} | {a.judge_profile or '—'} | {a.judge_model or '—'} | "
                     f"{'yes' if a.independent else 'no'} | {a.reason}{' (judging disabled)' if args.no_judge else ''} |")
    lines += ["", "## Results", "",
              "| Metric | " + " | ".join(s["profile"] for s in summaries) + " |",
              "|---|" + "---|" * len(summaries)]
    table = [("Model", "model", {}), ("Failed requests", "failed_pct", {"pct": True}),
             ("Budget reconciles", "budget_ok_pct", {"pct": True}), ("Eligible scopes/ads", "eligibility_ok_pct", {"pct": True}),
             ("Within caps", "caps_ok_pct", {"pct": True}), ("Secondary guardrail met", "guardrail_ok_pct", {"pct": True}),
             ("Funded pairs without settled guardrail data", "guardrail_unverified", {}),
             ("All decision checks (final plan)", "decision_ok_pct", {"pct": True}),
             ("Model's own plan within all hard limits (before guard)", "raw_ok_pct", {"pct": True}),
             ("Guard adjustments (money moved or removed, citations dropped)", "guard_adjustments", {}),
             ("Retrieved the case evidence", "retrieval_ok_pct", {"pct": True}),
             ("Cited ids valid at cutoff", "evidence_valid", {}), ("Evidence coverage vs expected", "evidence_coverage", {}),
             ("Allocation agreement vs expected", "alloc_agreement", {}), ("Funded pairs Jaccard", "funded_jaccard", {}),
             ("Judge score (0-1)", "judge_score", {}), ("Judge pass", "judge_pass_pct", {"pct": True}),
             ("Tokens per request", "tokens_per_request", {"digits": 0}), ("Cost per request", "cost_per_request_usd", {"money": True}),
             ("Total cost (agent + vision)", "cost_usd", {"money": True}), ("Judge cost", "judge_cost_usd", {"money": True}),
             ("Fallbacks to another profile (agent fallback disabled; vision may still fall back)", "fallbacks", {}),
             ("Latency mean (s)", "latency_mean_s", {}), ("Latency p95 (s)", "latency_p95_s", {}),
             ("Quality score", "quality", {"digits": 3}), ("Passed gate", "gate_passed", {})]
    for label, key, fmt in table:
        lines.append(f"| {label} | " + " | ".join(_fmt(s[key], **fmt) for s in summaries) + " |")
    lines += ["", "Quality = per-case weighted mean of allocation agreement (0.35), evidence coverage (0.15), final decision "
              "checks (0.1), the model's own plan already within hard limits (0.2) and judge score (0.2; reweighted when "
              "no independent judge); failed requests score 0. The deterministic guard corrects every final plan, so "
              "raw compliance is what separates models on hard limits. "
              f"Gate: failed ≤ {GATE_MAX_FAILED:.0%} and budget/eligibility/caps/guardrail ≥ {GATE_MIN_COMPLIANCE:.0%}.",
              "", "## Recommendation", "", why]
    if winner:
        lines += ["", "Full run with the winner:", "", "```", f"python main.py --profile {winner['profile']}", "```"]
    lines += ["", f"Caveat: {len(cases)} cases is a screening sample, not a benchmark; differences under ~0.05 in "
              "quality are within noise. Per-case details: `cases.csv`; traces: "
              f"`traces/runs/compare-*/`.", ""]
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profiles", required=True, help="comma-separated agent profiles to compare")
    ap.add_argument("--judge", default="judge", help="comma-separated judge profiles, in order of preference")
    ap.add_argument("--sample", type=int, default=12)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--cases", help="explicit comma-separated case ids (overrides --sample)")
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", type=Path, default=REPORTS)
    ap.add_argument("--trace-dir", type=Path, default=DEFAULT_DIR)
    args = ap.parse_args(argv)

    profiles = [p.strip() for p in args.profiles.split(",") if p.strip()]
    judges = [j.strip() for j in args.judge.split(",") if j.strip()]
    for p in profiles + judges:
        profile(p)  # fail fast on unknown profile names
    cases = args.cases.split(",") if args.cases else pick_sample(args.sample, args.seed)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    results = [run_profile(p, cases, judges, stamp, use_judge=not args.no_judge, workers=args.workers,
                           trace_dir=args.trace_dir) for p in profiles]
    summaries = [summarize(m) for m in results]
    winner, why = recommend(summaries)
    out = args.out / f"compare-{stamp}"
    write_reports(out, summaries, results, cases, args, winner, why)
    print(f"\n{why}\nreport: {out / 'report.md'}")
    if winner:
        print(f"full run: python main.py --profile {winner['profile']}")
    (out / "summary.json").write_text(json.dumps({"winner": winner and winner["profile"], "why": why,
                                                  "summaries": summaries}, indent=2, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
