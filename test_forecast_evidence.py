"""Independent regression checks for the published UPI backtest.

Run python -m unittest test_forecast_evidence -v. The frozen inputs are
taken as given. These tests check the calculations, not NPCI provenance.
"""
import json
import math
import unittest
from fractions import Fraction
from pathlib import Path
from statistics import mean


def forecasts(history):
    # OLS evaluated one step ahead at x=4, with x=0,1,2,3.
    # Weights are 1/4 + (4-1.5)*(x-1.5)/5.
    a, _, c, d = history[-4:]
    return {
        "trend": d + (c - a) / 2,
        "naive": d,
        "last_increment": 2 * d - c,
        "seasonal_naive": a,
        "mean_increment": d + (d - history[0]) / (len(history) - 1),
    }


class ForecastEvidence(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).with_name("public_results.json")
        self.data = json.loads(path.read_text(encoding="utf-8"))
        self.inputs = self.data["input_quarters"]
        self.rows = self.data["walk_forward"]

    def rounded(self, reported, exact):
        self.assertTrue(math.isclose(reported, float(exact), rel_tol=0,
                                     abs_tol=0.005000001), (reported, exact))

    def verify(self):
        periods = [f"FY{22+i//4}-{23+i//4} Q{1+i%4}" for i in range(14)]
        self.assertEqual(list(self.inputs), periods)
        self.assertEqual(self.data["observations"], len(periods))
        self.assertEqual([r["period"] for r in self.rows], periods[4:])
        self.assertEqual(self.data["backtest_quarters"], len(self.rows))
        values = [Fraction(str(self.inputs[p])) for p in periods]
        errors = {name: [] for name in forecasts(values[:4])}
        for i, row in enumerate(self.rows, 4):
            self.assertEqual(Fraction(str(row["actual_million"])), values[i])
            for name, prediction in forecasts(values[:i]).items():
                self.rounded(row[name + "_million"], prediction)
                # The runner rounds forecasts before computing errors.
                error = Fraction(str(row[name + "_million"])) - values[i]
                errors[name].append(error)
                self.rounded(row["absolute_error_million"][name], abs(error))

        trend = list(map(abs, errors["trend"]))
        for name, signed in errors.items():
            metrics = self.data["metrics"][name]
            absolute = list(map(abs, signed))
            self.rounded(metrics["mae_million"], mean(absolute))
            self.rounded(metrics["rmse_million"], math.sqrt(mean(e*e for e in signed)))
            self.rounded(metrics["mean_signed_error_million"], mean(signed))
            self.rounded(metrics["max_absolute_error_million"], max(absolute))
            if name == "trend":
                continue
            summary = self.data["trend_comparison"][name]
            outcomes = {"win": [], "loss": [], "tie": []}
            for row, t, ref in zip(self.rows, trend, absolute):
                result = "tie" if t == ref else "win" if t < ref else "loss"
                self.assertEqual(row["trend_vs_benchmark"][name], result)
                outcomes[result].append(row["period"])
            for label, key in [("win", "wins"), ("loss", "losses"), ("tie", "ties")]:
                self.assertEqual(summary[key], len(outcomes[label]), name)
            self.assertEqual(summary["loss_periods"], outcomes["loss"])
            self.assertEqual(summary["tie_periods"], outcomes["tie"])
            self.rounded(summary["trend_mae_reduction_pct"],
                         100 * (1 - self.data["metrics"]["trend"]["mae_million"]
                                / metrics["mae_million"]))

    def test_published_evidence(self):
        self.verify()

    def test_detect_missing_quarter(self):
        self.verify()
        self.rows.pop(2)
        with self.assertRaises(AssertionError):
            self.verify()

    def test_detect_benchmark_mixup(self):
        self.verify()
        self.data["trend_comparison"]["last_increment"]["wins"] = 10
        with self.assertRaises(AssertionError):
            self.verify()

    def test_detect_changed_prediction(self):
        self.verify()
        self.rows[-1]["trend_million"] += 1
        with self.assertRaises(AssertionError):
            self.verify()
