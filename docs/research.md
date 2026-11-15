# Pricing an arithmetic Asian call

**Research question.** Can we tighten a Monte Carlo price for a path-dependent call by using an analytically priced cousin? How close is a fast moment approximation to the simulation benchmark?

**Contract.** We use a synthetic one-year equity-style spot contract: S₀=100, K=100, r=4%, q=1%, volatility σ=25% annualized, 12 equal monthly fixings tᵢ=iT/n, i=1,…,n. No t=0 observation, prior fixings, early exercise or fee. The buyer receives max(A−K,0) at T, where A is the arithmetic average. For example, paths with fixings (80,120) and (110,120) both finish at 120 but pay 0 and 15. An average-price hedge can match an average-priced input exposure. [NYMEX's WTI average-price option](https://www.cmegroup.com/content/dam/cmegroup/rulebook/NYMEX/3/341.pdf) is a real futures-based analogy, not the instrument modeled.

## From no-arbitrage to a stochastic model

Under the risk-neutral measure Q and constant rates, the ex-dividend spot follows dS/S = (r−q)dt + σdW. Discounting uses e^(−rT), since settlement takes place at T. The drift is a pricing assumption from the risk-neutral measure, not a forecast. Itô applied to log S has first derivative 1/S and second derivative −1/S², giving:

1. d log S = (1/S)dS − (1/2S²) d[S].
2. d[S] = σ²S²dt.
3. d log S = (r−q−σ²/2)dt + σdW.
4. On an interval Δ, add (r−q−σ²/2)Δ + σ√Δ Z to log spot, with independent standard normal Z per interval.

These transitions are exact at the fixing times under GBM; there is no Euler step-size approximation. The fixings themselves are contractual. Simulating each fixing independently would incorrectly ignore Cov(Wₜ,Wᵤ)=min(t,u).

## Geometric control variate

Let Y=e^(−rT)(G−K)⁺, where G=exp[(1/n)∑log Sᵢ]. Let X=e^(−rT)(A−K)⁺. On a single shared path the two tend to move together. Since log G is Gaussian, we know E[Y] analytically. For equally spaced fixings:

- μG = log S₀ + (r−q−σ²/2) T(n+1)/(2n).
- vG = (σ²/n²)∑ᵢ∑ⱼ min(tᵢ,tⱼ) = σ²T(n+1)(2n+1)/(6n²).
- d₂ = (μG−log K)/√vG; d₁=d₂+√vG.
- E[Y] = e^(−rT)[e^(μG+vG/2)Φ(d₁)−KΦ(d₂)], by completing the square in the Gaussian density for the truncated first moment.

The adjusted sample is X+β(E[Y]−Y). Conditional on a separately fitted β, its expectation is E[X]. Expand the variance as Var(X)−2βCov(X,Y)+β²Var(Y); differentiate to get β*=Cov(X,Y)/Var(Y). If the pilot has zero variance in Y, use β=0. Report sample SE=s/√N and approximate normal 95% intervals on the evaluation paths only. The plain evaluation and adjusted evaluation reuse the same N paths. The adjusted method also pays for a pilot and control payoff, so a variance ratio is neither timing nor an exact efficiency ratio at equal compute. See [Kemna & Vorst](https://www.sciencedirect.com/science/article/pii/0378426690900395) and [Boyle, Broadie & Glasserman §2.3](https://business.columbia.edu/sites/default/files-efs/pubfiles/4336/monte_carlo_methods_security_pricing.pdf).

## A fast approximation and independent checks

Model A with a lognormal surrogate. If Mᵢ=S₀e^((r−q)tᵢ), then m₁=∑Mᵢ/n and m₂=∑MᵢMⱼe^(σ²min(tᵢ,tⱼ))/n². Set v=log(m₂/m₁²), μ=log(m₁)−v/2. Reuse the truncated-normal call expression. This matches two exact moments, following the [moment approximation family](https://doi.org/10.2307/2331213); it neither matches the full distribution nor measures its own error.

- **1 fixing:** A=G=S_T, so the analytic expressions and control variate reduce to vanilla Black–Scholes.
- **Zero volatility:** deterministic growth at r−q gives a direct discounted payoff.
- **Two fixings:** conditional on S₁, payoff = (S₂−(2K−S₁))⁺/2. Integrate the conditional lognormal call over Z₁ by midpoint quadrature; include the nonpositive transformed strike branch. Check 4,000 versus 8,000 panels. This is independent of the simulation paths, though it shares the normal-call evaluator.
- **Any n:** AM–GM gives V_A≥V_G. Jensen supplies e^(−rT)(E[A]−K)⁺≤V_A and V_A≤e^(−rT)∑ E[(Sᵢ−K)⁺]/n. Pay all strip terms at T for consistency. A terminal vanilla call is a comparison, not a general bound.
- **Next independent multi-fixing check:** implement the discrete observation form of [Večeř's PDE](https://www.risk.net/journal-of-computational-finance/2160453/a-new-pde-approach-for-pricing-arithmetic-average-asian-options), or cross-check against an established implementation with the same dates and payoff. Not run in v1.

## Reading the experiments

The base case compares N=65,536 evaluation paths, with a separate 8,192-path pilot for β. Nested size experiments keep the pilot and seed fixed. The grid uses 8,192 evaluation paths and 2,048 pilot paths per cell across strike 85/100/115, volatility 10/20/25/40/60%, and 1/4/12/52 fixings. These are scenario results under a named model; no market prices, calibration, hedge P&L or significance claims across the 60 cells. The grid shares random seeds, and the convergence points are nested. A narrow interval does not cover model misspecification. Deep OTM simulation can observe too few nonzero controls/payoffs for a meaningful interval.

Results and caveats are rendered in [the standalone preview](../preview.html). See [source notes](evidence.md) and [the group plan](project-plan.md).
