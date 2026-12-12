"""LLM judge: scores a plan with the shared rubric, using a model different from the agent's."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from llm import Message, get_client, profile
from tools.evidence import get_case_evidence

RUBRIC_PATH = Path(__file__).resolve().parent / "rubrics.yaml"


class JudgeVerdict(BaseModel):
    evidence: int = Field(ge=1, le=5)
    reasoning: int = Field(ge=1, le=5)
    decision: int = Field(ge=1, le=5)
    verdict: Literal["pass", "partial", "fail"]
    notes: str = Field(description="2-4 sentences: the main reasons for the scores")


@dataclass
class JudgeAssignment:
    agent_profile: str
    judge_profile: str | None
    agent_model: str
    judge_model: str | None
    independent: bool
    reason: str


def model_id(profile_name: str) -> str:
    p = profile(profile_name)
    return f"{p.provider}:{p.model}"


def assign_judge(agent_profile: str, judge_candidates: list[str]) -> JudgeAssignment:
    """First judge profile whose provider:model differs from the agent's. A model never grades itself."""
    agent_model = model_id(agent_profile)
    for j in judge_candidates:
        if j == agent_profile:
            continue
        jm = model_id(j)
        if jm != agent_model:
            return JudgeAssignment(agent_profile, j, agent_model, jm, True, "different model")
    return JudgeAssignment(agent_profile, None, agent_model, None, False,
                           "no judge profile with a different model; LLM judging skipped for this agent")


def rubric() -> dict:
    return yaml.safe_load(RUBRIC_PATH.read_text(encoding="utf-8"))


def judge_case(judge_profile: str, case_id: str, row: dict[str, str], findings: dict,
               expected: dict[str, str] | None) -> JudgeVerdict:
    evidence = get_case_evidence(case_id)
    payload = {
        "rubric": rubric(),
        "request": evidence["request"],
        "evidence_visible_at_cutoff": {k: v for k, v in evidence.items() if k not in ("request", "brief")},
        "brief": evidence["brief"],
        "plan_under_review": row,
        "deterministic_findings": findings,
        "reference_plan": expected,
    }
    msgs = [Message.system("You are a strict reviewer of media-budget plans. Score the plan under review with the "
                           "rubric. The reference plan, when present, is one correct answer, not the only one. "
                           "Never reward length; check claims against the evidence."),
            Message.user(json.dumps(payload, ensure_ascii=False, default=str))]
    # no_fallback: a fallback could land on the agent's own model and let it grade itself
    return get_client(judge_profile, no_fallback=True).chat(msgs, response_schema=JudgeVerdict).parsed
