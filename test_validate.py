import unittest
from validate import auc,brier,psi,threshold_metrics,calibration,run

class ModelRiskTests(unittest.TestCase):
    def test_auc_perfect_random_ties(self):
        self.assertEqual(auc([.1,.2,.8,.9],[0,0,1,1]),1)
        self.assertEqual(auc([.5,.5,.5,.5],[0,0,1,1]),.5)
        self.assertIsNone(auc([.1,.2],[0,0]))
    def test_brier_and_calibration(self):
        self.assertEqual(brier([0,1],[0,1]),0)
        _,ece=calibration([0,1],[0,1],"demo");self.assertEqual(ece,0)
    def test_psi(self):
        self.assertAlmostEqual(psi([.1,.2,.3],[.1,.2,.3]),0)
        self.assertGreater(psi([.1,.2,.3],[.8,.9,1]),0)
    def test_threshold_conservation(self):
        x=threshold_metrics([.1,.4,.6,.7],[0,1,1,0],.5)
        self.assertEqual(sum(x[k] for k in ("tp","fp","tn","fn")),4)
        self.assertEqual(x["review_rate"],.5)
    def test_repeatable_case(self):
        self.assertEqual(run(200,7),run(200,7))
        self.assertEqual(run(200,7)[0]["rows_per_population"],200)
    def test_invalid_probabilities(self):
        with self.assertRaises(ValueError): auc([.5,1.2],[0,1])

if __name__=="__main__": unittest.main()
