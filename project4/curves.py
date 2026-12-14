"""Optional, local comparison of parity-implied financing and dividend curves."""

import argparse
import json
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
from scipy.interpolate import Akima1DInterpolator, CubicSpline, PchipInterpolator

from project4.market import fit, parity, read
from scripts.independent_prices import solve

TARGET = 182.5  # ACT/365; half a year
METHODS = (
    "log_linear",
    "linear_zero",
    "linear_factor",
    "natural_cubic",
    "pchip",
    "akima",
    "natural_cubic_zero",
    "pchip_zero",
    "akima_zero",
    "nelson_siegel",
)


def nodes(spot, chains):
    """Return days and integrated continuously compounded [financing, dividend]."""
    usable = [(d, *parity(quotes, spot)) for d, quotes in chains if quotes]
    if not usable or not np.isfinite(spot) or spot <= 0:
        raise ValueError("Need a positive spot and paired quotes")
    days, forwards, discounts = np.asarray(usable, dtype=float).T
    if not np.isfinite(usable).all() or np.min([forwards, discounts]) <= 0:
        raise ValueError("Invalid put-call parity fit")
    return days, -np.log(np.column_stack((discounts, discounts * forwards / spot)))


def _ns(days, zeros):
    """Profile a shared decay over a fixed grid; a smoother, not a bootstrap."""

    def basis(t, decay):
        x = t / decay
        level = -np.expm1(-x) / x
        return np.column_stack((np.ones_like(x), level, level - np.exp(-x)))

    best = np.inf
    for decay in np.geomspace(days[0] / 2, days[-1] * 2, 41):
        x = basis(days, decay)
        beta, _, rank, _ = np.linalg.lstsq(x, zeros, rcond=None)
        err = np.sum((x @ beta - zeros) ** 2)
        if rank == 3 and err < best:
            best, tau, coeff = err, decay, beta
    if not np.isfinite(best):
        raise ValueError("No full-rank Nelson-Siegel fit")
    return lambda t: basis(t, tau) @ coeff


def curve(days, totals, method):
    """Fit once and return a vectorised evaluator of [R(t),Q(t)] within the data."""
    x, y = np.asarray(days, dtype=float), np.asarray(totals, dtype=float)
    if (
        method not in METHODS
        or x.ndim != 1
        or y.shape != (x.size, 2)
        or x.size < 5
        or not np.isfinite(x).all()
        or not np.isfinite(y).all()
        or x[0] <= 0
        or np.any(np.diff(x) <= 0)
    ):
        raise ValueError(
            "Need a supported method and >=5 sorted finite positive tenors"
        )
    lo, hi = x[0], x[-1]
    zeros = method.endswith("_zero") or method == "nelson_siegel"
    if zeros:
        y = y * 365 / x[:, None]
    else:
        # Exact D(0) = 1 and F(0) = spot. A zero yield at t=0 is not observed.
        x, y = np.r_[0.0, x], np.vstack(([0.0, 0.0], y))
    if method == "linear_factor":
        y = np.exp(-y)
    if method == "nelson_siegel":
        interp = _ns(x, y)
    elif method.startswith("natural_cubic"):
        interp = CubicSpline(x, y, bc_type="natural", extrapolate=False)
    elif method.startswith("pchip"):
        interp = PchipInterpolator(x, y, extrapolate=False)
    elif method.startswith("akima"):
        interp = Akima1DInterpolator(x, y)  # domain restricted below, incl. SciPy 1.11
    else:

        def interp(t):
            return np.column_stack([np.interp(t, x, column) for column in y.T])

    def evaluate(t):
        t = np.atleast_1d(np.asarray(t, dtype=float))
        if t.ndim != 1 or not np.isfinite(t).all() or np.any((t < lo) | (t > hi)):
            raise ValueError("No extrapolation beyond observed positive tenors")
        values = interp(t)
        if zeros:
            values = values * t[:, None] / 365
        if method == "linear_factor":
            values = -np.log(values)
        if not np.isfinite(values).all():
            raise ValueError("Non-finite curve value")
        return values

    return evaluate


def factors(spot, totals):
    """D=exp(-R), F=S*exp(R-Q), so DF=S*exp(-Q)."""
    r, q = np.moveaxis(np.asarray(totals), -1, 0)
    with np.errstate(over="raise", invalid="raise", under="raise"):
        df, f = np.exp(-r), spot * np.exp(r - q)
        if not (
            np.all(np.isfinite(df))
            and np.all(np.isfinite(f))
            and np.all(df > 0)
            and np.all(f > 0)
            and np.allclose(df * f, spot * np.exp(-q), rtol=1e-12, atol=0)
        ):
            raise ValueError("Invalid or inconsistent discount and forward")
    return df, f


def diagnostics(days, totals, method):
    """Hold out whole interior maturities, not individual strikes or endpoints."""
    if len(days) < 6:
        raise ValueError("Need at least six usable positive tenors for holdout")
    fitted = curve(days, totals, method)
    errors = []
    for j in range(1, len(days) - 1):
        keep = np.arange(len(days)) != j
        pred = curve(days[keep], totals[keep], method)(days[j])[0]
        errors.append((pred - totals[j]) * (365 * 1e4 / days[j]))
    # 32 equal subintervals per span; difference each span separately.
    x = np.linspace(days[:-1], days[1:], 33).T
    grid = fitted(x.ravel()).reshape(*x.shape, 2)
    low, high = np.minimum(totals[:-1], totals[1:]), np.maximum(totals[:-1], totals[1:])
    outside = (grid < low[:, None] - 1e-12) | (grid > high[:, None] + 1e-12)
    forward_rates = 365 * np.diff(grid, axis=1) / np.diff(x)[:, :, None]
    factors(1.0, grid)
    residual = fitted(days) - totals
    if method != "nelson_siegel" and not np.allclose(residual, 0, rtol=0, atol=1e-12):
        raise ValueError("Interpolation failed to reproduce a node")
    return {
        "holdout_errors_bp": np.asarray(errors).tolist(),
        "rmse_bp": np.sqrt(np.mean(np.square(errors), axis=0)).tolist(),
        "mae_bp": np.mean(np.abs(errors), axis=0).tolist(),
        "max_knot_error": np.max(np.abs(residual), axis=0).tolist(),
        "spans_outside_observed_endpoints": outside.any(axis=1).sum(axis=0).tolist(),
        "min_segment_rates": forward_rates.min(axis=(0, 1)).tolist(),
        "max_segment_rates": forward_rates.max(axis=(0, 1)).tolist(),
    }


def price_cases(contract, scale):
    # Same deterministic solver and grids for every method; no MC sampling noise.
    return np.asarray(
        [
            [solve(asdict(contract), case, local, scale) for local in (False, True)]
            for case in (1, 2, 3)
        ]
    )


def study(folder, with_prices=False):
    day, spot, chains = read(folder)
    original, _ = fit(spot, chains)
    days, totals = nodes(spot, chains)
    result = {
        "date": str(day),
        "tenors_days": days.tolist(),
        "holdouts_days": days[1:-1].tolist(),
        "target_days": TARGET,
        "pair_order": ["r", "q"],
        "price_columns": ["flat", "local"],
        "price_cases": [1, 2, 3],
        "methods": {},
    }
    base_rates = np.array([original.rate, original.dividend])
    for method in METHODS:
        entry = diagnostics(days, totals, method)
        rq = curve(days, totals, method)(TARGET)[0]
        df, forward = factors(spot, rq)
        rates = rq / original.maturity
        if method == "log_linear" and not np.allclose(
            rates, base_rates, rtol=0, atol=1e-12
        ):
            raise ValueError("Log-linear baseline differs from market.py")
        entry.update(
            discount=float(df),
            forward=float(forward),
            zeros=rates.tolist(),
            change_bp=((rates - base_rates) * 1e4).tolist(),
        )
        if with_prices:
            c = replace(original, rate=float(rates[0]), dividend=float(rates[1]))
            coarse, fine = (price_cases(c, scale) for scale in (1, 2))
            if (
                not np.isfinite(coarse + fine).all()
                or np.any(fine < 0)
                or np.max(np.abs(fine - coarse)) > 0.2
            ):
                raise ValueError(f"Check finite-difference convergence for {method}")
            if method == "log_linear":
                base_coarse, base_fine = coarse, fine
            delta = fine - base_fine
            entry.update(
                prices=fine.tolist(),
                delta_points=delta.tolist(),
                max_grid_change=float(np.max(np.abs(fine - coarse))),
                max_delta_grid_change=float(
                    np.max(np.abs(delta - (coarse - base_coarse)))
                ),
            )
        result["methods"][method] = entry
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "chains", type=Path, help="Local folder with the original workbooks"
    )
    parser.add_argument(
        "--prices", action="store_true", help="Also reprice six contracts per method"
    )
    args = parser.parse_args()
    payload = study(args.chains, args.prices)
    output = Path(__file__).resolve().parents[1] / ".build" / "curve-sensitivity.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")
    print(f"Compared {len(METHODS)} methods; local results: {output}")
