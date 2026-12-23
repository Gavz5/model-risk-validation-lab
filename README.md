# Model Risk Validation Lab

## Technical review (24 December 2026)

The stronger four-benchmark comparison is now public: 10/10 wins over persistence, 7/10 against last increment and 6/10 against average increment. The three last-increment loss quarters, stress failures, MAE/RMSE and source-version caveats are recorded explicitly. **20 local tests passed.** Read the [technical review](docs/technical_review.md) for verified results, failure cases, reproduction steps and limitations.

## Public-data / public-reference case study (23 December 2026)

A separate walk-forward validation study uses 14 quarterly UPI transaction-volume observations (million transactions) from NPCI's September 2025 statistics. FY25–26 Q2 is the sum of its July–September figures. The last 10 quarterly forecasts use only prior observations; the four-quarter linear trend has MAE 615.87 million vs 3,485.27 million for the last-quarter baseline. This is a small historical aggregate demand-forecasting experiment, not a credit/fraud model, proof of production performance, or validation of the original synthetic binary classifier.

Reproduce: `python public_study.py`; verify: `python -m unittest discover -v`. Inspect the [published result](public_results.json) and [runner](public_study.py). 
**Source:** [National Payments Corporation of India, Retail Payments Statistics, September 2025](https://www.npci.org.in/uploads/Retail_Payments_Statistics_Sep25_f79e09d07c.pdf), UPI row, volume columns in millions. Selected aggregate numeric observations, not customer or bank-level records. Published historical figures only; no affiliation or endorsement implied.



An independent risk-analytics portfolio case study for **model monitoring, AI governance, fraud analytics and model validation**. The goal is to assess a fixed fictional alert-scoring model when the incoming population changes—not to claim a production model or decide on real customers.

The original alert-model inputs, labels and scores are generated from a documented synthetic process. The separate public-data forecasting study uses aggregate UPI volumes and no individual-level information. Scores are only applied to hypothetical review triage with human oversight.

## What is measured
- ROC-AUC (rank statistic with tie handling); distinguishes ranking quality from a particular decision threshold.
- Brier score and reliability bins (observed outcome rates vs mean predicted scores).
- Population Stability Index (PSI) from identical score bins with documented smoothing.
- Threshold sensitivity: precision, recall, false-positive rate and analyst review volume.
- Reference vs simulated shifted monitoring populations.

```mermaid
flowchart LR
 A[Seeded synthetic reference] --> D[Independent evaluation]
 B[Seeded monitoring population] --> D
 C[Fixed demo scoring function] --> D
 D --> E[Performance and calibration]
 D --> F[Drift and threshold scenarios]
 E --> G[Risk review evidence]
 F --> G
```

## Run
Python 3.10+; no external dependencies.

```bash
python validate.py --out output
python -m unittest discover -v
```

Output: `validation_summary.json`, `threshold_sensitivity.csv`, `calibration.csv`, and `score_distribution.csv`. Seed and sample size can be configured. The baseline and monitoring populations contain separately generated observations; the score function is fixed.

## Governance and limitations
The synthetic monitoring population intentionally changes feature distributions and introduces an omitted relationship. The reference model is knowingly imperfect; metrics describe only the generated sample. PSI is a descriptive drift indicator, not evidence of causality or automatic rejection. This lab does not validate fairness, prove regulatory compliance, or confer authority to restrict accounts. Any real implementation requires representative data, documented validation, independent approval, privacy protections, escalation and human review.

See [model card](docs/model_card.md) for assumptions and review procedures.
## Drift stress testing and independent challenge

`python stress.py --n 2000 --resamples 250 --seed 2026 --out output` evaluates a stable reference against four independent simulated monitoring populations of increasing shift, with 95% percentile bootstrap intervals for AUC, Brier and review-rate differences.

**Result:** the severe scenario produces score PSI 0.771, review rate 32.4% versus 9.05% in reference, and triggers illustrative drift, Brier-score and workload reviews. See the updated test count above. All data and internal review thresholds are fictional; these are not regulatory thresholds or empirical operational findings.

[Stress study and escalation runbook](docs/stress_review.md) · [Scenario comparison](examples/stress_scenarios.csv) · [Uncertainty evidence](examples/stress_summary.json)
