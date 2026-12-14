# How much does the choice of interpolation matter?

**The original run uses log-linear interpolation, not a cubic spline.** We keep it as the benchmark and compare nine alternatives. This experiment changes only the six-month financing and dividend inputs. It leaves the fitted volatility smile, monitoring rules, strike, Monte Carlo workflow and rehearsal files alone.

## Run locally

Use the [market workflow](project-plan.md) environment. The code-only tests are synthetic. The experiment requires the original workbooks: the replay ZIP contains a single fitted contract, not the term structure.

```sh
python -m unittest discover -s tests -p test_curves.py -v
python -m project4.curves .build/private-data --prices
```

Omit `--prices` to run just the curve comparison. Both commands for the study replace the same local `.build/curve-sensitivity.json`. Keep that file out of Git. Each rate pair is ordered **financing, dividend**. Price matrices have three rows (Cases 1–3) and two columns (constant and local volatility). Prices and changes are in SPX points, not dollars.

## What the data identify

At each usable expiry the existing near-spot regression is C − P = D(F − K). The slope identifies −D, and the intercept identifies DF. For spot proxy S₀, let R = −log D and Q = −log(DF/S₀). With T in ACT/365 years, the continuously compounded zero rates are r = R/T and q = Q/T. We reconstruct D = exp(−R) and F = S₀ exp(R − Q), preserving DF = S₀ exp(−Q).

These are option-implied financing and **effective** dividend yields. Timing, settlement, bid–ask noise and the spot proxy can all affect them. [SOFR](https://www.newyorkfed.org/markets/reference-rates/sofr) is an overnight rate. This study has neither a matched strip of SOFR OIS/futures quotes and conventions for an independent discount bootstrap, nor forecast dividends or dividend instruments for an independent dividend curve. [SSVI](https://arxiv.org/abs/1204.0646) describes implied variance across strikes and maturities; it is not a rate interpolation method.

## Methods

| Method | What is interpolated or fitted |
|---|---|
| `log_linear` | Linear R and Q. This is algebraically equivalent to interpolating log D and log F, as in the original two-expiry calculation. |
| `linear_zero` | Linear r and q. |
| `linear_factor` | Linear D and DF/S₀, then take negative logs. |
| `natural_cubic`, `pchip`, `akima` | Cubic curves in R and Q: natural spline (zero second derivatives at endpoints), shape-preserving Hermite, and local Akima respectively. |
| `natural_cubic_zero`, `pchip_zero`, `akima_zero` | The same three choices applied instead to r and q. Shape preservation in zero rates does not guarantee it in integrated rates. |
| `nelson_siegel` | A **smoother**, not an exact interpolator. For each yield use β₀ + β₁L + β₂(L − exp(−x)), where x = days/τ and L = (1 − exp(−x))/x. Fit separate coefficients by least squares, choosing a shared decay by summed squared residuals over 41 log-spaced values from half the shortest to twice the longest training tenor. Refit the decay for every holdout. |

Integrated and factor methods include the exact origin R(0)=Q(0)=0. Zero-rate methods do not invent a zero-day yield. We reject queries outside the observed positive maturities. The Nelson–Siegel fit is a short-window diagnostic, not a reliable long-run forecast. We omit the extra Svensson hump because the sparse, short-dated panel gives too little evidence to identify another decay reliably.

## How to judge the output

1. Remove each interior expiry entirely, refit and predict its two implied zero yields. The endpoints remain in every fit to avoid extrapolation. Report predicted minus implied in basis points (1 bp = 0.0001), then MAE and RMSE with equal weight per held-out expiry. This tests interpolation across the same snapshot, not out-of-time performance or accuracy against independent market rates.
2. Check exact knot recovery for the nine interpolants. Sample each interval on 32 subintervals to flag integrated values outside observed endpoint ranges and report minimum/maximum segment forward rates. For a smoother, disagreement with the knots can also trigger this flag. These are diagnostics, not proofs of arbitrage or its absence.
3. At 182.5 days, verify that the log-linear rates reproduce `market.py` to 1e−12. For each method hold its six-month r and q constant throughout pricing, exactly as in the original design. This tests **maturity-input sensitivity**, not a time-dependent drift model.
4. With `--prices`, run the [independent finite-difference solver](../scripts/independent_prices.py) at two resolutions for each of six prices per method. Compare fine-grid prices to the same solver's log-linear baseline. This avoids mixing Monte Carlo noise into small changes. Report the maximum change in both levels and sensitivities on grid refinement. Reject level changes above 0.20 points, a diagnostic threshold rather than a rigorous bound.

There is no automatic winner or replacement of the original results. Compare error on both yields, local shape, price sensitivity and discretization error together.

References: [Hagan & West, Interpolation Methods for Curve Construction](https://doi.org/10.1080/13504860500396032), [BIS zero-coupon methods](https://www.bis.org/publ/bppdf/bispap25.htm), [SciPy natural cubic](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.CubicSpline.html), [PCHIP](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.PchipInterpolator.html), [Akima](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.Akima1DInterpolator.html).
