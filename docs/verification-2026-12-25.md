# Verification • 25 December 2026

Tested revision [ead5fb5](https://github.com/Gavz5/model-risk-validation-lab/tree/ead5fb53813950f219bcc1b56963d7b60127dd76). Python 3.12.16, local run. All 24 tests passed. The rerun matched [the saved results](../public_results.json) by JSON value.

The rolling four-quarter trend beat the previous level in 10 of 10 forecasts and the last increment in 7 of 10. Against the mean increment it won 6 of 10. Using all historical quarters to fit the trend instead reduced last-increment wins to 3 of 10. Sample size and window choice matter.

## Reproduce the project checks

From the tested revision run `python -m unittest discover -v` and `python public_study.py`. Compare the second command’s JSON with public_results.json. The test count excludes any separate teaching example above. These checks cover the documented scenarios only.

[Technical review](technical_review.md)

```text
test_benchmark_outcomes (test_deep_review.ReviewTests.test_benchmark_outcomes) ... ok
test_degenerate_metrics (test_deep_review.ReviewTests.test_degenerate_metrics) ... ok
test_independent_predictions_and_errors (test_deep_review.ReviewTests.test_independent_predictions_and_errors) ... ok
test_invalid_observations (test_deep_review.ReviewTests.test_invalid_observations) ... ok
test_prefix_invariance (test_deep_review.ReviewTests.test_prefix_invariance) ... ok
test_stress_can_fail (test_deep_review.ReviewTests.test_stress_can_fail) ... ok
test_detect_benchmark_mixup (test_forecast_evidence.ForecastEvidence.test_detect_benchmark_mixup) ... ok
test_detect_changed_prediction (test_forecast_evidence.ForecastEvidence.test_detect_changed_prediction) ... ok
test_detect_missing_quarter (test_forecast_evidence.ForecastEvidence.test_detect_missing_quarter) ... ok
test_published_evidence (test_forecast_evidence.ForecastEvidence.test_published_evidence) ... ok
test_case_invariants (test_public_study.PublicStudyTests.test_case_invariants) ... ok
test_published_output_reproducible (test_public_study.PublicStudyTests.test_published_output_reproducible) ... ok
test_bootstrap_undefined_auc_reported (test_stress.StressTests.test_bootstrap_undefined_auc_reported) ... ok
test_invalid_resample_settings (test_stress.StressTests.test_invalid_resample_settings) ... ok
test_percentile_interpolation_and_undefined (test_stress.StressTests.test_percentile_interpolation_and_undefined) ... ok
test_population_is_reproducible_and_bounded (test_stress.StressTests.test_population_is_reproducible_and_bounded) ... ok
test_review_triggers_are_explicit (test_stress.StressTests.test_review_triggers_are_explicit) ... ok
test_stress_metrics_are_deterministic (test_stress.StressTests.test_stress_metrics_are_deterministic) ... ok
test_auc_perfect_random_ties (test_validate.ModelRiskTests.test_auc_perfect_random_ties) ... ok
test_brier_and_calibration (test_validate.ModelRiskTests.test_brier_and_calibration) ... ok
test_invalid_probabilities (test_validate.ModelRiskTests.test_invalid_probabilities) ... ok
test_psi (test_validate.ModelRiskTests.test_psi) ... ok
test_repeatable_case (test_validate.ModelRiskTests.test_repeatable_case) ... ok
test_threshold_conservation (test_validate.ModelRiskTests.test_threshold_conservation) ... ok

----------------------------------------------------------------------
Ran 24 tests in 0.120s

OK
```
