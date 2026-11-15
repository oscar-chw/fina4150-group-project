# Node 2 — Price the three specified schedules under both dynamics

plan: project4
gate: `python3 -m unittest discover -s tests -v && python3 scripts/check.py project4-model`
ctx: pricing.py,docs/research.md,results/study.json

## Attempt 2026-11-15T17:53:15Z — local workstation — 0s — exit 0

```
35 linked concepts; nine scenarios, six base model rows, independent GBM benchmark passes
test_assigned_monitoring_schedules_and_equality (test_pricing.BarrierPricingTests.test_assigned_monitoring_schedules_and_equality) ... ok
test_both_zero_vol_models_reduce_to_direct_cashflow (test_pricing.BarrierPricingTests.test_both_zero_vol_models_reduce_to_direct_cashflow) ... ok
test_constant_local_limit_preserves_paired_paths (test_pricing.BarrierPricingTests.test_constant_local_limit_preserves_paired_paths) ... ok
test_exact_date_constant_prices_agree_with_independent_quadrature (test_pricing.BarrierPricingTests.test_exact_date_constant_prices_agree_with_independent_quadrature) ... ok
test_initial_spot_touch_knocks_out_continuous_control (test_pricing.BarrierPricingTests.test_initial_spot_touch_knocks_out_continuous_control) ... ok
test_reflection_price_against_terminal_bridge_integral (test_pricing.BarrierPricingTests.test_reflection_price_against_terminal_bridge_integral) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.235s

OK
```
