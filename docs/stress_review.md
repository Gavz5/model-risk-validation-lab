# Independent stress review and escalation runbook

## Question
How do a fixed model's score distribution, ranking, probabilistic accuracy and operational workload change as a fictional monitoring environment departs from the reference?

## Experiment design
The fixed score uses simulated amount and velocity signals plus a binary route signal. Four independently seeded monitoring populations have severity 0, 0.35, 0.7 and 1.0. Severity changes both feature distributions and the label-generating relationship. Each population and the reference have 2,000 observations (10,000 generated observations total); no training or threshold tuning is performed. The same fixed review threshold of 0.50 is used across scenarios.

Run `python stress.py --n 2000 --resamples 250 --seed 2026 --out output`. The evidence contains 250 independent case-bootstrap resamples per scenario, 95% percentile intervals for monitoring-minus-reference differences in ROC-AUC, Brier score and review rate, and the number of valid replicates. The baseline is resampled independently from the monitoring population. These are Monte Carlo descriptions for the illustrative generated samples, not real-world estimates or multiple-comparison-adjusted inference. The standard bootstrap assumes independent observations; clustered or time-dependent events require appropriate alternative uncertainty methods.

## Example findings
| Scenario | Score PSI | ROC-AUC | Brier | Review rate | Illustrative response |
|---|---:|---:|---:|---:|---|
| Stable | 0.006 | 0.773 | 0.140 | 8.0% | No demo trigger |
| Mild | 0.114 | 0.736 | 0.175 | 15.6% | No demo trigger |
| Moderate | 0.361 | 0.728 | 0.197 | 22.2% | Review drift and Brier |
| Severe | 0.771 | 0.727 | 0.209 | 32.4% | Review drift, Brier and capacity |

Reference review rate: 9.05%. The severe scenario's 32.4% review rate exceeds the demonstration's 25% workload budget. Review capacity is an illustrative assumption, not an empirical industry benchmark. Brier measures probabilistic accuracy (not exclusively calibration); inspect reliability bins and ECE alongside it. PSI is sensitive to bin choice and smoothing, not proof of concept drift. No trigger means only the chosen point thresholds were not crossed, not that the model is approved.

## Operational review
| Signal | Illustrative trigger | Human-owned investigation |
|---|---|---|
| Score PSI | >= 0.25 | Check input and score distributions; investigate source or population changes |
| ROC-AUC change | <= -0.05 or undefined | Challenge ranking stability and check adequate labelled sample |
| Brier change | >= 0.035 | Evaluate probabilistic errors, calibration and label quality |
| Review rate | > 25% | Compare queue load to available analyst capacity; escalate rather than silently increase threshold |

The thresholds above are deliberately hypothetical and must be replaced by documented, validated owner-approved criteria in any deployment. A real monitoring framework also needs fairness assessment, governance approvals, model-level accountability, data quality and privacy checks, and versioned escalation decisions. This demo never takes an automated adverse action.

## Independent feedback invited
Reviewers are welcome to challenge the population assumptions, confidence interval methodology, choice of drift bins and practical workload interpretation. Provide a reproducible example or evidence, not personal or financial records.
