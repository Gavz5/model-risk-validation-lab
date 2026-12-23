import unittest
import json
from pathlib import Path
import public_study

class PublicStudyTests(unittest.TestCase):
    def test_case_invariants(self):
        r=public_study.run()
        self.assertEqual((r["observations"],r["backtest_quarters"]),(14,10))
        self.assertEqual(r["input_quarters"]["FY25-26 Q2"],59109.69)
        for i,row in enumerate(r["walk_forward"],4):
            self.assertEqual(row["naive_million"],public_study.VALUES[i-1])
            self.assertEqual(row["actual_million"],public_study.VALUES[i])
        self.assertEqual(public_study.predict_trend([1,2,3,4]),5)
        self.assertGreaterEqual(r["metrics"]["trend"]["rmse_million"],r["metrics"]["trend"]["mae_million"])
    def test_published_output_reproducible(self):
        expected=json.loads(Path(__file__).with_name("public_results.json").read_text())
        self.assertEqual(public_study.run(),expected)

if __name__ == "__main__":
    unittest.main()
