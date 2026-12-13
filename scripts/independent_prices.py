"""Independent backward finite differences, using only fitted report inputs."""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import solve_banded


def diffusion(c, x, t):
    # Numerical log-strike derivatives intentionally avoid the MC implementation.
    k = np.log(x) - (c["rate"] - c["dividend"]) * t

    def smile(y):
        z = c["phi"] * y
        rho = c["rho"]
        return (
            c["vol"] ** 2
            * (1 + rho * z + np.hypot(z + rho, np.sqrt(1 - rho * rho)))
            / 2
        )

    h = 1e-4
    v, up, down = smile(k), smile(k + h), smile(k - h)
    first = (up - down) / (2 * h)
    second = (up + down - 2 * v) / h**2
    den = (1 - k * first / (2 * v)) ** 2 + t * (
        second / 2 - first**2 * (1 / v + t / 4) / 4
    )
    if np.any(den <= 0):
        raise ValueError("Invalid local variance")
    return v / den


def solve(c, case, local, scale):
    """Implicit Euler on spot/initial spot in (0, 2), zero endpoint values."""
    n = 26 if case == 3 else 126
    steps = (40 if case == 3 else 8) * scale
    dt = 0.5 / (steps * n)
    m = 800 * scale
    x = np.arange(1, 2 * m) / m
    u = c["spot"] * np.maximum(x - 1.05, 0.0)
    drift = (c["rate"] - c["dividend"]) * x * m * dt / 2
    ab = np.zeros((3, len(x)))
    for j in range(n, 0, -1):
        level = (
            (1.15 if j > 63 else np.inf)
            if case == 1
            else ((1.15 if j <= 63 else 1.25) if case == 2 else 1.15 + 0.1 * j / 26)
        )
        # Cell-average each discontinuity exactly once, at the monitored close.
        u *= np.clip((level - x) * m + 0.5, 0, 1)
        for sub in range(steps):
            t = (j * steps - sub - 0.5) * dt
            variance = diffusion(c, x, t) if local else c["vol"] ** 2
            a = 0.5 * dt * (x * m) ** 2 * variance
            ab[0, 1:] = -(a + drift)[:-1]
            ab[1] = 1 + 2 * a
            ab[2, :-1] = -(a - drift)[1:]
            u = solve_banded((1, 1), ab, u, check_finite=False)
    return u[m - 1] * np.exp(-0.5 * c["rate"])


def check(data):
    c = data["contract"]
    if c["maturity"] != 0.5 or not np.isclose(c["strike"] / c["spot"], 1.05):
        raise ValueError("Wrong contract")
    if [row["case"] for row in data["rows"]] != [1, 2, 3]:
        raise ValueError("Wrong schedules")
    for row in data["rows"]:
        for name in ("constant", "local"):
            coarse, fine = [solve(c, row["case"], name == "local", s) for s in (1, 2)]
            print(
                row["case"], name, f"coarse {coarse:.4f}, fine {fine:.4f}", flush=True
            )
            if not np.isfinite(fine + coarse) or abs(fine - coarse) > 0.2:
                raise ValueError("Grid refinement exceeds 0.2 index points")
            if name == "constant" and abs(fine - row["reference"]) > 0.2:
                raise ValueError("PDE and quadrature differ by over 0.2 points")
            for method in ("plain", "antithetic", "control"):
                v = row["models"][name][method]
                if not abs(fine - v["price"]) <= 4 * v["se"] + 0.2:
                    raise ValueError(f"Independent price mismatch for {name} {method}")


if __name__ == "__main__":
    check(json.loads(Path(sys.argv[1]).read_text()))
