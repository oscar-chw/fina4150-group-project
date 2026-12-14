# What if the SSVI skew parameter moves by one percentage point?

This is a one-input **scenario analysis**. Starting from the fitted SSVI smile, set ρ to its original value, ρ − 0.01 and ρ + 0.01. For example, −0.60 becomes −0.61 or −0.59. Hold σ, φ, spot, strike, expiry, rates and monitoring rules fixed. Do not refit the other parameters. Here ρ controls skew, not the correlation of the three prices, the control variate, or a separate stochastic volatility driver. The constant-volatility benchmark does not use ρ.

## Run privately

From the repository root, after the [market study](project-plan.md):

```sh
python -m unittest discover -s tests -p test_rho_sensitivity.py -v
python -m project4.rho_sensitivity .build/market.json --replicate --refine
```

The full report input lets the script check all three unbumped local control prices and standard errors against the original run. A local `fitted.json` from the replay package also works but lacks those stored values. Results replace only `.build/rho-sensitivity.json` and should remain local. The two flags are optional.

## What each check measures

- **Surface:** require |ρ| < 1, positive σ and nonnegative φ. Apply the conservative SSVI sufficient bound θ(1 + |ρ|) max(φ, φ²) < 4 at six months, the maximum θ = σ²T on this horizon. Reject invalid bumps instead of clipping them. Check finite positive implied volatility at 71 equally spaced K/F ratios between 0.85 and 1.20, and Dupire local volatility at the corresponding S/F ratios at 27 times from zero to expiry. The time-zero value uses the limiting formula. Report unweighted maximum absolute and RMS changes in volatility percentage points. This grid is not a probability distribution or a confidence band. See [Gatheral and Jacquier, sections 4.1–4.2](https://arxiv.org/pdf/1204.0646).
- **Paired Monte Carlo:** use the original 65,536 pricing paths per case. Reuse the same random shocks across scenarios and the baseline control coefficient from a separate 8,192-path pilot. The flat-volatility companion cancels from each difference. For discounted payoffs define dᵢ = Xᵢ(bumped) − Xᵢ(base). The estimated change in SPX points is mean(d); its SE is the sample SD of d divided by √N. Each approximate 95% interval is mean(d) ± 1.96 SE. The six intervals are individual, not simultaneous. Do not combine standalone price SEs as though the estimates were independent.
- **Independent solver:** use the same discrete closes on two finite-difference grids. Compare the fine-grid change to the Monte Carlo change. The numerical flags use four SE plus 0.20 points for levels, or four paired SE plus the observed grid-to-grid movement for changes (and a 1e−10 rounding allowance). These are diagnostics, not rigorous error bounds or 95% coverage tests.
- **Additional draws** (`--replicate`): repeat each paired change on four new batches of 65,536 paths each; report the combined 262,144-path check separately. Do not substitute the more convenient result for the original.
- **Time steps** (`--refine`): split each original increment ΔW into (ΔW + Z)/2 and (ΔW − Z)/2 with independent Z of variance Δt. The halves sum to the original increment. Double daily steps from 2 to 4 and weekly steps from 8 to 16, still checking only the original closes. Verify the coarse replay and report the pathwise change in the shock effect. An interval that includes zero is not proof of zero time-step bias.

## What this does not establish

The pricing SE measures randomness from path sampling conditional on the fitted model. A ±0.01 shock is not a one-standard-error confidence interval for ρ. Assessing **calibration uncertainty** requires an explicit quote-error or resampling model, refitting the smile and examining dispersion of the fitted parameters, volatility grid and prices. That is a different exercise from checking how the price responds to a specified ρ change.
