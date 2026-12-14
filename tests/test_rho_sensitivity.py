import unittest
from dataclasses import replace
from math import sqrt

import numpy as np

from project4.market import Smile
from project4.pricing import compare, payoffs
from project4.rho_sensitivity import (
    additional_paths,
    compare_case,
    paired_refinement,
    scenarios,
    surface,
)


class RhoTests(unittest.TestCase):
    def setUp(self):
        self.c = Smile(vol=0.16, rho=-0.61, phi=8.5)
        self.models = scenarios(self.c)

    def test_absolute_shocks_hold_everything_else_fixed(self):
        self.assertEqual(self.c, self.models["base"])
        for name, diff in (("down", -0.01), ("up", 0.01)):
            self.assertEqual(self.models[name], replace(self.c, rho=self.c.rho + diff))

    def test_invalid_bumps_rejected_not_clipped(self):
        for rho in (-0.99, 0.99, np.nan):
            with self.assertRaises(ValueError):
                scenarios(replace(self.c, rho=rho))
        with self.assertRaisesRegex(ValueError, "bound"):
            scenarios(replace(self.c, phi=25))
        with self.assertRaisesRegex(ValueError, "105%"):
            scenarios(replace(self.c, strike=95))

    def test_atm_implied_vol_unchanged_and_diffusion_positive(self):
        for m in self.models.values():
            implied, local = surface(m)
            self.assertEqual(implied.shape, (71,))
            self.assertEqual(local.shape, (27, 71))
            self.assertAlmostEqual(implied[30], self.c.vol)
            self.assertTrue((local > 0).all())
            self.assertTrue((implied > 0).all())

    def test_paired_differences_and_standard_errors_from_original_shocks(self):
        n, pilot = 1024, 128
        result = compare_case(self.models, 2, n, pilot, False)
        rows = result["scenarios"]
        original = compare(self.c, 2, n, pilot, 4170, 2)["models"]["local"]["control"]
        self.assertEqual(rows["base"]["controlled"], original)

        def draw(model):
            return payoffs(model, 2, 2, n, np.random.default_rng(4171))[1][0]

        for name in ("down", "up"):
            diff = draw(self.models[name]) - draw(self.c)
            stats = rows[name]["paired_change"]
            self.assertAlmostEqual(stats["price"], diff.mean())
            self.assertAlmostEqual(stats["se"], diff.std(ddof=1) / sqrt(n))
            self.assertAlmostEqual(
                stats["price"], rows[name]["controlled"]["price"] - original["price"]
            )

    def test_flat_smile_removes_rho_effect_on_both_meshes(self):
        models = scenarios(replace(self.c, phi=0.0))
        paired = paired_refinement(models, 3, 8, 4180, 512)
        for name in ("down", "up"):
            for key in ("original", "doubled", "difference"):
                self.assertEqual(paired[name][key]["ci95"], [0.0, 0.0])

    def test_refined_replays_original_and_compares_pathwise(self):
        result = compare_case(self.models, 1, 512, 128, False)
        refinement = paired_refinement(self.models, 1, 2, 4160, 512)
        for k in ("down", "up"):
            r = refinement[k]
            self.assertEqual(r["original"], result["scenarios"][k]["paired_change"])
            self.assertAlmostEqual(
                r["difference"]["price"], r["doubled"]["price"] - r["original"]["price"]
            )

    def test_repeat_is_separate_and_reproducible(self):
        draws = additional_paths(self.models, 3, 8, [10, 11], 256)
        self.assertEqual(draws, additional_paths(self.models, 3, 8, [10, 11], 256))
        for k in ("down", "up"):
            expected = []
            for seed in (10, 11):
                bumped, base = (
                    payoffs(m, 3, 8, 256, np.random.default_rng(seed))[1][0]
                    for m in (self.models[k], self.c)
                )
                expected.extend(bumped - base)
            self.assertAlmostEqual(draws[k]["se"], np.std(expected, ddof=1) / sqrt(512))
