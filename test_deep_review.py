import math
import unittest
import public_study as study
from validate import auc,brier,psi,threshold_metrics

class ReviewTests(unittest.TestCase):
    def test_benchmark_outcomes(self):
        r=study.run()
        self.assertEqual(r["metrics"]["trend"]["mae_million"],615.87)
        self.assertEqual(r["metrics"]["last_increment"]["mae_million"],731.21)
        c=r["trend_comparison"]
        self.assertEqual((c["naive"]["wins"],c["last_increment"]["wins"],c["mean_increment"]["wins"]),(10,7,6))
        self.assertEqual(c["last_increment"]["loss_periods"],["FY23-24 Q2","FY23-24 Q3","FY25-26 Q2"])
    def test_independent_predictions_and_errors(self):
        v=study.VALUES
        for i,row in enumerate(study.run()["walk_forward"],4):
            a,b,c,d=v[i-4:i]
            self.assertAlmostEqual(row["trend_million"],round(-.5*a+0*b+.5*c+d,2),delta=.011)
            self.assertAlmostEqual(row["last_increment_million"],round(2*d-c,2),places=2)
            self.assertEqual(row["seasonal_naive_million"],a)
            for k,e in row["absolute_error_million"].items():
                self.assertAlmostEqual(e,abs(row[k+"_million"]-v[i]),places=2)
    def test_prefix_invariance(self):
        full=study.run()["walk_forward"]
        for n in range(5,len(study.VALUES)+1):
            self.assertEqual(study.evaluate(study.VALUES[:n],study.PERIODS[:n])["walk_forward"],full[:n-4])
    def test_stress_can_fail(self):
        s=study.run()["synthetic_stress"]
        self.assertEqual(s["flat"]["trend_comparison"]["naive"]["ties"],4)
        self.assertEqual(s["abrupt_slowdown"]["trend_comparison"]["naive"]["losses"],3)
        self.assertLess(s["abrupt_slowdown"]["trend_comparison"]["naive"]["trend_mae_reduction_pct"],0)
    def test_invalid_observations(self):
        for bad in (float("nan"),float("inf"),-1):
            with self.assertRaises(ValueError):
                study.evaluate([1,2,3,4,bad],list("abcde"))
    def test_degenerate_metrics(self):
        self.assertIsNone(auc([.2,.5],[0,0]))
        self.assertEqual(auc([.5,.5],[0,1]),.5)
        self.assertEqual(brier([0,1],[0,1]),0)
        self.assertIsNone(threshold_metrics([.1,.2],[0,0],.5)["recall"])
        for epsilon in (0,float("nan"),float("inf")):
            with self.assertRaises(ValueError):
                psi([.1],[.2],epsilon)
