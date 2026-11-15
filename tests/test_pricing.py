import math
import unittest
from dataclasses import replace

import pricing as p


class PricingChecks(unittest.TestCase):
    def test_one_fixing_becomes_published_vanilla_fixture(self):
        c = p.Contract(r=.05, q=0, sigma=.2, n=1)
        for value in (p.geometric(c), p.moment_match(c), p.vanilla(c)):
            self.assertAlmostEqual(value, 10.4505835721856, places=9)
        result = p.simulate(c, 500, 50, 420)
        self.assertAlmostEqual(result["cv"]["price"], p.vanilla(c), places=9)
        self.assertLess(result["cv"]["se"], 1e-12)

    def test_zero_volatility_cashflow(self):
        c = p.Contract(n=2, r=.06, q=.01, sigma=0)
        answer = math.exp(-.06) * (50 * (math.exp(.025) + math.exp(.05)) - 100)
        result = p.simulate(c, 100, 20, 123)
        for value in (result["cv"]["price"], result["plain"]["price"], p.quad_two(c)):
            self.assertAlmostEqual(value, answer, places=10)

    def test_two_fixings_against_conditional_quadrature(self):
        c = p.Contract(n=2, sigma=.45)
        ref = p.quad_two(c, 8000)
        self.assertAlmostEqual(ref, p.quad_two(c, 4000), places=5)
        result = p.simulate(c, 16_384, 2048, 4150)
        error = abs(result["cv"]["price"] - ref)
        self.assertLess(error, 4 * result["cv"]["se"])
        self.assertLess(result["cv"]["se"], .2 * result["plain"]["se"])

    def test_model_bounds(self):
        for sigma in (.1, .3, .6):
            for k in (85, 100, 115):
                c = p.Contract(k=k, sigma=sigma)
                result = p.simulate(c, 4096, 512, 99)["cv"]
                lower, upper = p.bounds(c)
                self.assertGreaterEqual(result["price"] + 4 * result["se"], lower)
                self.assertLessEqual(result["price"] - 4 * result["se"], upper)

    def test_rejects_invalid_contract(self):
        with self.assertRaises(ValueError):
            replace(p.Contract(), n=0)
        with self.assertRaises(ValueError):
            replace(p.Contract(), sigma=-.1)
