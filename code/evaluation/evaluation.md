# Evaluation

One verdict per scored request (500). Produced by `python -m evals.report_run` from `output.csv` and the agent traces in `traces/runs/`; no model is called. Each verdict lists the evidence retrieval, creative inspection, model calls, the code-enforced guard and the deterministic checks (budget, eligibility, caps, secondary limit, citations visible at as_of).

**Summary:** 473 PASS · 27 WARN · 0 FAIL

Verdicts: PASS = valid row, evidence retrieved, every hard limit met, citations valid. WARN = final row passes but code had to move money or the plan cites little evidence. FAIL = missing or invalid row, evidence not retrieved, or a hard limit still broken.

## case_36 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_36 (as_of 2026-12-16; 2 deliveries, 12 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_37 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_37 (as_of 2026-10-15; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_38 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_38 (as_of 2026-12-20; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_67, ad_68, ad_67, ad_68
- 7 model call(s) via agent_alt, vision (7 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_41 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_41 (as_of 2026-12-12; 3 deliveries, 14 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_43 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_43 (as_of 2026-03-24; 2 deliveries, 13 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_44 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_44 (as_of 2026-12-16; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_50, ad_51
- 4 model call(s) via agent_alt, vision (4 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_46 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_46 (as_of 2026-04-11; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_47 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_47 (as_of 2026-04-10; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_48 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_48 (as_of 2026-01-16; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_49 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_49 (as_of 2026-05-22; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_50 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_50 (as_of 2026-01-27; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_52 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_52 (as_of 2026-05-22; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_54 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_54 (as_of 2026-03-26; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_55 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_55 (as_of 2026-08-19; 3 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized decision_metrics[0].secondary: pending value 5.52 -> null; normalized decision_metrics[1].secondary: pending value 5.31 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_57 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_57 (as_of 2026-03-15; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_28, ad_29
- 4 model call(s) via agent_alt, vision (4 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id test_ad_cta_alignment -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_58 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_58 (as_of 2026-08-28; 4 deliveries, 10 outcome and 4 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_59 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_59 (as_of 2026-07-24; 3 deliveries, 10 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_60 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_60 (as_of 2026-05-23; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_61 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_61 (as_of 2026-09-17; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_63, ad_64, ad_164, ad_63, ad_64, ad_164, ad_64, ad_63
- 16 model call(s) via agent_alt, vision (16 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id test_football_explainer -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_62 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_62 (as_of 2026-10-07; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_63 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_63 (as_of 2026-03-13; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_64 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_64 (as_of 2026-08-27; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_132, ad_131, ad_134, ad_132, ad_131, ad_134, ad_131
- 15 model call(s) via agent_alt, vision (15 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_65 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_65 (as_of 2026-04-09; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- inspected creatives: ad_58, ad_61, ad_58, ad_61
- 4 model call(s) via agent_alt (4 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_67 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_67 (as_of 2026-06-19; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_124, ad_123
- 5 model call(s) via agent_alt, vision (5 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_68 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_68 (as_of 2026-09-27; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id test_engagement_target -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_70 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_70 (as_of 2026-09-23; 2 deliveries, 13 outcome and 2 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_71 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_71 (as_of 2026-07-16; 3 deliveries, 20 outcome and 7 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_200, ad_201
- 4 model call(s) via agent_alt, vision (4 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_72 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_72 (as_of 2026-11-21; 3 deliveries, 19 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_91, ad_85, ad_86, ad_88, ad_91
- 11 model call(s) via agent_alt, vision (11 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id test_flipkart_value_props -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_73 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_73 (as_of 2026-10-10; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_74 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_74 (as_of 2026-05-05; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_75 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_75 (as_of 2026-01-15; 3 deliveries, 6 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_54, ad_55, ad_54, ad_55, ad_54, ad_55, ad_54, ad_55
- 16 model call(s) via agent_alt, vision (16 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_76 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_76 (as_of 2026-12-11; 3 deliveries, 14 outcome and 7 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_77 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_77 (as_of 2026-08-22; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_78 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_78 (as_of 2026-09-25; 3 deliveries, 16 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_218, ad_219
- 4 model call(s) via agent_alt, vision (4 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_80 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_80 (as_of 2026-10-24; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_81 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_81 (as_of 2026-06-17; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_82 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_82 (as_of 2026-10-06; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: normalized decision_metrics[0].primary: confirmed without a value -> unavailable; normalized decision_metrics[1].primary: confirmed without a value -> unavailable; normalized comparisons[0]: proposed test comparison_id test_passing_result_creative -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_83 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_83 (as_of 2026-04-22; 3 deliveries, 17 outcome and 7 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_85 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_85 (as_of 2026-10-17; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_86 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_86 (as_of 2026-05-07; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_87 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_87 (as_of 2026-06-02; 2 deliveries, 12 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_88 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_88 (as_of 2026-01-27; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_89 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_89 (as_of 2026-05-16; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_90 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_90 (as_of 2026-12-19; 6 deliveries, 20 outcome and 8 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_91 — WARN
final plan meets every limit after code moved money (2 change(s)).
- evidence retrieved by code for case_91 (as_of 2026-04-07; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: merged duplicate allocation ad_58@scope_313; capped ad_58@scope_313 $110 -> $83 (ad limit); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_ad58_vs_ad61_scope313 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_93 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_93 (as_of 2026-11-06; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_94 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_94 (as_of 2026-05-22; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_99 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_99 (as_of 2026-12-20; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_100 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_100 (as_of 2026-05-05; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id comp_flavor_shot_test -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_101 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_101 (as_of 2026-07-24; 3 deliveries, 10 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_102 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_102 (as_of 2026-06-02; 2 deliveries, 13 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_103 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_103 (as_of 2026-01-15; 3 deliveries, 6 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_106 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_106 (as_of 2026-07-18; 3 deliveries, 19 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_107 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_107 (as_of 2026-03-27; 4 deliveries, 16 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_109 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_109 (as_of 2026-04-07; 3 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_111 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_111 (as_of 2026-11-15; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_112 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_112 (as_of 2026-11-20; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_113 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_113 (as_of 2026-04-07; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- inspected creatives: ad_58, ad_61, ad_58, ad_61, ad_58, ad_61
- 6 model call(s) via agent_alt (6 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_prompt_copy_us_eastern -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_114 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_114 (as_of 2026-07-01; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_115 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_115 (as_of 2026-12-17; 2 deliveries, 12 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_116 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_116 (as_of 2026-05-23; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_117 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_117 (as_of 2026-12-12; 6 deliveries, 20 outcome and 8 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_21, ad_23
- 4 model call(s) via agent_alt, vision (4 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_118 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_118 (as_of 2026-11-04; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_119 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_119 (as_of 2026-01-13; 3 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized decision_metrics[0].secondary: pending value 17.65 -> null; normalized decision_metrics[1].primary: pending value 30 -> null; normalized decision_metrics[1].secondary: pending value 18.06 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_121 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_121 (as_of 2026-09-23; 3 deliveries, 14 outcome and 3 secondary reports visible; 3 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: removed ad_93@scope_319 $60: settled secondary 13.11% fails <= 10%; normalized comparisons[0]: proposed test comparison_id test_size_cue_ca -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_122 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_122 (as_of 2026-07-22; 3 deliveries, 10 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: removed ad_101@scope_325 $37: settled secondary 10.71% fails <= 8%; normalized comparisons[0]: proposed test comparison_id test_crop_size_la -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_123 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_123 (as_of 2026-07-25; 3 deliveries, 10 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_124 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_124 (as_of 2026-02-04; 3 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_126 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_126 (as_of 2026-02-06; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_198, ad_199
- 4 model call(s) via agent_alt, vision (4 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_127 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_127 (as_of 2026-03-13; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_196, ad_197, ad_196, ad_197, ad_196, ad_197
- 10 model call(s) via agent_alt, vision (10 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_128 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_128 (as_of 2026-12-19; 3 deliveries, 14 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_129 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_129 (as_of 2026-02-18; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_131 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_131 (as_of 2026-12-20; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_132 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_132 (as_of 2026-12-18; 3 deliveries, 14 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_145, ad_09, ad_11, ad_145, ad_09, ad_145, ad_145
- 15 model call(s) via agent_alt, vision (15 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_133 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_133 (as_of 2026-01-17; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_134 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_134 (as_of 2026-12-12; 3 deliveries, 14 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_135 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_135 (as_of 2026-04-09; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_138 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_138 (as_of 2026-12-09; 3 deliveries, 14 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id london_video_experiment -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_139 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_139 (as_of 2026-03-24; 2 deliveries, 12 outcome and 4 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_140 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_140 (as_of 2026-02-08; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_141 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_141 (as_of 2026-07-26; 3 deliveries, 10 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_101, ad_102
- 5 model call(s) via agent_alt, vision (5 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_142 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_142 (as_of 2026-05-09; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_143 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_143 (as_of 2026-02-04; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized decision_metrics[0].primary: confirmed without a value -> unavailable; normalized decision_metrics[1].primary: confirmed without a value -> unavailable; normalized comparisons[0]: proposed test comparison_id comp_workflow_timing_test -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_145 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_145 (as_of 2026-09-25; 3 deliveries, 15 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_147 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_147 (as_of 2026-01-17; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_148 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_148 (as_of 2026-08-20; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_149 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_149 (as_of 2026-08-25; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_150 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_150 (as_of 2026-12-17; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_151 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_151 (as_of 2026-06-21; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_124, ad_123
- 5 model call(s) via agent_alt, vision (5 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_152 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_152 (as_of 2026-05-17; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_153 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_153 (as_of 2026-01-13; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_cost_ownership_clarity -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_155 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_155 (as_of 2026-06-19; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- inspected creatives: ad_124, ad_123, ad_124, ad_123, ad_124, ad_123, ad_124
- 15 model call(s) via agent_alt, vision (15 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_156 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_156 (as_of 2026-12-17; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_157 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_157 (as_of 2026-10-16; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_97, ad_98, ad_99
- 6 model call(s) via agent_alt, vision (6 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_158 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_158 (as_of 2026-06-17; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_123, ad_124, ad_123, ad_124, ad_123, ad_124, ad_123, ad_124
- 16 model call(s) via agent_alt, vision (16 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_160 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_160 (as_of 2026-12-13; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_161 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_161 (as_of 2026-09-26; 4 deliveries, 17 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_162 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_162 (as_of 2026-04-24; 3 deliveries, 16 outcome and 7 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_164 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_164 (as_of 2026-01-29; 3 deliveries, 7 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_165 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_165 (as_of 2026-10-06; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_passing_result_visibility -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_166 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_166 (as_of 2026-02-07; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_168 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_168 (as_of 2026-03-11; 3 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized decision_metrics[0].primary: confirmed without a value -> unavailable
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_169 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_169 (as_of 2026-08-22; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_170 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_170 (as_of 2026-10-25; 3 deliveries, 19 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_171 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_171 (as_of 2026-12-18; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_68, ad_67, ad_70, ad_68, ad_67, ad_70, ad_68
- 15 model call(s) via agent_alt, vision (15 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_172 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_172 (as_of 2026-04-22; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized decision_metrics[0].primary: confirmed without a value -> unavailable; normalized comparisons[0]: proposed test comparison_id test_ad_75_revision -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_173 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_173 (as_of 2026-12-19; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_175 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_175 (as_of 2026-11-14; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_176 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_176 (as_of 2026-03-28; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_177 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_177 (as_of 2026-12-16; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_178 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_178 (as_of 2026-08-22; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_179 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_179 (as_of 2026-12-20; 3 deliveries, 14 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_180 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_180 (as_of 2026-12-20; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_182 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_182 (as_of 2026-01-13; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- inspected creatives: ad_54, ad_55, ad_54, ad_55, ad_54, ad_55, ad_54
- 15 model call(s) via agent_alt, vision (15 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_183 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_183 (as_of 2026-12-19; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_184 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_184 (as_of 2026-04-25; 3 deliveries, 16 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_188 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_188 (as_of 2026-05-15; 3 deliveries, 6 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_189 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_189 (as_of 2026-11-13; 3 deliveries, 7 outcome and 6 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_190 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_190 (as_of 2026-07-26; 4 deliveries, 12 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_191 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_191 (as_of 2026-07-15; 2 deliveries, 16 outcome and 4 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_192 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_192 (as_of 2026-07-16; 3 deliveries, 20 outcome and 7 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: normalized decision_metrics[0].primary: confirmed without a value -> unavailable; normalized decision_metrics[1].primary: confirmed without a value -> unavailable
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_193 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_193 (as_of 2026-07-26; 4 deliveries, 12 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_195 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_195 (as_of 2026-05-05; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id test_flavor_shot_impact -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_196 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_196 (as_of 2026-07-04; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_197 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_197 (as_of 2026-04-24; 3 deliveries, 16 outcome and 7 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_198 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_198 (as_of 2026-07-05; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_199 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_199 (as_of 2026-12-18; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_200 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_200 (as_of 2026-07-04; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_201 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_201 (as_of 2026-03-25; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: trimmed ad_42@scope_760 by $80 (scope cap $80); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_202 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_202 (as_of 2026-12-18; 3 deliveries, 14 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_205 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_205 (as_of 2026-09-15; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_copy_clarity_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_207 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_207 (as_of 2026-08-25; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized decision_metrics[0].primary: confirmed without a value -> unavailable; normalized decision_metrics[1].primary: confirmed without a value -> unavailable; normalized comparisons[0]: proposed test comparison_id test_draft_benefit_order -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_208 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_208 (as_of 2026-03-14; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_209 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_209 (as_of 2026-01-15; 3 deliveries, 6 outcome and 6 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_210 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_210 (as_of 2026-10-06; 3 deliveries, 7 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id test_ad135_revision -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_211 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_211 (as_of 2026-12-19; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_212 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_212 (as_of 2026-06-18; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: trimmed ad_124@scope_772 by $77 (scope cap $77); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_213 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_213 (as_of 2026-04-10; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_214 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_214 (as_of 2026-11-20; 6 deliveries, 24 outcome and 10 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_215 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_215 (as_of 2026-07-04; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_216 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_216 (as_of 2026-03-26; 3 deliveries, 16 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_194, ad_195, ad_194, ad_195, ad_194, ad_195, ad_194, ad_195, ad_194, ad_195, ad_194, ad_195
- 20 model call(s) via agent_alt, vision (20 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_217 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_217 (as_of 2026-08-29; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_218 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_218 (as_of 2026-07-05; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_219 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_219 (as_of 2026-06-05; 4 deliveries, 16 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_221 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_221 (as_of 2026-11-11; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: normalized decision_metrics[0].primary: confirmed without a value -> unavailable; normalized decision_metrics[1].primary: confirmed without a value -> unavailable; normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_222 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_222 (as_of 2026-12-19; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_224 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_224 (as_of 2026-10-14; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_first_order_cue_placement -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_225 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_225 (as_of 2026-05-19; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_226 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_226 (as_of 2026-04-26; 3 deliveries, 16 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_227 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_227 (as_of 2026-06-17; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_228 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_228 (as_of 2026-02-06; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_198, ad_199, ad_198, ad_199, ad_198, ad_199, ad_198, ad_199
- 16 model call(s) via agent_alt, vision (16 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_229 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_229 (as_of 2026-12-13; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_231 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_231 (as_of 2026-02-22; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_232 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_232 (as_of 2026-07-22; 3 deliveries, 11 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_233 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_233 (as_of 2026-03-11; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_fewer_than_four_phones -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_234 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_234 (as_of 2026-02-07; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_235 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_235 (as_of 2026-01-13; 3 deliveries, 7 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_236 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_236 (as_of 2026-06-04; 3 deliveries, 14 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_13, ad_146, ad_12
- 6 model call(s) via agent_alt, vision (6 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_ad13_vs_ad146_pickup_ui -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_237 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_237 (as_of 2026-12-11; 3 deliveries, 14 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_238 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_238 (as_of 2026-10-14; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_240 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_240 (as_of 2026-10-10; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_241 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_241 (as_of 2026-02-20; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_242 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_242 (as_of 2026-10-16; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_97, ad_98, ad_97, ad_98, ad_99, ad_99, ad_97, ad_98
- 16 model call(s) via agent_alt, vision (16 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id test_early_cue_placement -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_243 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_243 (as_of 2026-06-21; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_244 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_244 (as_of 2026-02-21; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_245 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_245 (as_of 2026-05-15; 3 deliveries, 7 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_246 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_246 (as_of 2026-10-08; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_206, ad_207
- 4 model call(s) via agent_alt, vision (4 replayed from cache)
- guard: normalized decision_metrics[0].primary: confirmed without a value -> unavailable
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_247 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_247 (as_of 2026-08-27; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_249 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_249 (as_of 2026-06-05; 6 deliveries, 22 outcome and 8 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_250 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_250 (as_of 2026-01-16; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_54, ad_161
- 4 model call(s) via agent_alt, vision (4 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_251 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_251 (as_of 2026-05-08; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_253 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_253 (as_of 2026-12-16; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_254 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_254 (as_of 2026-05-05; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- inspected creatives: ad_127, ad_128, ad_127, ad_128, ad_127, ad_128, ad_127, ad_128
- 16 model call(s) via agent_alt, vision (16 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_255 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_255 (as_of 2026-04-10; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_256 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_256 (as_of 2026-11-18; 3 deliveries, 19 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_257 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_257 (as_of 2026-09-17; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_63, ad_64, ad_164, ad_63, ad_164, ad_63, ad_164, ad_63
- 16 model call(s) via agent_alt, vision (16 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id test_br_explainer -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_258 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_258 (as_of 2026-10-22; 3 deliveries, 19 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_260 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_260 (as_of 2026-08-19; 3 deliveries, 7 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_261 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_261 (as_of 2026-01-28; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_263 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_263 (as_of 2026-04-07; 3 deliveries, 7 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_264 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_264 (as_of 2026-02-18; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_finance_examples_impact -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_265 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_265 (as_of 2026-05-14; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: trimmed ad_34@scope_808 by $75 (scope cap $75); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_266 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_266 (as_of 2026-01-14; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: trimmed ad_55@scope_810 by $65 (scope cap $65); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_267 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_267 (as_of 2026-08-21; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_47, ad_46, ad_47, ad_46, ad_49, ad_49
- 13 model call(s) via agent_alt, vision (2 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_268 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_268 (as_of 2026-11-13; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_270 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_270 (as_of 2026-07-25; 6 deliveries, 16 outcome and 8 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_272 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_272 (as_of 2026-12-18; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_273 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_273 (as_of 2026-12-20; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_274 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_274 (as_of 2026-01-31; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_275 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_275 (as_of 2026-04-26; 3 deliveries, 16 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_276 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_276 (as_of 2026-08-21; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_47, ad_46, ad_49, ad_46, ad_47, ad_49, ad_46
- 15 model call(s) via agent_alt, vision
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_277 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_277 (as_of 2026-11-15; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_281 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_281 (as_of 2026-10-06; 3 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_282 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_282 (as_of 2026-05-15; 3 deliveries, 6 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_283 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_283 (as_of 2026-03-28; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_285 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_285 (as_of 2026-06-21; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_287 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_287 (as_of 2026-05-23; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_288 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_288 (as_of 2026-03-15; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_289 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_289 (as_of 2026-10-09; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_290 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_290 (as_of 2026-05-06; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_291 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_291 (as_of 2026-05-07; 3 deliveries, 6 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_293 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_293 (as_of 2026-06-02; 3 deliveries, 14 outcome and 4 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_294 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_294 (as_of 2026-03-14; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_295 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_295 (as_of 2026-01-30; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_296 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_296 (as_of 2026-06-17; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_297 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_297 (as_of 2026-05-08; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_298 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_298 (as_of 2026-05-13; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_299 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_299 (as_of 2026-10-10; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_300 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_300 (as_of 2026-10-25; 3 deliveries, 19 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_302 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_302 (as_of 2026-07-17; 3 deliveries, 18 outcome and 7 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_303 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_303 (as_of 2026-05-15; 3 deliveries, 6 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_304 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_304 (as_of 2026-06-19; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_124, ad_123, ad_126, ad_124
- 9 model call(s) via agent_alt, vision
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_sku_order_ad124 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_305 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_305 (as_of 2026-01-29; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_212, ad_213, ad_02
- 6 model call(s) via agent_alt, vision (3 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_306 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_306 (as_of 2026-09-19; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_307 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_307 (as_of 2026-03-26; 3 deliveries, 14 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_308 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_308 (as_of 2026-08-27; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_309 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_309 (as_of 2026-11-08; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_38, ad_37, ad_38, ad_37, ad_38, ad_38, ad_38
- 15 model call(s) via agent_alt, vision (3 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_311 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_311 (as_of 2026-08-25; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_312 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_312 (as_of 2026-12-17; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_313 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_313 (as_of 2026-07-01; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_314 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_314 (as_of 2026-11-15; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_315 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_315 (as_of 2026-07-14; 2 deliveries, 17 outcome and 2 secondary reports visible; 4 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_316 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_316 (as_of 2026-02-21; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_317 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_317 (as_of 2026-03-14; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_28, ad_151
- 4 model call(s) via agent_alt, vision (3 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_318 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_318 (as_of 2026-11-07; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_319 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_319 (as_of 2026-11-04; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_explicit_model_check -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_320 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_320 (as_of 2026-07-14; 3 deliveries, 18 outcome and 3 secondary reports visible; 4 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_322 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_322 (as_of 2026-07-26; 3 deliveries, 10 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_323 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_323 (as_of 2026-01-29; 3 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_325 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_325 (as_of 2026-08-23; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_326 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_326 (as_of 2026-04-09; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_61, ad_58, ad_59, ad_61, ad_61, ad_61, ad_61
- 8 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_327 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_327 (as_of 2026-11-17; 2 deliveries, 16 outcome and 6 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_328 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_328 (as_of 2026-07-14; 3 deliveries, 18 outcome and 3 secondary reports visible; 4 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: normalized comparisons[0]: proposed test comparison_id comp_fit_test_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_329 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_329 (as_of 2026-05-21; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- inspected creatives: ad_71, ad_72, ad_71
- 6 model call(s) via agent_alt, vision
- guard: normalized comparisons[0]: proposed test comparison_id test_campaign_code_clarity -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_330 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_330 (as_of 2026-12-10; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_331 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_331 (as_of 2026-11-21; 3 deliveries, 19 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_332 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_332 (as_of 2026-08-19; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_audience_explicit_copy -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_333 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_333 (as_of 2026-05-19; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_parlour_name_order -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_334 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_334 (as_of 2026-12-10; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_335 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_335 (as_of 2026-05-14; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_336 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_336 (as_of 2026-09-19; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_337 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_337 (as_of 2026-02-21; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_339 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_339 (as_of 2026-12-18; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_340 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_340 (as_of 2026-02-07; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_342 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_342 (as_of 2026-07-25; 6 deliveries, 16 outcome and 8 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_343 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_343 (as_of 2026-07-03; 3 deliveries, 6 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_346 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_346 (as_of 2026-09-25; 3 deliveries, 14 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_347 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_347 (as_of 2026-11-07; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_348 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_348 (as_of 2026-05-13; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_33, ad_34, ad_33, ad_34, ad_33, ad_33 [7]s, ad_33
- 15 model call(s) via agent_alt, vision
- guard: normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_349 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_349 (as_of 2026-02-20; 3 deliveries, 6 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_350 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_350 (as_of 2026-07-05; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_351 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_351 (as_of 2026-11-07; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_352 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_352 (as_of 2026-03-11; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: removed ad_29@scope_299 $71: settled secondary 13.11% fails <= 10%; dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_fewer_phones_eligibility -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_353 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_353 (as_of 2026-10-22; 3 deliveries, 19 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_354 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_354 (as_of 2026-01-17; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_355 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_355 (as_of 2026-11-14; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_358 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_358 (as_of 2026-11-13; 3 deliveries, 6 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_359 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_359 (as_of 2026-07-18; 3 deliveries, 19 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_360 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_360 (as_of 2026-12-20; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_361 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_361 (as_of 2026-11-21; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_362 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_362 (as_of 2026-11-07; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_364 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_364 (as_of 2026-06-21; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_365 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_365 (as_of 2026-05-06; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_128@scope_878 by $80 (budget $160); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_366 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_366 (as_of 2026-03-11; 3 deliveries, 7 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_367 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_367 (as_of 2026-06-03; 2 deliveries, 12 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_370 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_370 (as_of 2026-03-25; 2 deliveries, 12 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_371 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_371 (as_of 2026-04-26; 3 deliveries, 17 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_372 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_372 (as_of 2026-07-17; 6 deliveries, 24 outcome and 10 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_374 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_374 (as_of 2026-05-13; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_compatibility_lead -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_375 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_375 (as_of 2026-02-04; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized decision_metrics[0].primary: confirmed without a value -> unavailable; normalized decision_metrics[1].primary: confirmed without a value -> unavailable; normalized comparisons[0]: proposed test comparison_id comp_workflow_timing_test -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_376 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_376 (as_of 2026-10-23; 3 deliveries, 20 outcome and 7 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_377 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_377 (as_of 2026-06-06; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_378 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_378 (as_of 2026-07-25; 3 deliveries, 10 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_379 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_379 (as_of 2026-10-08; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_380 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_380 (as_of 2026-12-11; 3 deliveries, 15 outcome and 8 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_382 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_382 (as_of 2026-10-23; 3 deliveries, 19 outcome and 9 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_383 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_383 (as_of 2026-11-17; 2 deliveries, 16 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_pin_code_eligibility -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_384 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_384 (as_of 2026-09-27; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: normalized comparisons[0]: proposed test comparison_id test_new_balance_cta_impact -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_385 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_385 (as_of 2026-10-15; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_386 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_386 (as_of 2026-10-21; 2 deliveries, 16 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: normalized comparisons[0]: proposed test comparison_id test_mode_prompt_test -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_387 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_387 (as_of 2026-07-04; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_388 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_388 (as_of 2026-11-19; 3 deliveries, 20 outcome and 7 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_216, ad_217
- 4 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_389 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_389 (as_of 2026-01-15; 3 deliveries, 7 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_390 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_390 (as_of 2026-07-14; 2 deliveries, 16 outcome and 2 secondary reports visible; 5 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized decision_metrics[1].primary: confirmed without a value -> unavailable
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_391 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_391 (as_of 2026-07-03; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_220, ad_221
- 4 model call(s) via agent_alt, vision
- guard: normalized decision_metrics[0].primary: confirmed without a value -> unavailable; normalized decision_metrics[1].primary: confirmed without a value -> unavailable
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_392 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_392 (as_of 2026-02-18; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_finance_examples_01 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_393 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_393 (as_of 2026-01-30; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_394 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_394 (as_of 2026-06-05; 6 deliveries, 22 outcome and 8 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_192, ad_193, ad_192, ad_193, ad_192, ad_193, ad_192, ad_193
- 16 model call(s) via agent_alt, vision (6 replayed from cache)
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_395 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_395 (as_of 2026-11-21; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_396 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_396 (as_of 2026-08-20; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_47@scope_898 by $60 (scope cap $60); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_397 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_397 (as_of 2026-05-07; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_208, ad_209
- 4 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_398 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_398 (as_of 2026-10-07; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_136@scope_901 by $62 (budget $125); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_399 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_399 (as_of 2026-06-20; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_400 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_400 (as_of 2026-08-20; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_401 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_401 (as_of 2026-08-19; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_audience_explicit_copy -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_402 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_402 (as_of 2026-12-16; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_404 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_404 (as_of 2026-12-16; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_406 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_406 (as_of 2026-02-04; 3 deliveries, 7 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_407 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_407 (as_of 2026-12-18; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_51, ad_50, ad_53, ad_51, ad_53
- 11 model call(s) via agent_alt, vision
- guard: normalized comparisons[0]: proposed test comparison_id test_delivery_promise_ad51 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_408 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_408 (as_of 2026-02-08; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_409 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_409 (as_of 2026-01-29; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_212, ad_213, ad_212, ad_213
- 8 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_411 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_411 (as_of 2026-11-20; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_85, ad_171, ad_86, ad_88, ad_91
- 10 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_412 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_412 (as_of 2026-06-05; 4 deliveries, 16 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_13, ad_146, ad_146, ad_13, ad_146, ad_13, ad_146, ad_146
- 16 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_413 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_413 (as_of 2026-05-09; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_414 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_414 (as_of 2026-09-23; 3 deliveries, 14 outcome and 3 secondary reports visible; 3 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: removed ad_93@scope_321 $18: settled secondary 13.11% fails <= 10%; normalized comparisons[0]: proposed test comparison_id test_size_cue_early -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_415 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_415 (as_of 2026-12-19; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_416 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_416 (as_of 2026-10-21; 2 deliveries, 16 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: normalized comparisons[0]: proposed test comparison_id test_mode_timing_comparison -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_417 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_417 (as_of 2026-02-22; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_418 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_418 (as_of 2026-05-19; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_419 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_419 (as_of 2026-01-28; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_05@scope_906 by $60 (scope cap $60); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_421 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_421 (as_of 2026-02-18; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_422 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_422 (as_of 2026-01-27; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_423 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_423 (as_of 2026-09-16; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_424 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_424 (as_of 2026-08-22; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_425 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_425 (as_of 2026-10-18; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_426 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_426 (as_of 2026-12-09; 3 deliveries, 14 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_427 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_427 (as_of 2026-10-09; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_429 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_429 (as_of 2026-10-23; 3 deliveries, 18 outcome and 9 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_430 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_430 (as_of 2026-12-17; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_431 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_431 (as_of 2026-02-20; 3 deliveries, 7 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_432 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_432 (as_of 2026-12-09; 3 deliveries, 15 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_433 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_433 (as_of 2026-02-22; 4 deliveries, 8 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id comp_01 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_434 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_434 (as_of 2026-09-18; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_435 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_435 (as_of 2026-07-03; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_220, ad_221, ad_83
- 6 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_436 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_436 (as_of 2026-12-17; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_437 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_437 (as_of 2026-05-08; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_438 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_438 (as_of 2026-04-10; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_440 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_440 (as_of 2026-03-13; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_441 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_441 (as_of 2026-08-20; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_442 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_442 (as_of 2026-06-02; 3 deliveries, 14 outcome and 4 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_13, ad_12
- 4 model call(s) via agent_alt, vision
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_443 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_443 (as_of 2026-09-16; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_444 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_444 (as_of 2026-11-18; 3 deliveries, 19 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_446 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_446 (as_of 2026-07-22; 3 deliveries, 10 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: removed ad_101@scope_323 $54: settled secondary 10.71% fails <= 8%; normalized comparisons[0]: proposed test comparison_id test_product_crop_size -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_447 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_447 (as_of 2026-01-30; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_448 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_448 (as_of 2026-10-18; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_449 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_449 (as_of 2026-09-26; 4 deliveries, 16 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_450 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_450 (as_of 2026-05-08; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_451 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_451 (as_of 2026-12-18; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_50, ad_51, ad_53, ad_50, ad_51, ad_53, ad_50
- 15 model call(s) via agent_alt, vision
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_delivery_promise_ad50 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_452 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_452 (as_of 2026-05-21; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_72, ad_71, ad_73, ad_72, ad_73, ad_71, ad_72
- 15 model call(s) via agent_alt, vision
- guard: normalized comparisons[0]: proposed test comparison_id test_parlour_name_first -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_453 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_453 (as_of 2026-10-18; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_454 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_454 (as_of 2026-11-06; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_455 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_455 (as_of 2026-11-19; 3 deliveries, 20 outcome and 7 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_456 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_456 (as_of 2026-03-26; 3 deliveries, 16 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_194, ad_195
- 4 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_457 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_457 (as_of 2026-05-22; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_458 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_458 (as_of 2026-12-19; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_459 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_459 (as_of 2026-02-22; 4 deliveries, 8 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_opening_copy_01 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_460 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_460 (as_of 2026-06-20; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_461 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_461 (as_of 2026-10-18; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_462 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_462 (as_of 2026-12-17; 2 deliveries, 12 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_463 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_463 (as_of 2026-09-24; 3 deliveries, 15 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_464 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_464 (as_of 2026-12-19; 6 deliveries, 20 outcome and 8 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_465 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_465 (as_of 2026-11-04; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_model_check_efficacy -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_466 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_466 (as_of 2026-12-20; 3 deliveries, 14 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_467 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_467 (as_of 2026-06-03; 2 deliveries, 12 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_12@scope_946 by $65 (budget $130)
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_468 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_468 (as_of 2026-06-18; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_124@scope_948 by $77 (budget $155); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_469 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_469 (as_of 2026-11-08; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_470 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_470 (as_of 2026-07-24; 3 deliveries, 11 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_471 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_471 (as_of 2026-05-16; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_153, ad_33, ad_34, ad_153, ad_33, ad_34, ad_153
- 15 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_472 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_472 (as_of 2026-12-17; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_473 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_473 (as_of 2026-11-05; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_474 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_474 (as_of 2026-06-20; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_477 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_477 (as_of 2026-06-04; 3 deliveries, 14 outcome and 5 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_479 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_479 (as_of 2026-07-17; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_480 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_480 (as_of 2026-04-08; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_61@scope_956 by $67 (budget $135); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_481 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_481 (as_of 2026-10-25; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_482 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_482 (as_of 2026-07-22; 3 deliveries, 12 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_483 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_483 (as_of 2026-12-20; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_484 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_484 (as_of 2026-09-18; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_485 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_485 (as_of 2026-08-23; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_486 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_486 (as_of 2026-09-18; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_487 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_487 (as_of 2026-01-27; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_488 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_488 (as_of 2026-04-23; 2 deliveries, 14 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_76@scope_962 by $77 (budget $155); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_490 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_490 (as_of 2026-04-22; 3 deliveries, 16 outcome and 7 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: removed ad_76@scope_317 $41: settled secondary 20.69% fails <= 18%; dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_booking_cue_london -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_491 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_491 (as_of 2026-08-28; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_492 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_492 (as_of 2026-06-18; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_494 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_494 (as_of 2026-12-20; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_495 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_495 (as_of 2026-08-25; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized decision_metrics[0].primary: confirmed without a value -> unavailable; normalized decision_metrics[1].primary: confirmed without a value -> unavailable; normalized comparisons[0]: proposed test comparison_id test_draft_benefit_order -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_497 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_497 (as_of 2026-02-08; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_498 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_498 (as_of 2026-12-16; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- inspected creatives: ad_67, ad_68, ad_67, ad_68, ad_67, ad_68, ad_67, ad_68
- 16 model call(s) via agent_alt, vision (2 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_499 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_499 (as_of 2026-03-25; 2 deliveries, 12 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_42@scope_971 by $80 (budget $160); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_500 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_500 (as_of 2026-11-11; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_501 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_501 (as_of 2026-09-18; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_502 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_502 (as_of 2026-01-31; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_503 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_503 (as_of 2026-10-09; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_505 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_505 (as_of 2026-07-15; 3 deliveries, 19 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_507 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_507 (as_of 2026-11-08; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_510 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_510 (as_of 2026-08-29; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_132, ad_131, ad_131, ad_132
- 9 model call(s) via agent_alt, vision (2 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_512 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_512 (as_of 2026-12-17; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_513 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_513 (as_of 2026-07-24; 3 deliveries, 10 outcome and 6 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_514 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_514 (as_of 2026-09-24; 2 deliveries, 12 outcome and 2 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_515 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_515 (as_of 2026-05-19; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_parlour_name_position -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_516 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_516 (as_of 2026-12-18; 3 deliveries, 14 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_517 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_517 (as_of 2026-05-17; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_518 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_518 (as_of 2026-05-07; 3 deliveries, 7 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_519 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_519 (as_of 2026-02-21; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_520 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_520 (as_of 2026-06-04; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_521 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_521 (as_of 2026-04-26; 3 deliveries, 16 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_522 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_522 (as_of 2026-09-23; 2 deliveries, 12 outcome and 2 secondary reports visible; 3 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_523 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_523 (as_of 2026-11-17; 2 deliveries, 16 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_pin_code_eligibility -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_525 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_525 (as_of 2026-10-21; 3 deliveries, 19 outcome and 7 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_526 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_526 (as_of 2026-10-15; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_98@scope_990 by $65 (scope cap $65); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_528 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_528 (as_of 2026-10-17; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_529 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_529 (as_of 2026-09-24; 3 deliveries, 15 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt (1 replayed from cache)
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_531 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_531 (as_of 2026-10-24; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_107, ad_177
- 4 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_532 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_532 (as_of 2026-12-16; 2 deliveries, 12 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_533 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_533 (as_of 2026-03-24; 3 deliveries, 14 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_534 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_534 (as_of 2026-08-29; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_535 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_535 (as_of 2026-09-15; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_536 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_536 (as_of 2026-10-23; 3 deliveries, 20 outcome and 7 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_204, ad_205, ad_204 [0, 5, 10, 15, 20, 25]s, ad_205 [0, 5, 10, 15, 20, 25]s
- 7 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_537 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_537 (as_of 2026-01-14; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_538 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_538 (as_of 2026-12-12; 6 deliveries, 20 outcome and 8 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_539 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_539 (as_of 2026-01-30; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_541 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_541 (as_of 2026-11-14; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_542 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_542 (as_of 2026-10-25; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_543 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_543 (as_of 2026-11-20; 6 deliveries, 24 outcome and 10 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_544 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_544 (as_of 2026-07-15; 2 deliveries, 16 outcome and 4 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_545 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_545 (as_of 2026-10-14; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_546 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_546 (as_of 2026-03-12; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_547 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_547 (as_of 2026-06-20; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_548 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_548 (as_of 2026-02-06; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- inspected creatives: ad_113, ad_114, ad_113, ad_114
- 7 model call(s) via agent_alt, vision
- guard: normalized comparisons[0]: proposed test comparison_id test_verification_guide -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_550 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_550 (as_of 2026-12-19; 3 deliveries, 14 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_551 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_551 (as_of 2026-10-10; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_552 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_552 (as_of 2026-09-16; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_553 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_553 (as_of 2026-11-15; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_554 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_554 (as_of 2026-02-06; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_555 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_555 (as_of 2026-09-15; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_556 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_556 (as_of 2026-03-12; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_557 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_557 (as_of 2026-12-17; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_559 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_559 (as_of 2026-12-16; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_561 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_561 (as_of 2026-12-19; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_562 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_562 (as_of 2026-01-17; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_565 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_565 (as_of 2026-08-28; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_567 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_567 (as_of 2026-11-05; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_568 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_568 (as_of 2026-12-16; 2 deliveries, 13 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_569 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_569 (as_of 2026-12-16; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_570 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_570 (as_of 2026-06-04; 3 deliveries, 14 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_571 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_571 (as_of 2026-12-09; 3 deliveries, 16 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized decision_metrics[0].primary: confirmed without a value -> unavailable
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_572 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_572 (as_of 2026-08-27; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_131, ad_132, ad_134, ad_131, ad_132, ad_134, ad_131
- 15 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_573 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_573 (as_of 2026-02-08; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_574 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_574 (as_of 2026-05-14; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_34@scope_1028 by $75 (budget $150)
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_575 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_575 (as_of 2026-05-14; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_34@scope_1029 by $75 (scope cap $75); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_576 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_576 (as_of 2026-04-08; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_577 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_577 (as_of 2026-12-20; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_578 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_578 (as_of 2026-10-21; 3 deliveries, 20 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: normalized comparisons[0]: proposed test comparison_id test_ad107_revision -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_579 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_579 (as_of 2026-02-20; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_580 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_580 (as_of 2026-07-05; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_581 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_581 (as_of 2026-12-18; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_67, ad_68
- 4 model call(s) via agent_alt, vision
- guard: normalized comparisons[0]: proposed test comparison_id test_retailer_availability_order -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_582 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_582 (as_of 2026-05-23; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_584 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_584 (as_of 2026-03-25; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_585 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_585 (as_of 2026-07-15; 3 deliveries, 19 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_586 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_586 (as_of 2026-04-24; 3 deliveries, 17 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_587 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_587 (as_of 2026-04-11; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_58, ad_61, ad_58, ad_61
- 4 model call(s) via agent_alt
- guard: normalized comparisons[0]: proposed test comparison_id test_ad_copy_value_prop -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_588 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_588 (as_of 2026-09-25; 3 deliveries, 16 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_218, ad_219, ad_218, ad_219, ad_173
- 9 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_589 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_589 (as_of 2026-12-17; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_51@scope_1038 by $62 (budget $125); dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_590 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_590 (as_of 2026-08-29; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_591 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_591 (as_of 2026-06-18; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_123, ad_124
- 4 model call(s) via agent_alt, vision
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_592 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_592 (as_of 2026-04-22; 3 deliveries, 16 outcome and 7 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: removed ad_76@scope_315 $57: settled secondary 20.69% fails <= 18%; normalized comparisons[0]: proposed test comparison_id test_booking_cue_london -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_593 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_593 (as_of 2026-11-14; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_595 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_595 (as_of 2026-05-21; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: normalized comparisons[0]: proposed test comparison_id test_parlour_name_position -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_596 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_596 (as_of 2026-03-27; 4 deliveries, 16 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_597 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_597 (as_of 2026-12-16; 2 deliveries, 12 outcome and 4 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_598 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_598 (as_of 2026-05-13; 3 deliveries, 6 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_compatibility_lead -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_599 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_599 (as_of 2026-04-09; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_58, ad_61, ad_59, ad_58, ad_61, ad_59, ad_58, ad_61
- 8 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_600 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_600 (as_of 2026-09-15; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id test_plain_copy_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_601 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_601 (as_of 2026-06-06; 3 deliveries, 15 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_17, ad_13, ad_12
- 6 model call(s) via agent_alt, vision (1 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id test_starbucks_bundle_offer -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_602 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_602 (as_of 2026-08-28; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_603 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_603 (as_of 2026-12-19; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_604 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_604 (as_of 2026-05-21; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_605 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_605 (as_of 2026-12-17; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_68, ad_67, ad_68, ad_67, ad_68, ad_67, ad_68
- 15 model call(s) via agent_alt, vision
- guard: trimmed ad_68@scope_1053 by $72 (scope cap $72)
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_606 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_606 (as_of 2026-12-20; 4 deliveries, 8 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_607 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_607 (as_of 2026-11-08; 4 deliveries, 9 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_608 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_608 (as_of 2026-03-14; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_609 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_609 (as_of 2026-11-11; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- inspected creatives: ad_139, ad_140, ad_139, ad_140
- 8 model call(s) via agent_alt, vision (2 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id comp_001 -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_610 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_610 (as_of 2026-06-19; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- inspected creatives: ad_123, ad_124, ad_126, ad_123, ad_124, ad_126, ad_126
- 15 model call(s) via agent_alt, vision (1 replayed from cache)
- guard: normalized comparisons[0]: proposed test comparison_id test_sku_first_copy -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_611 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_611 (as_of 2026-10-09; 6 deliveries, 12 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_612 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_612 (as_of 2026-03-13; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_196, ad_197
- 4 model call(s) via agent_alt, vision
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_613 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_613 (as_of 2026-02-07; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_614 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_614 (as_of 2026-12-11; 3 deliveries, 14 outcome and 5 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_617 — WARN
final plan meets every limit after code moved money (1 change(s)).
- evidence retrieved by code for case_617 (as_of 2026-09-24; 2 deliveries, 12 outcome and 2 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: trimmed ad_93@scope_1067 by $62 (budget $125)
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_618 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_618 (as_of 2026-03-24; 3 deliveries, 14 outcome and 5 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_619 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_619 (as_of 2026-07-01; 2 deliveries, 4 outcome and 2 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_620 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_620 (as_of 2026-09-16; 3 deliveries, 7 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_621 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_621 (as_of 2026-11-17; 2 deliveries, 17 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_622 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_622 (as_of 2026-10-15; 2 deliveries, 4 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_624 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_624 (as_of 2026-07-17; 6 deliveries, 24 outcome and 10 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_625 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_625 (as_of 2026-04-24; 3 deliveries, 16 outcome and 7 secondary reports visible; 2 records after the cutoff withheld)
- inspected creatives: ad_75, ad_76
- 4 model call(s) via agent_alt, vision
- guard: dropped comparisons[0]: analyzed comparison None matches no recorded test of this case
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_626 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_626 (as_of 2026-07-03; 3 deliveries, 7 outcome and 3 secondary reports visible; 1 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_627 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_627 (as_of 2026-11-13; 3 deliveries, 8 outcome and 3 secondary reports visible; 2 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_628 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_628 (as_of 2026-07-01; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']; normalized comparisons[0]: proposed test comparison_id comp_zip_check_order -> null
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_629 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_629 (as_of 2026-04-23; 2 deliveries, 14 outcome and 6 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_631 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_631 (as_of 2026-10-14; 3 deliveries, 6 outcome and 3 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_632 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_632 (as_of 2026-04-25; 3 deliveries, 16 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_634 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_634 (as_of 2026-11-04; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_635 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_635 (as_of 2026-11-11; 2 deliveries, 5 outcome and 2 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_638 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_638 (as_of 2026-05-22; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_639 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_639 (as_of 2026-05-22; 4 deliveries, 8 outcome and 4 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_640 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_640 (as_of 2026-11-20; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_641 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_641 (as_of 2026-11-20; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: no changes needed
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_642 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_642 (as_of 2026-10-24; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok

## case_643 — PASS
plan within budget, eligibility, caps and the secondary limit; evidence retrieved and cited.
- evidence retrieved by code for case_643 (as_of 2026-10-24; 3 deliveries, 18 outcome and 7 secondary reports visible; 0 records after the cutoff withheld)
- 1 model call(s) via agent_alt
- guard: dropped 1 citation(s) to unknown or post-cutoff ids: ['allocation_constraints']
- checks: budget ok, eligibility ok, caps ok, guardrail ok, citations ok
