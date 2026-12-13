# Project 4 independent verification

existing: Official brief and course outline, market-study gates, existing presentation and tests, NumPy and SciPy. No separate rubric duration found. Use the existing private inputs only. Keep generated files local.
- [x] 1. Reject incomplete price reports | ctx: market.py | owner: fina-review | gate: python -m unittest discover -s tests -v && python market.py --verify .build/market.json
      2026-12-13T02:50:55Z exit 0 in 1s [86092132] — Ran 15 tests in 0.282s / OK
- [x] 2. Check independent estimates and student replay | needs: 1 | ctx: docs/project-plan.md | owner: fina-review | gate: python scripts/independent_prices.py .build/market.json && python scripts/verify_market.py && python scripts/check.py project4-package
      2026-12-13T02:51:58Z exit 0 in 8s [d3300044] — Ran 15 tests in 0.269s / OK
