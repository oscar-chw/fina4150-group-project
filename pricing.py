"""Exact-fixing GBM pricing for a European arithmetic average-price call."""
from dataclasses import dataclass
from math import erfc, exp, fsum, isfinite, log, pi, sqrt
from random import Random
from statistics import fmean, stdev


@dataclass(frozen=True)
class Contract:
    s: float = 100
    k: float = 100
    r: float = .04
    q: float = .01
    sigma: float = .25
    t: float = 1
    n: int = 12

    def __post_init__(self):
        values = self.s, self.k, self.r, self.q, self.sigma, self.t
        if not all(isfinite(x) for x in values):
            raise ValueError("contract parameters must be finite")
        if min(self.s, self.k, self.t) <= 0 or self.sigma < 0:
            raise ValueError("spot, strike and maturity must be positive; sigma >= 0")
        if type(self.n) is not int or self.n < 1:
            raise ValueError("fixings must be a positive integer")

    @property
    def times(self):
        return [self.t * i / self.n for i in range(1, self.n + 1)]

    @property
    def discount(self):
        return exp(-self.r * self.t)

    @property
    def log_drift(self):
        return self.r - self.q - self.sigma ** 2 / 2


def norm(z):
    return erfc(-z / sqrt(2)) / 2


def lognormal_call(mu, var, strike):
    """Undiscounted call on X with log(X) ~ Normal(mu, var)."""
    mean = exp(mu + var / 2)
    if strike <= 0 or var <= 0:
        return max(mean - strike, 0)
    sd = sqrt(var)
    d2 = (mu - log(strike)) / sd
    return max(mean * norm(d2 + sd) - strike * norm(d2), 0)


def geometric(c):
    mu = log(c.s) + c.log_drift * c.t * (c.n + 1) / (2 * c.n)
    var = c.sigma ** 2 * c.t * (c.n + 1) * (2 * c.n + 1) / (6 * c.n ** 2)
    return c.discount * lognormal_call(mu, var, c.k)


def mean_second(c):
    times = c.times
    means = [c.s * exp((c.r - c.q) * t) for t in times]
    m2 = fsum(x * y * exp(c.sigma ** 2 * min(t, u))
              for t, x in zip(times, means) for u, y in zip(times, means))
    return fmean(means), m2 / c.n ** 2


def moment_match(c):
    mean, second = mean_second(c)
    var = max(log(second / mean ** 2), 0)
    return c.discount * lognormal_call(log(mean) - var / 2, var, c.k)


def vanilla(c):
    mu = log(c.s) + c.log_drift * c.t
    return c.discount * lognormal_call(mu, c.sigma ** 2 * c.t, c.k)


def bounds(c):
    means = [c.s * exp((c.r - c.q) * t) for t in c.times]
    lower = max(c.discount * max(fmean(means) - c.k, 0), geometric(c))
    # Each observation-date call contribution is paid at the contract's maturity.
    upper = c.discount * fmean(lognormal_call(log(c.s) + c.log_drift * t,
                                             c.sigma ** 2 * t, c.k) for t in c.times)
    return lower, upper


def samples(c, count, rng):
    dt = c.t / c.n
    mu, sd = c.log_drift * dt, c.sigma * sqrt(dt)
    for _ in range(count):
        value = log(c.s)
        a, g = 0., 0.
        for _ in range(c.n):
            value += mu + sd * rng.gauss(0, 1)
            a += exp(value)
            g += value
        yield (c.discount * max(a / c.n - c.k, 0),
               c.discount * max(exp(g / c.n) - c.k, 0))


def stats(values):
    price = fmean(values)
    se = stdev(values) / sqrt(len(values))
    return {"price": price, "se": se, "ci95": [price - 1.96 * se, price + 1.96 * se]}


def simulate(c, count, pilot, seed):
    if min(count, pilot) < 2:
        raise ValueError("use at least two pilot and two evaluation paths")
    rng = Random(seed)
    training = list(samples(c, pilot, rng))
    ex, ey = map(fmean, zip(*training))
    num = fsum((x - ex) * (y - ey) for x, y in training)
    den = fsum((y - ey) ** 2 for _, y in training)
    beta = num / den if den else 0.
    geo = geometric(c)
    x, y = map(list, zip(*samples(c, count, rng)))
    return {"plain": stats(x), "cv": stats([a + beta * (geo - b) for a, b in zip(x, y)]),
            "geo_mc": stats(y), "beta": beta, "count": count, "pilot": pilot, "seed": seed}


def quad_two(c, cells=8000):
    """Condition on first fixing; integrate second-fixing call over Z in [-10,10]."""
    if c.n != 2:
        raise ValueError("quadrature benchmark requires two fixings")
    dt = c.t / 2
    sd = c.sigma * sqrt(dt)
    mu = log(c.s) + c.log_drift * dt
    if sd == 0:
        return c.discount * max((exp(mu) + exp(mu + c.log_drift * dt)) / 2 - c.k, 0)
    width = 20 / cells
    terms = []
    for i in range(cells):
        z = -10 + (i + .5) * width
        ls1 = mu + sd * z
        h = 2 * c.k - exp(ls1)
        value = lognormal_call(ls1 + c.log_drift * dt, sd ** 2, h)
        terms.append(value * exp(-z * z / 2))
    return c.discount * width * fsum(terms) / (2 * sqrt(2 * pi))
