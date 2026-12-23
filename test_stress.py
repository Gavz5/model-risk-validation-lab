import unittest
from stress import differences, interval, percentile, population, review_triggers, run

class StressTests(unittest.TestCase):
    def test_population_is_reproducible_and_bounded(self):
        a=population(200,7,.7)
        self.assertEqual(a,population(200,7,.7))
        self.assertTrue(all(0 < x < 1 for x in a[0]))
        self.assertTrue(set(a[1]) <= {0,1})
        with self.assertRaises(ValueError):
            population(200, 7, 1.1)

    def test_percentile_interpolation_and_undefined(self):
        self.assertEqual(percentile([0,2],.25),.5)
        self.assertEqual(interval([None,None],2),dict(lower=None,upper=None,
            valid_resamples=0,requested_resamples=2))

    def test_bootstrap_undefined_auc_reported(self):
        result=differences(([.1,.2],[0,0]),([.6,.8],[1,1]),.5,25,17)
        self.assertEqual(result["auc_delta"]["valid_resamples"],0)
        self.assertEqual(result["review_rate_delta"]["lower"],1.0)

    def test_stress_metrics_are_deterministic(self):
        result=run(120,7,20)
        self.assertEqual(result,run(120,7,20))
        self.assertEqual([r["scenario"] for r in result["scenarios"]],
            ["stable","mild","moderate","severe"])
        for row in result["scenarios"]:
            self.assertTrue(0<=row["review_rate"]<=1)
            self.assertEqual(row["review_status"]=="REVIEW_REQUIRED",bool(row["review_triggers"]))
            for i in row["intervals"].values():
                if i["valid_resamples"]:
                    self.assertLessEqual(i["lower"],i["upper"])

    def test_review_triggers_are_explicit(self):
        self.assertEqual(review_triggers(.05,-.01,.01,.10),[])
        self.assertEqual(set(review_triggers(.4,-.1,.05,.4)),
            {"SCORE_DISTRIBUTION_DRIFT","AUC_DEGRADATION",
             "BRIER_SCORE_DEGRADATION","REVIEW_CAPACITY_EXCEEDED"})
        self.assertIn("AUC_UNDEFINED",review_triggers(.05,None,.01,.1))

    def test_invalid_resample_settings(self):
        with self.assertRaises(ValueError):
            run(200,7,19)

if __name__=="__main__":
    unittest.main()
