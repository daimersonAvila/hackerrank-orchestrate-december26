"""Deterministic guard applied to every plan before it is written.

The model chooses what to fund; code enforces the hard constraints it cannot be trusted with:
  1. only eligible scopes of this case and campaign ads that ran there (allocation_constraints);
  2. only pairs whose settled secondary metric meets the limit (no settled data -> not funded);
  3. each pair within its ad limit, each scope within its cap, the total within the budget
     (money removed stays unallocated: unsupported spending is never moved elsewhere);
  4. evidence citations limited to ids that exist and were visible at as_of;
  5. output contract (dataset/output_json.md): pending values are null, a confirmed metric has a
     value (otherwise it is "unavailable"), proposed tests have comparison_id null and a decision_rule,
     analyzed comparisons carry a recorded comparison_id (inferred from their arms when unambiguous)
     and a finding; comparisons that cannot be made valid are dropped.
Every change is returned as a human-readable adjustment and written to the trace. Allocation changes
start with removed/merged/capped/trimmed; citation and contract fixes start with dropped/normalized.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from tools.evidence import CaseData, allocation_constraints, load_case_data

if TYPE_CHECKING:
    from .planner import CampaignPlan

EPS = 0.005


def enforce(case_id: str, plan: "CampaignPlan", data: CaseData | None = None) -> tuple["CampaignPlan", list[str]]:
    d = data or load_case_data(case_id)
    plan = plan.model_copy(deep=True)
    notes: list[str] = []
    allowed = {(c["ad_id"], c["scope_id"]): c for c in allocation_constraints(d)}

    # 1-2. eligibility and guardrail; merge duplicates
    merged: dict[tuple[str, str], float] = {}
    order: list[tuple[str, str]] = []
    for a in plan.allocations:
        key = (a.ad_variant_id, a.scope.scope_id)
        c = allowed.get(key)
        if c is None:
            notes.append(f"removed {key[0]}@{key[1]} ${a.allocation_usd:g}: not a campaign ad that ran in an eligible "
                         f"scope of this case")
            continue
        if not c["fundable"]:
            why = ("no settled secondary data" if c["settled_secondary_pct"] is None
                   else f"settled secondary {c['settled_secondary_pct']}% fails {c['secondary_rule']}%")
            notes.append(f"removed {key[0]}@{key[1]} ${a.allocation_usd:g}: {why}")
            continue
        if key in merged:
            notes.append(f"merged duplicate allocation {key[0]}@{key[1]}")
        else:
            order.append(key)
        merged[key] = merged.get(key, 0.0) + a.allocation_usd

    # 3a. ad limits
    for key in order:
        lim = allowed[key]["ad_limit_usd"]
        if lim is not None and merged[key] > lim + EPS:
            notes.append(f"capped {key[0]}@{key[1]} ${merged[key]:g} -> ${lim:g} (ad limit)")
            merged[key] = lim
    # 3b. scope caps (trim the later allocations of a scope first)
    for scope_id in dict.fromkeys(k[1] for k in order):
        cap = allowed[next(k for k in order if k[1] == scope_id)]["scope_cap_usd"]
        if cap is None:
            continue
        keys = [k for k in order if k[1] == scope_id]
        excess = sum(merged[k] for k in keys) - cap
        for k in reversed(keys):
            if excess <= EPS:
                break
            cut = min(merged[k], excess)
            merged[k] -= cut
            excess -= cut
            notes.append(f"trimmed {k[0]}@{k[1]} by ${cut:g} (scope cap ${cap:g})")
    # 3c. budget (trim the last allocations first)
    excess = sum(merged.values()) - d.budget
    for k in reversed(order):
        if excess <= EPS:
            break
        cut = min(merged[k], excess)
        merged[k] -= cut
        excess -= cut
        notes.append(f"trimmed {k[0]}@{k[1]} by ${cut:g} (budget ${d.budget:g})")

    from .planner import Allocation, ScopeRef

    plan.allocations = [Allocation(ad_variant_id=k[0], scope=ScopeRef(scope_id=k[1]), allocation_usd=round(merged[k], 2))
                        for k in order if round(merged[k], 2) > 0]

    # 4. citations
    known = d.known_ids()
    bad = [e.source_id for e in plan.evidence_refs if e.source_id not in known]
    if bad:
        plan.evidence_refs = [e for e in plan.evidence_refs if e.source_id in known]
        notes.append(f"dropped {len(bad)} citation(s) to unknown or post-cutoff ids: {sorted(set(bad))[:8]}")

    notes += _normalize_contract(plan, d)
    return plan, notes


def _normalize_contract(plan: "CampaignPlan", d: CaseData) -> list[str]:
    notes: list[str] = []
    for i, m in enumerate(plan.decision_metrics):
        for part_name in ("primary", "secondary"):
            part = getattr(m, part_name)
            if part.status == "pending" and part.value is not None:
                notes.append(f"normalized decision_metrics[{i}].{part_name}: pending value {part.value:g} -> null")
                part.value = None
                if part_name == "secondary":
                    part.meets_limit = None
            elif part.status == "confirmed" and part.value is None:
                notes.append(f"normalized decision_metrics[{i}].{part_name}: confirmed without a value -> unavailable")
                part.status = "unavailable"
                if part_name == "secondary":
                    part.meets_limit = None

    recorded = {t["comparison_id"] for t in d.ab_tests}
    arm_to_comp = {t["arm_id"]: t["comparison_id"] for t in d.ab_tests}
    kept = []
    for i, c in enumerate(plan.comparisons):
        if c.status == "proposed":
            if c.comparison_id is not None:
                notes.append(f"normalized comparisons[{i}]: proposed test comparison_id {c.comparison_id} -> null")
                c.comparison_id = None
            if not (c.decision_rule or "").strip():
                notes.append(f"dropped comparisons[{i}]: proposed test without a decision_rule")
                continue
        else:
            if c.comparison_id not in recorded:
                from_arms = {arm_to_comp[a] for a in c.arms if a in arm_to_comp}
                guess = from_arms if len(from_arms) == 1 else (recorded if len(recorded) == 1 else set())
                if len(guess) == 1:
                    new_id = next(iter(guess))
                    notes.append(f"normalized comparisons[{i}]: analyzed comparison_id {c.comparison_id} -> {new_id}")
                    c.comparison_id = new_id
                else:
                    notes.append(f"dropped comparisons[{i}]: analyzed comparison {c.comparison_id} matches no "
                                 f"recorded test of this case")
                    continue
            if not (c.finding or "").strip():
                notes.append(f"dropped comparisons[{i}]: analyzed comparison without a finding")
                continue
        kept.append(c)
    plan.comparisons = kept
    return notes
