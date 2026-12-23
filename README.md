# Model Risk Validation Lab

An independent risk-analytics portfolio case study for **model monitoring, AI governance, fraud analytics and model validation**. The goal is to assess a fixed fictional alert-scoring model when the incoming population changes—not to claim a production model or decide on real customers.

All inputs, labels and scores are generated from a documented synthetic process. There is no training on external data and no personal or financial information. Scores are only applied to hypothetical review triage with human oversight.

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

**Result:** the severe scenario produces score PSI 0.771, review rate 32.4% versus 9.05% in reference, and triggers illustrative drift, Brier-score and workload reviews. Twelve local tests passed. All data and internal review thresholds are fictional; these are not regulatory thresholds or empirical operational findings.

[Stress study and escalation runbook](docs/stress_review.md) · [Scenario comparison](examples/stress_scenarios.csv) · [Uncertainty evidence](examples/stress_summary.json)
