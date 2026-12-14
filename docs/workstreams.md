# Project 4 code and workstreams

Three separate implementations contributed to the group review. The public
repository contains the baseline and public review code, with synthetic inputs.
The course workspace holds the integrated market study and the separately
developed verification bundle.

| Workstream | What it covers | Where to start |
|---|---|---|
| Baseline pricing and public research | Contract and monitoring schedules, constant- and local-volatility Monte Carlo, variance reduction, numerical checks and the reproducible example. | [Pricing](../project4/pricing.py), [study runner](../scripts/study.py), [research](research.md), [price tests](../tests/test_pricing.py), [public history](https://github.com/oscar-chw/fina4150-group-project/commits/main/) |
| Public model and numerical checks | Additional market-run code, an independent finite-difference check for the baseline, curve-construction sensitivity, and SSVI skew/mesh/seed checks. | [Market runner](../project4/market.py), [independent benchmark](../scripts/independent_prices.py), [curve sensitivity](curve-sensitivity.md), [SSVI sensitivity](rho-sensitivity.md) |
| Integrated market study | Parity forwards and dividend curve, joint raw-SVI fit, local-volatility simulation and variance reduction, grid verification, comparison figures and the team notebook. | In the private course code bundle: `README.md`, then `run.py` or `SPX_Final.ipynb`; follow `model.py`, `pricing.py` and `verify.py`. |
| Separate verification | Independent market-data processing, curves, smile and local-volatility fit, Monte Carlo and finite-difference comparisons, convergence checks, and slide-figure recalculation. | In the private verification bundle: `code/run_all.py` and `validation_code/README.md`. This is a separate implementation from the public finite-difference check. |

Use the private course workspace for the team’s final numbers and presentation.
The public sample and archived recording illustrate the workflow using synthetic
inputs. Market workbooks, vendor screenshots, market-derived bundles and
individual attribution records belong in the private course workspace.
