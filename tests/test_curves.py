import unittest
from math import exp

import numpy as np

from project4.curves import METHODS, TARGET, curve, diagnostics, factors, nodes


class CurveTests(unittest.TestCase):
    def setUp(self):
        self.days = np.array([21.0, 45.0, 67.0, 91.0, 120.0, 150.0, 176.0, 196.0])
        self.rates = np.array([0.04, 0.012])
        self.flat = self.days[:, None] * self.rates / 365
        self.totals = self.flat + 0.0001 * np.sin(np.arange(len(self.days)))[:, None]

    def test_parity_nodes_and_missing_chain(self):
        chains = [(12, [])]
        for d, (r, q) in zip(self.days, self.flat, strict=True):
            f, df = 100 * exp(r - q), exp(-r)
            chains.append((d, [(k, 20 + df * (f - k), 20) for k in range(91, 110)]))
        days, totals = nodes(100.0, chains)
        np.testing.assert_equal(days, self.days)
        np.testing.assert_allclose(totals, self.flat, rtol=0, atol=2e-13)
        with self.assertRaises(ValueError):
            nodes(100.0, [(42, [])])

    def test_no_extrapolation_or_bad_nodes(self):
        for method in METHODS:
            with self.subTest(method=method):
                f = curve(self.days, self.totals, method)
                for t in (0.0, 20.99, 196.01, np.nan, np.inf):
                    with self.assertRaises(ValueError):
                        f(t)
        for x in (self.days[::-1], self.days * 0, self.days * np.nan):
            with self.assertRaises(ValueError):
                curve(x, self.totals, "log_linear")
        with self.assertRaises(ValueError):
            diagnostics(self.days[:5], self.flat[:5], "pchip")

    def test_exact_interpolants_and_parity(self):
        for name in METHODS:
            with self.subTest(name=name):
                f = curve(self.days, self.totals, name)
                if name != "nelson_siegel":
                    np.testing.assert_allclose(f(self.days), self.totals, atol=1e-13)
                grid = f(np.linspace(21.0, 196.0, 257))
                df, forward = factors(100.0, grid)
                np.testing.assert_allclose(
                    df * forward, 100 * np.exp(-grid[:, 1]), rtol=1e-12
                )

    def test_baseline_is_existing_log_df_log_forward_rule(self):
        r, q = self.totals.T
        df = np.exp(-r)
        forwards = 100 * np.exp(r - q)
        actual = factors(100.0, curve(self.days, self.totals, "log_linear")(TARGET)[0])
        expected = [
            np.exp(np.interp(TARGET, self.days[-2:], np.log(v[-2:])))
            for v in (df, forwards)
        ]
        np.testing.assert_allclose(actual, expected, rtol=1e-13)

    def test_flat_yields_and_factor_interpolation(self):
        for name in METHODS:
            with self.subTest(name=name):
                actual = curve(self.days, self.flat, name)(TARGET)[0]
                expected = self.rates * TARGET / 365
                if name == "linear_factor":
                    weight = (TARGET - 176) / 20
                    discounts = np.exp(-self.flat[-2:])
                    expected = -np.log(
                        (1 - weight) * discounts[0] + weight * discounts[1]
                    )
                np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-13)

    def test_holdout_in_basis_points_excludes_target_node(self):
        y = self.flat.copy()
        y[3] += np.array([0.001, -0.0002]) * self.days[3] / 365
        for method in METHODS:
            with self.subTest(method=method):
                report = diagnostics(self.days, y, method)
                errors = report["holdout_errors_bp"]
                self.assertEqual(len(errors), len(self.days) - 2)
                if method != "linear_factor":
                    np.testing.assert_allclose(errors[2], [-10, 2], atol=1e-9)
                np.testing.assert_allclose(
                    report["rmse_bp"], np.sqrt(np.mean(np.square(errors), axis=0))
                )

    def test_shape_preservation_is_not_assumed_for_every_spline(self):
        y = np.array([[0, 1, 1.01, 1.02, 2, 2.1, 2.2, 2.3]]).T * np.array(
            [0.001, 0.002]
        )
        for method in ("pchip", "log_linear", "linear_factor"):
            self.assertEqual(
                diagnostics(self.days, y, method)["spans_outside_observed_endpoints"],
                [0, 0],
            )
        self.assertGreater(
            diagnostics(self.days, y, "natural_cubic")[
                "spans_outside_observed_endpoints"
            ][0],
            0,
        )
