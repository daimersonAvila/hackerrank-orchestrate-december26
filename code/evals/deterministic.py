"""Deterministic checks for one plan (no model involved). Same rules for every model.

Decision : output parses; budget reconciles; scopes eligible for the case; campaign ads only;
           allocations within scope caps and ad limits in force at as_of; funded pairs meet the
           secondary limit on settled evidence.
Evidence : agent retrieved this case's evidence; cited ids exist and were visible at as_of;
           coverage of the expected citations (sample cases).
Agreement: allocation overlap with the expected plan (sample cases only).
"""
from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from typing import Any

from tools.dataset import dataset_dir
from tools.evidence import CaseData, load_case_data

EPS = 0.011
REQUIRED_JSON = ["allocations_json", "decision_metrics_json", "creative_recommendations_json", "comparisons_json",
                 "evidence_refs_json"]


@lru_cache(maxsize=1)
def expected_outputs() -> dict[str, dict[str, str]]:
    path = dataset_dir() / "sample_output.csv"
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as fh:
        return {r["case_id"]: r for r in csv.DictReader(fh)}


@dataclass
class CaseEval:
    case_id: str
    failed: bool = False
    error: str | None = None
    format_ok: bool = False
    budget_ok: bool = False
    eligibility_ok: bool = False
    caps_ok: bool = False
    guardrail_ok: bool = False
    guardrail_unverified: int = 0
    retrieval_ok: bool | None = None
    evidence_valid: float | None = None  # share of cited ids that exist and were visible at as_of
    evidence_coverage: float | None = None  # share of expected cited ids that the plan cites
    alloc_agreement: float | None = None  # 1 - L1 distance / (2 x budget) vs expected allocations
    funded_jaccard: float | None = None
    issues: list[str] = field(default_factory=list)

    @property
    def decision_ok(self) -> bool:
        return not self.failed and self.format_ok and self.budget_ok and self.eligibility_ok and self.caps_ok \
            and self.guardrail_ok

    def as_dict(self) -> dict[str, Any]:
        return {**asdict(self), "decision_ok": self.decision_ok}


def _parse(row: dict[str, str], ev: CaseEval) -> dict[str, Any] | None:
    try:
        data = {k: json.loads(row[k]) for k in REQUIRED_JSON}
        bad = [k for k, v in data.items() if not isinstance(v, list) or any(not isinstance(x, dict) for x in v)]
        if bad:
            ev.issues.append(f"not an array of objects: {bad}")
            return None
        data["unallocated"] = float(row["unallocated_budget_usd"])
        for a in data["allocations_json"]:
            a["_ad"], a["_scope"], a["_usd"] = a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"])
        return data
    except Exception as e:  # noqa: BLE001
        ev.issues.append(f"unparseable output: {type(e).__name__}: {e}")
        return None


def ad_limit_in_force(d: CaseData, scope_id: str, ad_id: str) -> float | None:
    rows = [r for r in d.ad_limits if r["scope_id"] == scope_id and r["ad_id"] == ad_id
            and r["effective_on"] <= d.as_of and r["max_spend_usd"] is not None]
    if not rows:
        return None
    return max(rows, key=lambda r: (r["effective_on"], r["reported_on"]))["max_spend_usd"]


def settled_secondary_rate(d: CaseData, scope_id: str, ad_id: str) -> float | None:
    """Pooled settled rate (percent) for the request's secondary metric; latest report per delivery."""
    metric = d.request["secondary_metric"]
    dels = {x["delivery_id"] for x in d.deliveries if x["scope_id"] == scope_id and x["ad_id"] == ad_id}
    latest: dict[str, dict] = {}
    for r in d.secondary_reports:
        if r["delivery_id"] in dels and r["metric"] == metric and r["numerator"] is not None and r["denominator"]:
            if r["delivery_id"] not in latest or r["reported_on"] > latest[r["delivery_id"]]["reported_on"]:
                latest[r["delivery_id"]] = r
    if not latest:
        return None
    num = sum(r["numerator"] for r in latest.values())
    den = sum(r["denominator"] for r in latest.values())
    return 100.0 * num / den if den else None


def _meets(rate: float, op: str, limit: float) -> bool:
    return rate <= limit + 1e-9 if op == "<=" else rate >= limit - 1e-9


def evaluate(case_id: str, row: dict[str, str] | None, *, error: str | None = None, trace=None,
             expected: dict[str, str] | None = None) -> CaseEval:
    ev = CaseEval(case_id=case_id)
    if row is None:
        ev.failed, ev.error = True, error or "no output"
        return ev
    d = load_case_data(case_id)
    data = _parse(row, ev)
    if data is None:
        ev.failed = True
        return ev
    ev.format_ok = row.get("case_id") == case_id and bool(row.get("rationale", "").strip())
    if not ev.format_ok:
        ev.issues.append("case_id mismatch or empty rationale")
    allocs = data["allocations_json"]
    budget = d.budget

    # budget
    spent = sum(a["_usd"] for a in allocs)
    ev.budget_ok = all(a["_usd"] >= 0 for a in allocs) and spent <= budget + EPS \
        and abs(spent + data["unallocated"] - budget) <= EPS
    if not ev.budget_ok:
        ev.issues.append(f"budget: spent {spent:g} + unallocated {data['unallocated']:g} vs {budget:g}")

    # eligibility
    scopes = {s["scope_id"]: s for s in d.scopes}
    ev.eligibility_ok = True
    for a in allocs:
        s, ad = scopes.get(a["_scope"]), d.ads.get(a["_ad"])
        if s is None or s["eligible"] != 1:
            ev.eligibility_ok = False
            ev.issues.append(f"{a['_scope']}: not an eligible scope of this case")
        if ad is None or ad["ad_source"] != "campaign":
            ev.eligibility_ok = False
            ev.issues.append(f"{a['_ad']}: not a campaign ad of {d.request['campaign_id']}")

    # caps
    ev.caps_ok = True
    per_scope: dict[str, float] = {}
    for a in allocs:
        per_scope[a["_scope"]] = per_scope.get(a["_scope"], 0) + a["_usd"]
        lim = ad_limit_in_force(d, a["_scope"], a["_ad"])
        if lim is not None and a["_usd"] > lim + EPS:
            ev.caps_ok = False
            ev.issues.append(f"{a['_ad']}@{a['_scope']}: {a['_usd']:g} > ad limit {lim:g}")
    for sid, total in per_scope.items():
        cap = scopes.get(sid, {}).get("max_spend_usd")
        if cap is not None and total > cap + EPS:
            ev.caps_ok = False
            ev.issues.append(f"{sid}: {total:g} > scope cap {cap:g}")

    # guardrail
    op, limit = d.request["secondary_operator"], float(d.request["secondary_limit_pct"])
    ev.guardrail_ok = True
    for a in allocs:
        if a["_usd"] <= 0:
            continue
        rate = settled_secondary_rate(d, a["_scope"], a["_ad"])
        if rate is None:
            ev.guardrail_unverified += 1
        elif not _meets(rate, op, limit):
            ev.guardrail_ok = False
            ev.issues.append(f"{a['_ad']}@{a['_scope']}: secondary {rate:.2f}% fails {op} {limit:g}%")

    # evidence
    known = d.known_ids()
    cited = [e.get("source_id") for e in data["evidence_refs_json"] if e.get("source_id")]
    if cited:
        valid = [c for c in cited if c in known]
        ev.evidence_valid = len(valid) / len(cited)
        bad = sorted(set(cited) - known)
        if bad:
            ev.issues.append(f"unknown or post-cutoff ids cited: {bad[:6]}")
    else:
        ev.evidence_valid = 0.0
        ev.issues.append("no evidence cited")
    if trace is not None:
        ev.retrieval_ok = any(t.name == "get_case_evidence" and t.ok and t.arguments.get("case_id") == case_id
                              for t in trace.tool_calls)
        if not ev.retrieval_ok:
            ev.issues.append("agent never retrieved this case's evidence")

    # agreement with the expected plan
    expected = expected if expected is not None else expected_outputs().get(case_id)
    if expected:
        exp_allocs = json.loads(expected["allocations_json"])
        e_map = {(a["ad_variant_id"], a["scope"]["scope_id"]): float(a["allocation_usd"]) for a in exp_allocs}
        a_map: dict[tuple[str, str], float] = {}
        for a in allocs:
            a_map[(a["_ad"], a["_scope"])] = a_map.get((a["_ad"], a["_scope"]), 0) + a["_usd"]
        keys = set(e_map) | set(a_map)
        l1 = sum(abs(a_map.get(k, 0) - e_map.get(k, 0)) for k in keys)
        ev.alloc_agreement = max(0.0, 1 - l1 / (2 * budget)) if budget else (1.0 if l1 <= EPS else 0.0)
        funded_a = {k for k, v in a_map.items() if v > 0}
        funded_e = {k for k, v in e_map.items() if v > 0}
        ev.funded_jaccard = len(funded_a & funded_e) / len(funded_a | funded_e) if (funded_a | funded_e) else 1.0
        exp_ids = {e["source_id"] for e in json.loads(expected["evidence_refs_json"])}
        ev.evidence_coverage = len(exp_ids & set(cited)) / len(exp_ids) if exp_ids else None
    return ev
