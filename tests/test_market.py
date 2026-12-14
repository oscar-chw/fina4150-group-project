import unittest
from datetime import date

import numpy as np

from project4 import market


class MarketTests(unittest.TestCase):
    def test_pairs_by_strike_and_rejects_crossed(self):
        rows = [
            [100, "C", 4, 6, 0, 0, 0, 105, "P", 7, 9],
            [105, "C", 3, 2, 0, 0, 0, 100, "P", 3, 5],
        ]
        self.assertEqual(market.pairs(rows), [(100, 5, 4)])

    def test_expiry_minus_days(self):
        self.assertEqual(
            market.dates("17-Jun-27 (196d); CSize 100"), (date(2026, 12, 3), 196)
        )
        with self.assertRaises(ValueError):
            market.dates("17-Jun-27")

    def test_forward_and_discount(self):
        strikes = np.arange(92, 110)
        quotes = [(k, 12 + 0.98 * (101 - k), 12) for k in strikes]
        forward, discount = market.parity(quotes, 100)
        self.assertAlmostEqual(forward, 101)
        self.assertAlmostEqual(discount, 0.98)

    def test_flat_smile_has_constant_local_vol(self):
        c = market.Smile(vol=0.19, rho=0, phi=0)
        for t in (0, 0.2, 0.5):
            np.testing.assert_allclose(c.sigma(t, np.array([-0.2, 0, 0.2])), 0.19)

    def test_option_vol_inversion(self):
        from math import log

        for k in (90, 100, 110):
            price = market.call(100, k, 0.98, 0.5, 0.24)
            put = price - 0.98 * (100 - k)
            self.assertAlmostEqual(market.implied(k, price, put, 100, 0.98, 0.5), 0.24)
            self.assertAlmostEqual(market.Smile(phi=0).variance(log(k / 100)), 0.04)

    def test_invalid_result_rejected(self):
        with self.assertRaises(ValueError):
            market.verify({"rows": []})

    def test_refinement_couples_terminal_value_without_skew(self):
        from project4.pricing import local_refinement

        c = market.Smile(phi=0)
        result = local_refinement(c, 3, 256, 123, (4, 8, 16))
        self.assertLess(abs(result["gap_16_minus_8"]["price"]), 1e-10)
        with self.assertRaises(ValueError):
            local_refinement(c, 3, 256, 123, (4, 7, 16))

    def test_same_day_required(self):
        import tempfile
        from openpyxl import Workbook

        with tempfile.TemporaryDirectory() as folder:
            for i in range(11):
                book = Workbook()
                sheet = book.active
                sheet.append(["Calls"])
                sheet.append(["Strike", "Ticker", "Bid", "Ask", "", "", ""] * 2)
                sheet.append([f"{3 + i + (i == 10):02}-Dec-26 ({i}d); CSize 100"])
                book.save(
                    market.Path(folder) / ("0DTE.xlsx" if not i else f"{i}W.xlsx")
                )
            with self.assertRaisesRegex(ValueError, "matching snapshots"):
                market.read(market.Path(folder))

    def test_report_validation(self):
        from copy import deepcopy
        from dataclasses import asdict

        stat = dict(price=1.0, se=0.1, ci95=[0.804, 1.196])
        model = dict(plain=stat, antithetic=stat, control=stat)
        report = dict(
            contract=asdict(market.Smile(vol=0.15, phi=5)),
            rows=[
                dict(
                    case=i,
                    count=65536,
                    pilot=8192,
                    reference=1.0,
                    models=dict(constant=model, local=model),
                    paired_model_gap=dict(price=0.0, se=0.1, ci95=[-0.196, 0.196]),
                )
                for i in (1, 2, 3)
            ],
            vanilla=[dict(model=1.0, **stat) for _ in range(3)],
            weekly=dict(steps=[4, 8, 16]),
        )
        market.verify(report)
        for field in ("local", "reference", "gap", "se", "vanilla"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                bad = deepcopy(report)
                row = bad["rows"][0]
                if field == "local":
                    del row["models"]["local"]
                elif field == "reference":
                    row["reference"] = float("nan")
                elif field == "gap":
                    row["paired_model_gap"]["price"] = 0.5
                elif field == "se":
                    row["models"]["constant"]["plain"]["se"] = float("inf")
                else:
                    bad["vanilla"][0]["model"] = float("nan")
                market.verify(bad)
