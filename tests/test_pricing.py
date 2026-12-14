import math
import unittest

import numpy as np

from project4.pricing import Contract, continuous_call, discrete_reference, grid, simulate, survival


class BarrierPricingTests(unittest.TestCase):
    def test_assigned_monitoring_schedules_and_equality(self):
        t, first = grid(1)
        self.assertEqual(len(t), 126)
        self.assertTrue(np.isinf(first[:63]).all())
        self.assertEqual(first[63], 115)
        _, second = grid(2)
        self.assertEqual((second[62], second[63]), (115, 125))
        t, third = grid(3)
        self.assertEqual(len(t), 26)
        self.assertAlmostEqual(third[0], 115 + 10 / 26)
        self.assertEqual(third[-1], 125)
        self.assertEqual(survival(0., math.log(1.2), math.log(1.2), .02), 0.)

    def test_initial_spot_touch_knocks_out_continuous_control(self):
        self.assertEqual(continuous_call(Contract(), 100), 0)

    def test_reflection_price_against_terminal_bridge_integral(self):
        c = Contract(spot=100, strike=90, maturity=.5, rate=.08, dividend=.04, vol=.25)
        upper, lower = math.log(1.10), math.log(.90)
        width = (upper - lower) / 20_000
        variance = .25 ** 2 * .5
        mean = (.08 - .04 - .25 ** 2 / 2) * .5
        value = 0.0
        for i in range(20_000):
            endpoint = lower + width * (i + .5)
            density = math.exp(-(endpoint - mean) ** 2 / (2 * variance))
            bridge = -math.expm1(-2 * upper * (upper - endpoint) / variance)
            value += (100 * math.exp(endpoint) - 90) * bridge * density
        value *= math.exp(-.08 * .5) * width / math.sqrt(2 * math.pi * variance)
        self.assertAlmostEqual(continuous_call(c, 110), value, places=7)

    def test_both_zero_vol_models_reduce_to_direct_cashflow(self):
        c = Contract(vol=0, rate=.16)
        expected = math.exp(-.16 * .5) * (100 * math.exp(.15 * .5) - 105)
        self.assertAlmostEqual(discrete_reference(c, 1), expected, places=10)
        for model in ("constant", "local"):
            r = simulate(c, 1, model, 128, 32, 4150)
            self.assertAlmostEqual(r["control"]["price"], expected, places=10)
            self.assertLess(r["plain"]["se"], 1e-10)

    def test_exact_date_constant_prices_agree_with_independent_quadrature(self):
        c = Contract()
        for case in (1, 2, 3):
            ref = discrete_reference(c, case, 192)
            self.assertAlmostEqual(ref, discrete_reference(c, case, 240), places=5)
            out = simulate(c, case, "constant", 4096, 1024, 4150 + case)
            self.assertLess(abs(out["control"]["price"] - ref),
                            5 * out["control"]["se"])

    def test_constant_local_limit_preserves_paired_paths(self):
        c = Contract(skew=0, time_slope=0)
        a = simulate(c, 2, "constant", 512, 128, 42)
        b = simulate(c, 2, "local", 512, 128, 42)
        self.assertAlmostEqual(a["plain"]["price"], b["plain"]["price"], places=12)
        self.assertAlmostEqual(a["control"]["price"], b["control"]["price"], places=12)
