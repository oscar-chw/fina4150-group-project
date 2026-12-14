"""Local-volatility sensitivity to one-percentage-point SSVI rho shocks."""

import argparse
import json
from dataclasses import asdict, replace
from math import sqrt
from pathlib import Path

import numpy as np

from project4.market import Smile
from project4.pricing import continuous_call, fit_beta, grid, payoffs, stats
from scripts.independent_prices import solve

SHOCKS = {"base": 0.0, "down": -0.01, "up": 0.01}


def scenarios(c):
    """Bump only rho. A failed domain or sufficient SSVI check is never clipped."""
    result = {}
    if c.maturity != 0.5 or not np.isclose(c.strike / c.spot, 1.05, rtol=0, atol=1e-12):
        raise ValueError("Expected the assigned six-month 105% call")
    for name, shock in SHOCKS.items():
        b = replace(c, rho=c.rho + shock)
        if not (-1 < b.rho < 1 and np.isfinite(b.phi) and b.phi >= 0 and b.vol > 0):
            raise ValueError(f"Invalid SSVI parameters for {name}")
        theta = b.maturity * b.vol**2
        if theta * (1 + abs(b.rho)) * max(b.phi, b.phi**2) >= 4:
            raise ValueError(f"SSVI sufficient bound not satisfied for {name}")
        result[name] = b
    return result


def surface(c):
    """Annualised vols on the same K/F (or S/F) grid in each scenario."""
    ratios = np.linspace(0.85, 1.20, 71)
    times = np.linspace(0, c.maturity, 27)
    k = np.log(ratios)
    implied = np.sqrt(c.variance(k))
    # Smile.sigma expects log(S/S0), not log(S/F(t)).
    local = np.array([c.sigma(t, k + c.drift * t) for t in times])
    for a in (implied, local):
        if not np.isfinite(a).all() or np.any(a <= 0):
            raise ValueError("Invalid implied or local volatility")
    return implied, local


def changes(diff):
    """Max and RMS change, in volatility percentage points."""
    return {
        "max_abs_pp": float(np.max(np.abs(diff)) * 100),
        "rms_pp": float(np.sqrt(np.mean(diff**2)) * 100),
    }


def compare_case(models, case, n=65536, pilot=8192, check_grid=True):
    if n < 2 or pilot < 2:
        raise ValueError("Need at least two independent paths in each sample")
    c = models["base"]
    steps = 8 if case == 3 else 2
    seed = 4150 + case * 10
    _, local, companion = payoffs(c, case, steps, pilot, np.random.default_rng(seed))
    beta = fit_beta(local[0], companion[0])
    mean = continuous_call(c, c.spot * (1.15 if case == 1 else 1.20))
    estimates = {}
    # Same independent pilot, fixed control coefficient and common path draws.
    # On a difference the flat-volatility companion cancels path by path.
    for name in SHOCKS:
        b = models[name]
        _, x, y = payoffs(b, case, steps, n, np.random.default_rng(seed + 1))
        if name == "base":
            base = x[0].copy()
            companion0 = y[0].copy()
        if not np.array_equal(y[0], companion0):
            raise ValueError("The companion shocks no longer match")
        values = x[0] + beta * (mean - y[0])
        delta = x[0] - base
        if not np.isfinite(values).all():
            raise ValueError("Nonfinite local price")
        row = {
            "controlled": stats(values),
            "paired_change": stats(delta),
            "changed_paths": int(np.count_nonzero(delta)),
        }
        if check_grid:
            coarse, fine = (float(solve(asdict(b), case, True, s)) for s in (1, 2))
            if name == "base":
                coarse0, fine0 = coarse, fine
            if (
                not np.isfinite(coarse + fine)
                or min(coarse, fine) < 0
                or abs(fine - coarse) > 0.2
            ):
                raise ValueError(f"Grid convergence failure, Case {case} {name}")
            grid_delta = fine - fine0
            grid_delta_change = abs(grid_delta - (coarse - coarse0))
            price = row["controlled"]
            paired = row["paired_change"]
            row.update(
                fd_price=fine,
                fd_change=grid_delta,
                fd_grid_change=abs(fine - coarse),
                fd_delta_grid_change=grid_delta_change,
                price_check=abs(fine - price["price"]) <= 4 * price["se"] + 0.2,
                change_check=abs(grid_delta - paired["price"])
                <= 4 * paired["se"] + grid_delta_change + 1e-10,
            )
        estimates[name] = row
    return {
        "case": case,
        "seed": seed,
        "steps": steps,
        "paths": n,
        "pilot": pilot,
        "fixed_beta": beta,
        "scenarios": estimates,
    }


def additional_paths(models, case, steps, seeds, n):
    """Independent batches for the paired change only, without a new control fit."""
    samples = {"down": [], "up": []}
    for seed in seeds:
        for name in SHOCKS:
            x = payoffs(models[name], case, steps, n, np.random.default_rng(seed))[1][0]
            if name == "base":
                base = x
            else:
                samples[name].append(x - base)
    return {name: stats(np.concatenate(batches)) for name, batches in samples.items()}


def paired_refinement(models, case, steps, seed, n):
    """Split each original Brownian increment into two conditional half-steps."""
    c = models["base"]
    times, barriers = grid(case, c)
    dt = c.maturity / len(times) / steps
    rng = np.random.default_rng(seed + 1)
    bridge_seed = seed + 30000
    bridge = np.random.default_rng(bridge_seed)
    # rows = scenarios; first axis = original and doubled meshes.
    states = np.zeros((2, len(models), n))
    alive = np.ones_like(states, dtype=bool)

    def advance(state, t, width, dw):
        for index, name in enumerate(SHOCKS):
            sigma = models[name].sigma(t, state[index])
            state[index] += (c.drift - 0.5 * sigma**2) * width + sigma * dw

    for j, h in enumerate(np.log(barriers / c.spot)):
        for u in range(steps):
            t = (j * steps + u) * dt
            dw = rng.standard_normal(n) * sqrt(dt)
            noise = bridge.standard_normal(n) * sqrt(dt)
            advance(states[0], t, dt, dw)
            advance(states[1], t, dt / 2, (dw + noise) / 2)
            advance(states[1], t + dt / 2, dt / 2, (dw - noise) / 2)
        alive &= states < h
    prices = c.df * np.maximum(c.spot * np.exp(states) - c.strike, 0) * alive
    result = {"steps": [steps, steps * 2], "bridge_seed": bridge_seed, "paths": n}
    for i, name in enumerate(SHOCKS):
        if name == "base":
            continue
        coarse, fine = prices[:, i] - prices[:, 0]
        result[name] = {
            "original": stats(coarse),
            "doubled": stats(fine),
            "difference": stats(fine - coarse),
        }
    return result


def study(data, replicate=False, refine=False):
    models = scenarios(Smile(**data["contract"]))
    iv0, lv0 = surface(models["base"])
    grids = {}
    for name, b in models.items():
        iv, lv = surface(b)
        grids[name] = {
            "rho": b.rho,
            "implied_change": changes(iv - iv0),
            "local_change": changes(lv - lv0),
            "min_local_vol": float(lv.min()),
            "max_local_vol": float(lv.max()),
        }
    rows = [compare_case(models, case) for case in (1, 2, 3)]
    if refine:
        for row in rows:
            result = paired_refinement(
                models, row["case"], row["steps"], row["seed"], row["paths"]
            )
            for name in ("down", "up"):
                est = row["scenarios"][name]["paired_change"]
                if any(
                    not np.isclose(
                        result[name]["original"][key], est[key], rtol=1e-11, atol=1e-11
                    )
                    for key in ("price", "se")
                ):
                    raise ValueError(
                        "The coarse refinement must reproduce the original paired change"
                    )
            row["refinement"] = result
    if replicate:
        # Preselected non-overlapping seeds for every scenario, not just outliers.
        for row in rows:
            seeds = [14150 + 10 * row["case"] + i for i in range(4)]
            checks = additional_paths(
                models, row["case"], row["steps"], seeds, row["paths"]
            )
            row["replication"] = {
                "seeds": seeds,
                "paths": len(seeds) * row["paths"],
                "paired_change": checks,
            }
            for name, est in checks.items():
                ref = row["scenarios"][name]
                ref["replication_check"] = (
                    abs(est["price"] - ref["fd_change"])
                    <= 4 * est["se"] + ref["fd_delta_grid_change"] + 1e-10
                )
    if "rows" in data:
        for actual, expected in zip(rows, data["rows"], strict=True):
            ref = expected["models"]["local"]["control"]
            base = actual["scenarios"]["base"]["controlled"]
            if actual["case"] != expected["case"] or any(
                not np.isclose(base[k], ref[k], rtol=1e-11, atol=1e-11)
                for k in ("price", "se")
            ):
                raise ValueError("Base replay differs from the supplied market study")
    return {
        "shock_absolute_rho": 0.01,
        "surface": grids,
        "rows": rows,
        "all_fd_checks": all(
            v["price_check"] and v["change_check"] and v.get("replication_check", True)
            for row in rows
            for v in row["scenarios"].values()
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="Local market.json or fitted.json")
    parser.add_argument(
        "--replicate",
        action="store_true",
        help="Repeat each change on four new matched batches",
    )
    parser.add_argument(
        "--refine",
        action="store_true",
        help="Double the time mesh using the same Brownian paths",
    )
    args = parser.parse_args()
    payload = study(json.loads(args.report.read_text()), args.replicate, args.refine)
    out = Path(__file__).resolve().parents[1] / ".build" / "rho-sensitivity.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")
    if not payload["all_fd_checks"]:
        raise SystemExit(f"Review numerical diagnostics before use: {out}")
    print(f"Base and both rho shocks checked for all three cases: {out}")
