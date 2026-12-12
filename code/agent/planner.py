"""Campaign planner: one marketing request -> one output.csv row.

The model profile is a parameter (default AGENT_PROFILE) so the same code runs under any
model for comparisons. Evidence comes only from tools (cut at as_of in code); the
unallocated budget is computed deterministically from the model's allocations.
"""
from __future__ import annotations

import json
import time
from typing import Any, Literal

from pydantic import BaseModel, Field

from llm import LLMClient, Message, ToolCall

from .guard import enforce  # top-level on purpose: a missing file fails at startup, not once per case
from .loop import AGENT_PROFILE, ToolRegistry, run_agent_loop

GUARD_STEP = "enforce_constraints"  # trace name of the deterministic guard step
OUTPUT_COLUMNS = ["case_id", "allocations_json", "unallocated_budget_usd", "decision_metrics_json",
                  "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale"]


# ----------------------------------------------------------------------------- output schema
class ScopeRef(BaseModel):
    scope_id: str


class Allocation(BaseModel):
    ad_variant_id: str
    scope: ScopeRef
    allocation_usd: float = Field(ge=0)


class PrimaryMetric(BaseModel):
    name: str
    value: float | None
    unit: str
    status: Literal["confirmed", "pending", "unavailable", "partial_window", "projected"]


class SecondaryMetric(PrimaryMetric):
    operator: Literal["<=", ">="]
    limit: float
    meets_limit: bool | None


class DecisionMetric(BaseModel):
    ad_variant_id: str
    scope: ScopeRef
    primary: PrimaryMetric
    secondary: SecondaryMetric
    spend_usd: float | None = None
    qualifying_outcomes: int | None = None


class CreativeRecommendation(BaseModel):
    ad_variant_id: str | None
    element: str
    proposed_change: str
    reference: str | None = None
    reason: str | None = None
    source_id: str | None = None


class Comparison(BaseModel):
    status: Literal["analyzed", "proposed"]
    comparison_id: str | None
    arms: list[str]
    varied: list[str]
    held_fixed: list[str]
    finding: str | None = None
    decision_rule: str | None = None
    estimated_cost_usd: float | None = None
    available_for_test_usd: float | None = None
    fits_budget: bool | None = None
    fits_deadline: bool | None = None


class EvidenceRef(BaseModel):
    source_id: str
    detail: str


class CampaignPlan(BaseModel):
    allocations: list[Allocation]
    decision_metrics: list[DecisionMetric]
    creative_recommendations: list[CreativeRecommendation]
    comparisons: list[Comparison]
    evidence_refs: list[EvidenceRef]
    rationale: str


# keys dropped from the CSV when null (they only appear when relevant, as in sample_output.csv)
_DROP_IF_NULL = {"spend_usd", "qualifying_outcomes", "reference", "reason", "source_id", "finding", "decision_rule",
                 "estimated_cost_usd", "available_for_test_usd", "fits_budget", "fits_deadline"}

SYSTEM = """You are a media-planning analyst at a marketing agency. For one client request, decide which ads to fund, \
in which scopes, and how to split the budget; you may also recommend a creative edit or an A/B test.

Work only from tool results:
- The case evidence is in the user message inside <case_evidence>: request, brief, scopes, deliveries and every \
report visible at the request's as_of cutoff (later records are withheld), plus allocation_constraints computed in code.
- Call inspect_creative(ad_id, ...) only when a creative detail could change what you fund or test; cite the \
timestamp, image detail or line of copy it returns.

Rules:
- Fund only eligible scopes of this case (eligible = 1) and campaign ads (ad_source = campaign) that ran there.
- Fund only pairs with fundable=true in allocation_constraints, never above max_allocation_usd, keep each scope's \
total within scope_cap_usd and the total within budget_usd. Leave spending without supporting evidence unallocated. \
Plans breaking these rules are corrected by code before they are written.
- Optimise the request's objective (cost_per_outcome: lower is better; net_value: outcomes x value minus spend; \
max_confirmed_outcomes: most outcomes) and only fund ad/scope pairs whose settled secondary metric meets \
secondary_operator secondary_limit_pct. Count only outcomes matching success_event and the question's definition.
- Status: confirmed (settled by cutoff), pending (still expected), unavailable (no usable value), partial_window, \
projected. Use null for pending/undefined values and 0 for a measured zero.
- Credit a creative element only when a comparison isolates it. Proposed tests: comparison_id null, short arm names, \
decision_rule; add cost/budget/deadline fields only when the request gives prices or a date.
- evidence_refs: cite the exact source ids you relied on (case, scope, delivery, report, limit, comparison, segment).
- rationale: 2-4 sentences on how the plan fits the goal, budget and secondary limit.
Return the final plan in the required JSON schema."""


def _tools() -> ToolRegistry:
    from tools import INSPECT_CREATIVE

    return ToolRegistry([INSPECT_CREATIVE])  # evidence is preloaded by code; the model only inspects creatives


def _clean(obj: BaseModel) -> dict[str, Any]:
    def walk(v: Any) -> Any:
        if isinstance(v, dict):
            return {k: walk(x) for k, x in v.items() if not (k in _DROP_IF_NULL and x is None)}
        if isinstance(v, list):
            return [walk(x) for x in v]
        return v
    return walk(obj.model_dump(mode="json"))


def plan_to_row(case_id: str, budget: float, plan: CampaignPlan) -> dict[str, str]:
    data = _clean(plan)
    spent = round(sum(a["allocation_usd"] for a in data["allocations"]), 2)
    unallocated = round(budget - spent, 2)
    dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))  # noqa: E731
    return {"case_id": case_id, "allocations_json": dump(data["allocations"]),
            "unallocated_budget_usd": f"{unallocated:g}",
            "decision_metrics_json": dump(data["decision_metrics"]),
            "creative_recommendations_json": dump(data["creative_recommendations"]),
            "comparisons_json": dump(data["comparisons"]), "evidence_refs_json": dump(data["evidence_refs"]),
            "rationale": plan.rationale.replace("\r", " ").strip()}


def plan_case(case_id: str, profile: "str | LLMClient" = AGENT_PROFILE, *, max_turns: int = 8) -> dict[str, str]:
    import traces
    from tools.evidence import get_case_evidence, load_case_data, request_row

    req = request_row(case_id)
    tracer = traces.current()

    # 1. Evidence retrieval is done by code (never skipped, one model turn saved) and traced like a tool call.
    call = ToolCall(id=f"evidence_{case_id}", name="get_case_evidence", arguments={"case_id": case_id})
    started = time.monotonic()
    evidence = json.dumps(get_case_evidence(case_id), ensure_ascii=False, default=str, separators=(",", ":"))
    if tracer:
        tracer.tool_call(call_id=call.id, name=call.name, arguments=call.arguments, ok=True, result=evidence,
                         result_truncated=False, images=[], error=None,
                         duration_ms=int((time.monotonic() - started) * 1000))

    # 2. The model plans (it may still inspect creatives).
    # Evidence goes in the user turn as plain text: no synthetic tool call in the history, which providers
    # that sign their own tool calls (reasoning signatures) would reject.
    result = run_agent_loop(profile, [
        Message.system(SYSTEM),
        Message.user(f"Plan request {case_id} (campaign {req['campaign_id']}, budget ${req['budget_usd']}, "
                     f"as_of {req['as_of']}).\nQuestion: {req['question']}\n\n"
                     f"<case_evidence source=\"get_case_evidence\">\n{evidence}\n</case_evidence>"),
    ], _tools(), CampaignPlan, max_turns=max_turns, max_result_chars=60_000)
    if result.parsed is None:
        raise RuntimeError(f"{case_id}: no structured plan returned")

    # 3. Code enforces the hard constraints; every change is traced and noted in the rationale.
    started = time.monotonic()
    plan, adjustments = enforce(case_id, result.parsed, load_case_data(case_id))
    if adjustments:
        plan.rationale = (plan.rationale.rstrip() + " Code-enforced limits adjusted the plan: "
                          + "; ".join(adjustments[:4]) + ("; ..." if len(adjustments) > 4 else "") + ".")
    if tracer:
        tracer.tool_call(call_id=f"guard_{case_id}", name=GUARD_STEP, arguments={"case_id": case_id}, ok=True,
                         result=json.dumps({"adjustments": adjustments}, ensure_ascii=False), result_truncated=False,
                         images=[], error=None, duration_ms=int((time.monotonic() - started) * 1000))
    return plan_to_row(case_id, float(req["budget_usd"]), plan)
