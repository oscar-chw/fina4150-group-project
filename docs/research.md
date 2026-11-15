# Pricing the three Project 4 SPX barriers

For each case, the buyer receives max(S(T) − K, 0) if every active observation is below its barrier. If any active close reaches or exceeds the barrier, the trade pays zero. The observation schedule is part of the contract.

| Case | Monitoring | Normalized barrier |
|---|---|---|
| 1 | Last 63 daily closes of a 126-day model grid | 115 |
| 2 | All 126 daily closes | 115 on closes 1–63; 125 on closes 64–126 |
| 3 | 26 weekly closes | 115 + 10t/T at each weekly close |

The [Project 4 PDF](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/document/_7223237_1?view=content&state=view) specifies SPX, six months, strike 105% of spot and zero rebate. Our time grid assumes 252 trading days or 52 weeks per model year and includes expiry. We assign the exact midpoint to the first half and put the change immediately after it. The level at time zero is 115 for the linear schedule, whose first weekly observation is slightly higher. Replace the normalized grid with actual closing dates once the blank trade date and observation source are confirmed. Cases 2 and 3 differ in frequency and barrier path, so their price gap cannot isolate either effect.

## Pricing dynamics

Under Q and flat continuous r and q, dS/S = (r−q)dt + σ(t,S)dW. With x = log(S/S₀), Itô gives dx = (r−q−σ²/2)dt + σdW. Under constant σ this integrates exactly over a time step with a standard-normal shock. S(t) is recovered as S₀ exp(x). Discount every payoff by exp(−rT). Drift under Q is a no-arbitrage input and the payoff models do not predict actual SPX returns.

V1 takes S₀=100, K=105, T=0.5, r=4%, q=1%, and σ₀=20% annualized. Its local volatility uses σ(t,S)=σ₀ clip(1−0.35 tanh(x/0.20), 0.4, 1.8). Volatility is higher below initial spot and lower above it. The same reference volatility applies at initial spot in both models. A time slope is available in code and set to zero in v1. This is an illustrative surface; a smile calibration would require an arbitrage-checked SPX call surface as a function of strike and maturity, the matching forward and discount curves, and an explicit data timestamp. [Derman's local-volatility lecture](https://emanuelderman.com/wp-content/uploads/2013/09/smile-lecture7.pdf) derives the connection to forward call prices.

For local volatility the simulation freezes σ at each substep's start and uses log Euler. Two substeps per base grid interval preserve positivity; only contractual observations can knock out the payoff. A coupled study uses 1, 2 and 4 substeps on the same Brownian paths. The paired differences help separate time-stepping sensitivity from noise. A small measured difference does not establish exact continuous-time local-volatility accuracy.

## Estimators and control

1. **Plain MC.** On N independent paths evaluate the discounted payoff X and average. The estimated SE is sample SD / √N.
2. **Antithetics.** Use each normal path Z with its reflection −Z. With N total payoff evaluations, estimate with N/2 independent pair averages and compute the SE from those averages. A barrier payoff can be zero at both very low and very high paths, so the usual monotone-payoff argument for variance reduction may fail.
3. **Control variate.** Use a zero-rebate, continuously monitored constant-volatility companion with a fixed all-life barrier of 115 for case 1 and 120 for cases 2–3. Simulate its GBM endpoints using the same shocks as the target. For endpoint log-spots x and y below h=log(H/S₀), Brownian-bridge survival over Δ is 1−exp[−2(h−x)(h−y)/(σ²Δ)]. If either endpoint touches or exceeds h, survival is zero. Multiply these probabilities across intervals, then multiply by the discounted companion terminal call payoff. This conditional expectation is Y.

Fit β=Cov(X,Y)/Var(Y) on a separate pilot and freeze it. On evaluation paths average X+β(E[Y]−Y). Given the independent pilot β, E[E[Y]−Y]=0. If Var(Y)=0 in the pilot, β=0. The same known companion mean applies to both target models because the companion always follows the constant-volatility GBM. The control adds work and a pilot; error ratios in this study compare equal target evaluation counts and do not measure speed.

To get E[Y] independently of the simulation grid, let μ=r−q−σ²/2, h=log(H/S₀), and p_m denote the normal density with mean m and variance σ²T. For x<h, the transition density of the terminal log price conditional on no previous crossing, multiplied by survival probability, is p_(μT)(x)−exp(2μh/σ²)p_(μT+2h)(x). Integrate (S₀eˣ−K) against this density from log(K/S₀) to h and discount. The truncated eˣ moment follows by completing the square. Reflection and Brownian-bridge arguments price the **companion** on its own monitoring convention. [BGK](https://www.columbia.edu/~mnb2/broadie/Assets/bgk_mf.pdf) describe the discrete versus continuous distinction and the asymptotic shift. [Glasserman and Staum](https://pubsonline.informs.org/doi/10.1287/opre.49.6.923.10018) develop conditional Monte Carlo for barriers.

## Independent checks and results

For GBM targets, backward Gauss–Legendre quadrature starts at maturity with the positive call payoff up to the final barrier. Between observation dates it integrates against the normal log-return transition density and truncates at each next active barrier. For case 1 the first transition spans the entire inactive period. The calculation excludes a lower tail beyond roughly 10 terminal standard deviations and compares quadrature orders. No simulated path, estimated coefficient or continuous barrier is used. Tests also cover the exact-midpoint convention, deterministic zero volatility, the constant/local coincidence when the local skew is zero, and the reflected control against an independent terminal bridge integral.

The [preview](../preview.html) and [results JSON](../results/study.json) give all estimates, uncertainty, paired dynamics gaps, and the refinement study. Base simulations use 65,536 evaluation paths per estimator and 8,192 independent pilot paths for the control. Antithetics use 32,768 pairs. Stress cases change σ₀ to 16% and 24%, keeping model assumptions fixed. A model gap measures these two specified dynamics. Changing the SPX inputs or observation conventions can change results, and statistical intervals cover sampling error only.
