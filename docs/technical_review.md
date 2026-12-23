# Technical review — 24 December 2026

### Forecast challenge

The frozen historical sample has 14 quarterly volumes (millions); four initial observations and ten retrospective one-quarter-ahead forecasts. Each forecast uses only observations before the target period. The trend is ordinary least squares on the most recent four quarters, not a fitted credit or fraud model.

| Comparator | MAE (million) | Trend wins / losses / ties |
|---|---:|---:|
| Last quarter (persistence) | 3,485.27 | 10 / 0 / 0 |
| Last observed increment | 731.21 | 7 / 3 / 0 |
| Historical average increment | 720.32 | 6 / 4 / 0 |
| Same quarter last year | 13,052.51 | 10 / 0 / 0 |
| Four-quarter trend | 615.87 | — |

Trend RMSE: 729.85 million. Improvement over the last-increment benchmark is 15.77% in MAE; over average increment, 14.50%. It **lost** against last-increment in FY23–24 Q2, FY23–24 Q3 and FY25–26 Q2. Inspect each forecast, error, winner, signed error and worst error in [public_results.json](../public_results.json). All wins use absolute error, not statistical significance.

The original source is a frozen September 2025 sample. Its original report could not be reopened during this review. The [July 2025 release](https://www.npci.org.in/uploads/Retail_Payments_Statistics_July25_a2a68deb79.pdf) corroborates the first 13 quarters and the [March 2026 release](https://www.npci.org.in/uploads/RETAIL_PAYMENTS_STATISTICS_06_03_26_906aaea80b.pdf) corroborates the last quarter total. Later historical entries differ or are incomplete; no silent data substitution. This is a retrospective backtest, not a true point-in-time data-vintage validation.

### Adversarial checks

Prefix-invariance checks rule out future observations in the forecast implementation; directly recomputed trend coefficients and absolute errors cross-check output (tolerance of 0.01 million for floating-point midpoint rounding). Synthetic flat, abrupt slowdown, seasonal and declining series expose failure modes. In abrupt slowdown the trend lost 3 of 4 times to persistence and had 150% greater MAE; no universally optimal model. PSI now rejects non-finite smoothing parameters; tied/single-class AUC and undefined threshold metrics tested.

### Boundaries

Ten forecasts are insufficient to claim statistical superiority or estimate reliable prediction intervals. Benchmarks were added after the initial study; a new genuinely unseen holdout, real-time snapshots, additional seasonal/regime tests and independent review are needed before deployment. The separate synthetic classification experiment does not validate actual financial crime or lending decisions.

### Reproduce and verify

Run `python public_study.py` to reproduce the published JSON and `python -m unittest discover -v` to execute the full suite (20 local tests passed during this review). Before publishing a new result, regenerate the JSON, run the tests, compare against source values, report all relevant benchmarks and failures, and document any data or scope changes. Tests are finite checks, not independent production certification.
