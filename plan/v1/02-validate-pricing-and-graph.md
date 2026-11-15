# Node 2 — Validate pricing and graph

plan: v1
gate: `python3 -m unittest discover -s tests -v && python3 scripts/check.py content`
ctx: docs/research.md,pricing.py,graph.json

## Attempt 2026-11-15T17:23:23Z — local workstation — 0s — exit 0

```
Connected knowledge graph: 41 nodes / 61 relationships; 60 scenarios
test_model_bounds (test_pricing.PricingChecks) ... ok
test_one_fixing_becomes_published_vanilla_fixture (test_pricing.PricingChecks) ... ok
test_rejects_invalid_contract (test_pricing.PricingChecks) ... ok
test_two_fixings_against_conditional_quadrature (test_pricing.PricingChecks) ... ok
test_zero_volatility_cashflow (test_pricing.PricingChecks) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.500s

OK
```
