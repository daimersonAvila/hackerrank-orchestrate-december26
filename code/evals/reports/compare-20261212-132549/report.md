# Model comparison

- Date: 2026-12-12 13:27  ·  config: `models.free.yaml`  ·  seed 7
- Sample: 12 sample requests with worked expected plans: case_02, case_03, case_05, case_06, case_08, case_13, case_18, case_20, case_23, case_27, case_32, case_35
- Same deterministic checks and rubric v1 for every model; `inspect_creative` uses the shared `vision` profile (openai:gemini-3.5-flash-lite)

## Judge assignment (a model never grades itself)

| Agent profile | Agent model | Judge profile | Judge model | Independent | Note |
|---|---|---|---|---|---|
| agent_main | openai:gemini-3.5-flash-lite | judge | openai:gemini-3.1-flash-lite | yes | different model |
| agent_alt | openai:gemini-3.1-flash-lite | judge_alt | openai:gemini-3.5-flash-lite | yes | different model |

## Results

| Metric | agent_main | agent_alt |
|---|---|---|
| Model | openai:gemini-3.5-flash-lite | openai:gemini-3.1-flash-lite |
| Failed requests | 0% | 50% |
| Budget reconciles | 92% | 50% |
| Eligible scopes/ads | 92% | 50% |
| Within caps | 42% | 42% |
| Secondary guardrail met | 50% | 17% |
| Funded pairs without settled guardrail data | 4 | 2 |
| All decision checks | 25% | 8% |
| Retrieved the case evidence | 83% | 50% |
| Cited ids valid at cutoff | 0.88 | 1.00 |
| Evidence coverage vs expected | 0.24 | 0.13 |
| Allocation agreement vs expected | 0.38 | 0.66 |
| Funded pairs Jaccard | 0.19 | 0.28 |
| Judge score (0-1) | 0.19 | 0.48 |
| Judge pass | 8% | 0% |
| Tokens per request | 12950 | 57042 |
| Cost per request | $0.0000 | $0.0000 |
| Total cost (agent + vision) | $0.0000 | $0.0000 |
| Judge cost | $0.0000 | $0.0000 |
| Fallbacks to another profile (agent fallback disabled; vision may still fall back) | 0 | 0 |
| Latency mean (s) | 0.01 | 6.32 |
| Latency p95 (s) | 0.03 | 16.69 |
| Quality score | 0.290 | 0.208 |
| Passed gate | no | no |

Quality = per-case weighted mean of allocation agreement (0.4), evidence coverage (0.2), all decision checks (0.2) and judge score (0.2; reweighted when no independent judge); failed requests score 0. Gate: failed ≤ 20% and budget/eligibility/caps/guardrail ≥ 80%.

## Recommendation

No profile passed the gate (failed requests <= 20% and budget/eligibility/caps/guardrail >= 80%). Fix the failures before a full run.

Caveat: 12 cases is a screening sample, not a benchmark; differences under ~0.05 in quality are within noise. Per-case details: `cases.csv`; traces: `traces/runs/compare-*/`.
