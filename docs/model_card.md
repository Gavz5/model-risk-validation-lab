# Model card and independent review checklist

## Intended use
A fictional event-priority score used only to demonstrate model monitoring and independent challenge. It is not a lending, AML adjudication, fraud verdict, or account restriction system.

## Synthetic data-generating process
Two seeded populations contain 2,000 observations each by default. Independent Gaussian fictional amount and velocity signals and a binary route indicator enter a fixed logistic score. In the monitoring population, feature distributions and the true conditional label process change. Binary labels are sampled from the respective synthetic probabilities. No sensitive attributes or personal identifiers are present.

## Validation and escalation
- Evaluate AUC, Brier, expected calibration error, fixed-bin PSI and threshold trade-offs.
- Review how alert volume changes with thresholds; do not optimize a threshold on monitoring outcomes without a separate validation sample.
- Report uncertain metrics as unknown when denominators are zero.
- Discuss population drift, calibration, validity of assumptions, model ownership, change approvals, and operations capacity.
- Reassess with representative real-world data only under authorized privacy and governance controls. Add subgroup assessment, uncertainty analysis, monitoring cadence, monitoring thresholds approved by owners and independent review before real use.

## Evidence
Generated JSON/CSV outputs are reproducible using the stated seed. This is a technical demonstration and does not establish compliance with any law, supervisory guidance or financial institution's policy.
