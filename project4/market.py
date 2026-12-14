"""Read local SPX chains and price the six-month Project 4 contracts."""

import argparse
import json
from dataclasses import dataclass, asdict
from math import log, exp, sqrt, isfinite, isclose
from statistics import NormalDist
from scipy.optimize import brentq, least_squares
from project4.pricing import Contract, compare, discrete_reference, local_refinement, stats
import re
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from openpyxl import load_workbook


def pairs(rows):
    calls, puts = {}, {}
    for row in rows:
        for offset, book in ((0, calls), (7, puts)):
            k, _, bid, ask = row[offset : offset + 4]
            if all(isinstance(x, (float, int)) for x in (k, bid, ask)):
                if k > 0 and 0 < bid <= ask:
                    if k in book:
                        raise ValueError(f"Duplicate valid strike {k}")
                    book[k] = (bid + ask) / 2
    return [(k, calls[k], puts[k]) for k in sorted(calls.keys() & puts.keys())]


def dates(label):
    match = re.match(r"(\d+-[A-Za-z]+-\d+) \((\d+)d\)", label)
    if not match:
        raise ValueError(f"Expected expiry and days, got {label!r}")
    days = int(match[2])
    return datetime.strptime(match[1], "%d-%b-%y").date() - timedelta(days), days


def parity(quotes, spot):
    near = [(k, c - p) for k, c, p in quotes if abs(k / spot - 1) <= 0.10]
    if len(near) < 6:
        raise ValueError("Insufficient near-spot call/put pairs")
    slope, intercept = np.polyfit(*zip(*near, strict=True), 1)
    if not 0.8 < -slope < 1.1:
        raise ValueError("Invalid parity discount")
    return float(-intercept / slope), float(-slope)


def read(folder):
    chains = {}
    days_seen = set()
    for path in sorted(folder.glob("*.xlsx")):
        if not re.fullmatch(r"(0DTE|\d+W)\.xlsx", path.name):
            continue
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            rows = book.active.values
            next(rows)
            header = next(rows)
            for offset in (0, 7):
                if header[offset : offset + 4] != ("Strike", "Ticker", "Bid", "Ask"):
                    raise ValueError(f"Unexpected columns in {path.name}")
            day, days = dates(next(rows)[0])
            days_seen.add(day)
            if days in chains:
                raise ValueError("Repeated tenor")
            chains[days] = pairs(rows)
        finally:
            book.close()
    if len(days_seen) != 1 or len(chains) != 11 or 0 not in chains:
        raise ValueError("Need eleven matching snapshots including 0DTE")
    # The five closest-to-parity same-day pairs proxy the cash index.
    near = sorted(chains.pop(0), key=lambda x: abs(x[1] - x[2]))[:5]
    if len(near) < 5:
        raise ValueError("Insufficient same-day pairs")
    spot = float(np.median([k + c - p for k, c, p in near]))
    return days_seen.pop(), spot, sorted(chains.items())


def call(f, k, df, t, vol):
    sd = vol * sqrt(t)
    d = log(f / k) / sd + sd / 2
    n = NormalDist().cdf
    return df * (f * n(d) - k * n(d - sd))


def implied(k, c, p, f, df, t):
    target = c if k >= f else p + df * (f - k)
    return brentq(lambda v: call(f, k, df, t, v) - target, 0.0001, 3.0)


@dataclass(frozen=True)
class Smile(Contract):
    """SSVI with constant phi and flat ATM term structure, w(t,k)=t*v(k)."""

    rho: float = -0.7
    phi: float = 10.0

    def variance(self, k):
        z = self.phi * k
        return (
            0.5
            * self.vol**2
            * (1 + self.rho * z + np.sqrt(1 + 2 * self.rho * z + z * z))
        )

    def sigma(self, t, log_spot):
        # Dupire in log-forward coordinates, cancelling t for the t=0 limit.
        k = log_spot - self.drift * t
        z = self.phi * k
        root = np.sqrt(1 + 2 * self.rho * z + z * z)
        a = 0.5 * self.vol**2
        v = a * (1 + self.rho * z + root)
        dv = a * self.phi * (self.rho + (z + self.rho) / root)
        ddv = a * self.phi**2 * (1 - self.rho**2) / root**3
        g = (
            (1 - k * dv / (2 * v)) ** 2
            - 0.25 * t * dv**2 * (1 / v + t / 4)
            + 0.5 * t * ddv
        )
        if np.any(g <= 0):
            raise ValueError("Nonpositive Dupire denominator")
        return np.sqrt(v / g)


def fit(spot, chains):
    points, factors = {}, {}
    for days, quotes in chains:
        if not quotes:
            continue
        f, df = factors[days] = parity(quotes, spot)
        points[days] = np.array(
            [
                (log(k / f), implied(k, c, p, f, df, days / 365))
                for k, c, p in quotes
                if 0.85 <= k / f <= 1.20
            ]
        )
    if not {176, 196} <= points.keys():
        raise ValueError("Missing bracketing expiries")
    x, y = np.vstack([points[d][1::2] for d in (176, 196)]).T

    def residual(params):
        vol, rho, phi = params
        return np.sqrt(Smile(vol=vol, rho=rho, phi=phi).variance(x)) - y

    result = least_squares(
        residual, [0.16, -0.7, 10], bounds=([0.05, -0.99, 0.01], [0.50, 0.99, 30])
    )
    if not result.success:
        raise ValueError(result.message)
    vol, rho, phi = map(float, result.x)
    # Interpolate log forward and log discount at 182.5 days (T = 0.5).
    f, df = [
        float(np.exp(np.interp(182.5, [176, 196], np.log(v))))
        for v in zip(factors[176], factors[196], strict=True)
    ]
    rate = -2 * log(df)
    c = Smile(
        spot=spot,
        strike=1.05 * spot,
        rate=rate,
        dividend=rate - 2 * log(f / spot),
        vol=vol,
        rho=rho,
        phi=phi,
        skew=0.0,
    )
    errors = {}
    for days, data in points.items():
        k, iv = (data[::2] if days in (176, 196) else data).T
        errors[str(days)] = dict(
            n=len(k),
            rmse_pp=float(100 * np.sqrt(np.mean((np.sqrt(c.variance(k)) - iv) ** 2))),
        )
    return c, dict(forward=f, discount=df, training=len(y), errors=errors)


def vanilla(c, n):
    rng = np.random.default_rng(971)
    x = np.zeros(n)
    dt = c.maturity / 252
    for j in range(252):
        s = c.sigma(j * dt, x)
        x += (c.drift - 0.5 * s * s) * dt + s * sqrt(dt) * rng.standard_normal(n)
    terminal = c.spot * np.exp(x)
    f = c.spot * exp(c.drift * c.maturity)
    return [
        dict(
            strike=k,
            model=call(f, k, c.df, c.maturity, sqrt(c.variance(log(k / f)))),
            **stats(c.df * np.maximum(terminal - k, 0.0)),
        )
        for k in (c.spot * 0.95, c.strike, c.spot * 1.15)
    ]


def study(folder, tier):
    if folder.is_file():
        frozen = json.loads(folder.read_text())
        day = frozen["date"]
        c = Smile(**frozen["contract"])
        diagnostics = frozen["diagnostics"]
    else:
        day, spot, chains = read(folder)
        c, diagnostics = fit(spot, chains)
    n = {"tiny": 128, "sample": 4096, "full": 65536}[tier]
    rows = []
    for i in (1, 2, 3):
        row = compare(c, i, n, n // 8, 4150 + 10 * i, 8 if i == 3 else 2)
        row["reference"] = discrete_reference(c, i, 256)
        rows.append(row)
        print(i, row["reference"], row["models"]["local"]["control"], flush=True)
    return dict(
        date=str(day),
        contract=asdict(c),
        diagnostics=diagnostics,
        rows=rows,
        vanilla=vanilla(c, n),
        weekly=local_refinement(c, 3, n // 2, 5353, steps=(4, 8, 16)),
    )


def verify(r):
    if [v["case"] for v in r["rows"]] != [1, 2, 3]:
        raise ValueError("Expected three cases")
    c = Smile(**r["contract"])
    if c.maturity * c.vol**2 * (1 + abs(c.rho)) * max(c.phi, c.phi**2) >= 4:
        raise ValueError("SSVI sufficient bound exceeded")
    for row in r["rows"]:
        if row["count"] != 65536 or row["pilot"] != 8192:
            raise ValueError("Expected full sample")
        if set(row["models"]) != {"constant", "local"}:
            raise ValueError("Both volatility models are required")
        for model in row["models"].values():
            for name in ("plain", "antithetic", "control"):
                if name not in model:
                    raise ValueError(f"Missing estimator {name}")
                item = model[name]
                if not (0 < item["price"] < c.spot and 0 < item["se"] < float("inf")):
                    raise ValueError("Invalid estimate")
        est = row["models"]["constant"]["control"]
        gap = row["paired_model_gap"]
        expected = row["models"]["local"]["control"]["price"] - est["price"]
        if not isclose(gap["price"], expected, abs_tol=1e-9) or not (
            isfinite(gap["se"]) and gap["se"] >= 0
        ):
            raise ValueError("Inconsistent paired model difference")
        if (
            not isfinite(row["reference"])
            or abs(est["price"] - row["reference"]) > 4 * est["se"]
        ):
            raise ValueError("Quadrature mismatch")
    if len(r["vanilla"]) != 3 or r["weekly"]["steps"] != [4, 8, 16]:
        raise ValueError("Incomplete convergence checks")
    for v in r["vanilla"]:
        if (
            not all(isfinite(v[key]) for key in ("price", "model", "se"))
            or v["se"] <= 0
        ):
            raise ValueError("Invalid vanilla diagnostic")
        if abs(v["price"] - v["model"]) > 4 * v["se"]:
            raise ValueError("Vanilla repricing mismatch")
    print("Three GBM benchmarks and three local vanilla checks within 4 SE")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--tier", choices=("tiny", "sample", "full"), default="full")
    parser.add_argument("--out", type=Path, default=Path("market.json"))
    parser.add_argument("folder", type=Path, help="Chain folder or fitted JSON")
    args = parser.parse_args()
    if args.verify:
        verify(json.loads(args.folder.read_text()))
    elif args.audit:
        day, spot, chains = read(args.folder)
        print(day, spot)
        for days, quotes in chains:
            print(days, len(quotes), parity(quotes, spot) if quotes else "excluded")
    else:
        result = study(args.folder, args.tier)
        if args.tier == "full":
            verify(result)
            args.out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
