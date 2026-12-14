# Project 4 verification checklist

The [presentation assignment](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/assessment/_7513252_1/overview?courseId=_267455_1) lists 15 December 2026 at 23:59 UTC+8. One representative submits the PowerPoint, recording and code. Each student handles peer evaluation separately. No presenter assignments have been confirmed.

| Requirement | Evidence or remaining action |
|---|---|
| Six-month SPX call, strike 105%, zero rebate | See the [brief](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/document/_7223237_1?view=content&state=view), grid and payoff functions in pricing.py. A touch at any active close cancels the payoff. |
| Three schedules | Use 126 equally spaced daily dates or 26 weekly dates. Case 1 checks dates 64–126 at 115%. Case 2 switches after day 63 from 115% to 125%. Case 3 checks 115% + 10% × j/26 for weeks 1–26. These dates approximate the trading calendar. |
| Data and model | The market run uses team spreadsheets locally. The archived v1 preview, video and study.json remain illustrative. |
| Six estimator comparisons per case | market.json contains the estimate, standard error and approximate 95% interval for each. Check constant prices by quadrature, local vanilla calls by smile inversion and weekly step error on shared paths. |
| Recording | Suggested split covers contract, market fit, simulation, then results and limitations. Record in your own voices after review. Do not submit the old rehearsal. |
| AI use | OpenAI Codex generated pricing and verification code, analysed the option chains, ran numerical checks and drafted the slides and recording cues. The team should review the work and follow any course disclosure instructions. |

## Market study

Use Python 3.12. Extract the market code archive and run these commands in that folder.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m project4.market fitted.json
python -m project4.market --verify market.json
python scripts/independent_prices.py market.json
```

The private course archive contains fitted parameters and diagnostic summaries. Replaying those parameters reruns the simulations, not the original fit. With access to all 11 original XLSX files, use `python -m project4.market --audit /path/to/chains`, then `python -m project4.market /path/to/chains` to recalibrate. Tiny and sample runs with `--tier tiny` and `--tier sample` print diagnostics without replacing the full output. A full run writes market.json. Keep all workbooks and fitted outputs outside Git.

### From chains to the diffusion

Read expiry and day count from row 3. Take the median of K + C − P for the five same-day strikes closest to parity as a spot proxy. Join positive, uncrossed call and put midpoints by strike. Exclude the chain with no common strikes. Fit C − P = DF × (F − K) by least squares within 10% of spot for each usable term. Interpolate log forward and log discount between 176 and 196 days at 182.5 days. Use constant continuous rates r = −log(DF)/T and q = r − log(F/S)/T. Quotes need not be synchronous. Settlement conventions may differ across expiries.

Invert out-of-the-money midpoints with Black's formula for K/F between 0.85 and 1.20. Fit alternating strikes from the two bracketing terms by unweighted least squares in implied volatility. Reserve the complementary strikes for smile validation only. The parity fit uses both halves. Other expiries check the flat term assumption.

For k = log(K/F), set w = t v(k), with v = σ² [1 + ρφk + √((φk + ρ)² + 1 − ρ²)] / 2. This restricted [SSVI model](https://arxiv.org/abs/1204.0646) holds ATM volatility and smile shape fixed across terms. The Dupire local variance is v / [(1 − kv′/(2v))² − tv′²(1/v + t/4)/4 + tv″/2]. Evaluate k at simulated spot relative to the current forward. The fit extrapolates beyond observed strikes. Short-maturity misfit can affect knockouts.

Compare a constant ATM model with log Euler local volatility. Use two steps per daily interval and eight per week, testing barriers only at observation times. Each method evaluates 65,536 payoffs. Antithetics use 32,768 independent pairs. Controls also use an independent 8,192-path pilot to estimate covariance divided by control variance. The continuously monitored flat-volatility companion has a 115% barrier for Case 1 and 120% for Cases 2 and 3. Bridge survival weights smooth only that companion. Its reflection value supplies the known mean. Compare models with paired control-adjusted differences. Report sampling intervals as mean ± 1.96 standard errors. These omit calibration and time-step uncertainty.

See market.py for the seeds and pricing.py for the reflection formula and 256-node backward quadrature. The verification threshold of four standard errors is a regression diagnostic. The presentation reports observed differences separately.


### Independent price check

Run the last command after the simulation. The finite-difference solver reads fitted parameters and reconstructs all three schedules independently. It works backward on a uniform grid of spot ratios from 0 to 2, uses zero boundary values and discounts once at inception. At each observation it removes the part of each cell above the barrier. Between observations it uses implicit Euler and numerical smile derivatives. It shares the fitted smile assumption with Monte Carlo, so this checks the numerical implementation, not the market assumptions.

The fine grid doubles both space and time resolution. The script flags changes above 0.20 SPX points between grids or against flat-volatility quadrature. For each of the 18 Monte Carlo estimates the tolerance is four sampling standard errors plus 0.20 points for numerical error. These are diagnostic thresholds, not rigorous error bounds.

The four-speaker outline allocates about five minutes. This is a rehearsal target. The brief gives no duration. The team should review the AI-assisted calculations and supply its own recording.
