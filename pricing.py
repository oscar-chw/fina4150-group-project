"""Discrete Project 4 knock-outs and a continuous GBM companion control."""

from dataclasses import dataclass
from math import exp, isfinite, log, pi, sqrt
from statistics import NormalDist

import numpy as np


@dataclass(frozen=True)
class Contract:
    spot: float = 100.
    strike: float = 105.
    maturity: float = .5
    rate: float = .04
    dividend: float = .01
    vol: float = .20
    skew: float = .35
    time_slope: float = .0

    def __post_init__(self):
        values = (self.spot, self.strike, self.maturity, self.rate,
                  self.dividend, self.vol, self.skew, self.time_slope)
        if not all(isfinite(value) for value in values):
            raise ValueError("contract parameters must be finite")
        if min(self.spot, self.strike, self.maturity) <= 0 or self.vol < 0:
            raise ValueError("spot, strike and maturity must be positive; vol >= 0")

    @property
    def drift(self):
        return self.rate - self.dividend

    @property
    def df(self):
        return exp(-self.rate * self.maturity)


def grid(case, c=Contract()):
    """Return the base simulation grid and barrier by observation date."""
    if case not in (1, 2, 3):
        raise ValueError("case must be 1, 2 or 3")
    count = 26 if case == 3 else 126
    fraction = np.arange(1, count + 1) / count
    if case == 1:
        ratio = np.where(fraction <= .5, np.inf, 1.15)
    elif case == 2:
        ratio = np.where(fraction <= .5, 1.15, 1.25)
    else:
        ratio = 1.15 + .10 * fraction
    # Round barrier levels to make equality consistent in spot units.
    return c.maturity * fraction, np.round(c.spot * ratio, 12)


def survival(start, end, log_barrier, variance):
    """Bridge survival for a constant upper barrier on a positive-length GBM step."""
    left = np.maximum(log_barrier - start, 0.)
    right = np.maximum(log_barrier - end, 0.)
    return -np.expm1(-2 * left * right / variance)


def continuous_call(c, barrier):
    """Reflection formula for an all-life, zero-rebate up-and-out GBM call."""
    if barrier <= max(c.spot, c.strike):
        return 0.
    if c.vol == 0:
        terminal = c.spot * exp(c.drift * c.maturity)
        return c.df * max(terminal - c.strike, 0.) if terminal < barrier else 0.
    upper, lower = log(barrier / c.spot), log(c.strike / c.spot)
    variance = c.vol ** 2 * c.maturity
    sd = sqrt(variance)
    mu = c.drift - c.vol ** 2 / 2
    normal = NormalDist()

    def truncated_call(mean):
        prob = normal.cdf((upper - mean) / sd) - normal.cdf((lower - mean) / sd)
        tilted = (normal.cdf((upper - mean - variance) / sd) -
                  normal.cdf((lower - mean - variance) / sd))
        return c.spot * exp(mean + variance / 2) * tilted - c.strike * prob

    mean = mu * c.maturity
    reflected = exp(2 * mu * upper / c.vol ** 2) * truncated_call(mean + 2 * upper)
    return c.df * max(truncated_call(mean) - reflected, 0.)


def local_vol(c, t, log_spot):
    """Use the fitted diffusion when provided, else the illustrative skew."""
    if hasattr(c, "sigma"):
        return c.sigma(t, log_spot)
    shape = 1. - c.skew * np.tanh(log_spot / .20) + c.time_slope * t / c.maturity
    return c.vol * np.clip(shape, .40, 1.80)


def payoffs(c, case, subdivisions, count, rng):
    """Matched constant and local targets and companion values, by shock sign."""
    times, barriers = grid(case, c)
    log_barriers = np.log(barriers / c.spot)
    log_h = log((1.15 if case == 1 else 1.20))
    dt = c.maturity / len(times)
    fine_dt = dt / subdivisions
    sqrt_fine = sqrt(fine_dt)
    constant = np.zeros((2, count))
    local = np.zeros_like(constant)
    probability = np.ones_like(constant)
    alive_c = np.ones_like(constant, dtype=bool)
    alive_l = np.ones_like(alive_c)
    for index, h in enumerate(log_barriers):
        old = constant.copy()
        coarse_shock = np.zeros_like(constant)
        for substep in range(subdivisions):
            shock = rng.standard_normal(count)
            signed = np.stack((shock, -shock)) * sqrt_fine
            coarse_shock += signed
            t = (index * subdivisions + substep) * fine_dt
            lv = local_vol(c, t, local)
            local += (c.drift - .5 * lv ** 2) * fine_dt + lv * signed
        constant += (c.drift - .5 * c.vol ** 2) * dt + c.vol * coarse_shock
        alive_c &= constant < h
        alive_l &= local < h
        if c.vol:
            probability *= survival(old, constant, log_h, c.vol ** 2 * dt)
        else:
            probability *= constant < log_h
    payoff_c = c.df * np.maximum(c.spot * np.exp(constant) - c.strike, 0.)
    payoff_l = c.df * np.maximum(c.spot * np.exp(local) - c.strike, 0.)
    return payoff_c * alive_c, payoff_l * alive_l, payoff_c * probability


def stats(values):
    estimate = float(np.mean(values))
    se = float(np.std(values, ddof=1) / sqrt(values.size))
    return dict(price=estimate, se=se,
                ci95=[estimate - 1.96 * se, estimate + 1.96 * se])


def fit_beta(values, control):
    centered = control - control.mean()
    denom = np.dot(centered, centered)
    return float(np.dot(values - values.mean(), centered) / denom) if denom else 0.


def compare(c, case, count, pilot, seed, subdivisions=2):
    if count < 4 or count % 2 or pilot < 2 or subdivisions < 1:
        raise ValueError("need even count >= 4, pilot >= 2, subdivisions >= 1")
    a, b, control = payoffs(c, case, subdivisions, pilot, np.random.default_rng(seed))
    y_pilot = control[0]
    betas = [fit_beta(values[0], y_pilot) for values in (a, b)]
    rng = np.random.default_rng(seed + 1)
    a, b, control = payoffs(c, case, subdivisions, count, rng)
    barrier = c.spot * (1.15 if case == 1 else 1.20)
    mean = continuous_call(c, barrier)
    y = control[0]
    model_results = {}
    for label, values, beta in zip(("constant", "local"), (a, b), betas, strict=True):
        pair_avg = (values[0, :count//2] + values[1, :count//2]) / 2
        model_results[label] = dict(plain=stats(values[0]), antithetic=stats(pair_avg),
                                    control=stats(values[0] + beta * (mean - y)),
                                    beta=beta)
    gap_beta = betas[1] - betas[0]
    return dict(models=model_results, count=count, pilot=pilot, seed=seed,
                subdivisions=subdivisions, case=case, companion_mean=mean,
                companion_barrier=barrier, companion_mc=stats(y),
                paired_model_gap=stats(b[0] - a[0] + gap_beta * (mean - y)))


def simulate(c, case, model, count, pilot, seed, subdivisions=2):
    return compare(c, case, count, pilot, seed, subdivisions)["models"][model]


def discrete_reference(c, case, order=224):
    """Gaussian backward quadrature for the assigned discrete payoff in GBM."""
    times, barriers = grid(case, c)
    monitored = np.isfinite(barriers)
    times, barriers = times[monitored], barriers[monitored]
    if c.vol == 0:
        spots = c.spot * np.exp(c.drift * times)
        if (spots >= barriers).any():
            return 0.
        return c.df * max(float(spots[-1]) - c.strike, 0.)
    if c.strike >= barriers[-1]:
        return 0.
    nodes, weights = np.polynomial.legendre.leggauss(order)
    mu = c.drift - c.vol ** 2 / 2
    tail = min(mu * c.maturity, 0.) - 10 * c.vol * sqrt(c.maturity)
    strike = log(c.strike / c.spot)
    next_x = next_v = None
    for index in range(len(times) - 1, -1, -1):
        right = log(barriers[index] / c.spot)
        left = max(strike, tail) if next_x is None else tail
        half = (right - left) / 2
        x = (left + right) / 2 + half * nodes
        if next_x is None:
            value = c.spot * np.exp(x) - c.strike
        else:
            step = times[index + 1] - times[index]
            sd = c.vol * sqrt(step)
            z = (next_x[None, :] - x[:, None] - mu * step) / sd
            density = np.exp(-z ** 2 / 2) / (sqrt(2 * pi) * sd)
            value = density @ next_v
        next_x, next_v = x, half * weights * value
    sd = c.vol * sqrt(times[0])
    z = (next_x - mu * times[0]) / sd
    return c.df * float((np.exp(-z ** 2 / 2) / (sqrt(2 * pi) * sd)) @ next_v)


def local_refinement(c, case, count, seed, steps=(1, 2, 4)):
    """Same Brownian paths for three nested local-volatility Euler steps per date."""
    rng = np.random.default_rng(seed)
    times, barriers = grid(case, c)
    dt = c.maturity / len(times)
    levels = steps
    finest = max(levels)
    if len(levels) != 3 or any(v <= 0 or finest % v for v in levels):
        raise ValueError("Need three nested positive grids")
    fine = dt / finest
    states = np.zeros((3, count))
    alive = np.ones((3, count), dtype=bool)
    for index, barrier in enumerate(np.log(barriers / c.spot)):
        shock = sqrt(fine) * rng.standard_normal((finest, count))
        for row, steps in enumerate(levels):
            step = dt / steps
            stride = finest // steps
            for sub in range(steps):
                lv = local_vol(c, index * dt + sub * step, states[row])
                increment = shock[sub * stride:(sub + 1) * stride].sum(axis=0)
                states[row] += (c.drift - lv ** 2 / 2) * step + lv * increment
        alive &= states < barrier
    values = c.df * np.maximum(c.spot * np.exp(states) - c.strike, 0.) * alive
    return {"count": count, "seed": seed, "steps": list(levels),
            "values": [stats(value) for value in values],
            f"gap_{levels[1]}_minus_{levels[0]}": stats(values[1] - values[0]),
            f"gap_{levels[2]}_minus_{levels[1]}": stats(values[2] - values[1])}
