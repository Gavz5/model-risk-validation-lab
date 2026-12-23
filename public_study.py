"""Retrospective walk-forward UPI volume forecasts; compare multiple benchmarks."""
import json
import math
from statistics import mean

SOURCE = "https://www.npci.org.in/uploads/Retail_Payments_Statistics_Sep25_f79e09d07c.pdf"
JULY_SOURCE = "https://www.npci.org.in/uploads/Retail_Payments_Statistics_July25_a2a68deb79.pdf"
MARCH_SOURCE = "https://www.npci.org.in/uploads/RETAIL_PAYMENTS_STATISTICS_06_03_26_906aaea80b.pdf"
# Frozen original sample (million transactions); do not silently replace historical
# figures with later editions. July 2025 table corroborates the first 13 quarters.
VALUES = [17401.00,19648.83,22444.36,24256.95,27648.39,31106.31,34664.30,37745.70,
          41224.97,44440.35,48797.00,51403.70,54965.89,round(19467.95+20008.31+19633.43,2)]
PERIODS = [f"FY{y}-{y+1:02d} Q{q}" for y in range(22,26) for q in range(1,5)][:len(VALUES)]
BENCHMARKS = ("naive", "last_increment", "seasonal_naive", "mean_increment")


def predict_trend(history):
    if len(history) < 4:
        raise ValueError("Four historical observations required")
    ys = history[-4:]; xs = range(4); xbar=mean(xs); ybar=mean(ys)
    slope=sum((x-xbar)*(y-ybar) for x,y in zip(xs,ys))/sum((x-xbar)**2 for x in xs)
    return ybar+slope*(4-xbar)


def forecasts(history):
    if len(history) < 4:
        raise ValueError("Four historical observations required")
    return {"naive":history[-1], "trend":predict_trend(history),
            "last_increment":2*history[-1]-history[-2],
            "seasonal_naive":history[-4],
            "mean_increment":history[-1]+(history[-1]-history[0])/(len(history)-1)}


def evaluate(values, periods):
    if len(values) != len(periods) or len(values) < 5 or len(set(periods)) != len(periods):
        raise ValueError("Aligned unique periods and at least five observations required")
    if any(not math.isfinite(x) or x < 0 for x in values):
        raise ValueError("Volumes must be finite and nonnegative")
    rows=[]
    for i in range(4,len(values)):
        predictions={k:round(v,2) for k,v in forecasts(values[:i]).items()}
        actual=values[i]
        errors={k:round(abs(v-actual),2) for k,v in predictions.items()}
        best=min(errors.values())
        outcomes={k:("win" if errors["trend"] < errors[k] else
                     "loss" if errors["trend"] > errors[k] else "tie") for k in BENCHMARKS}
        rows.append(dict(period=periods[i],actual_million=actual,
                         **{k+"_million":v for k,v in predictions.items()},
                         absolute_error_million=errors,trend_vs_benchmark=outcomes,
                         best_by_absolute_error=[k for k,v in errors.items() if v==best]))
    metrics={}
    for model in forecasts(values[:4]):
        errs=[r[model+"_million"]-r["actual_million"] for r in rows]
        metrics[model]=dict(mae_million=round(mean(map(abs,errs)),2),
            rmse_million=round(math.sqrt(mean(e*e for e in errs)),2),
            mean_signed_error_million=round(mean(errs),2),
            max_absolute_error_million=round(max(map(abs,errs)),2))
    comparison={}
    for model in BENCHMARKS:
        outcomes={x:[r["period"] for r in rows if r["trend_vs_benchmark"][model]==x]
                  for x in ("win","loss","tie")}
        baseline=metrics[model]["mae_million"]
        comparison[model]=dict(wins=len(outcomes["win"]),losses=len(outcomes["loss"]),
            ties=len(outcomes["tie"]),loss_periods=outcomes["loss"],tie_periods=outcomes["tie"],
            trend_mae_reduction_pct=round(100*(baseline-metrics["trend"]["mae_million"])/baseline,2) if baseline else None)
    return dict(walk_forward=rows,metrics=metrics,trend_comparison=comparison)


def run():
    # Stress cases deliberately synthetic; not additional UPI data or a probability estimate.
    stress_series={"flat":[100]*8,"abrupt_slowdown":[100,120,140,160,180,180,180,180],
                   "seasonal":[100,160,100,60,100,160,100,60],
                   "declining":[200,190,180,170,160,150,140,130]}
    stress={}
    for name,values in stress_series.items():
        v=evaluate(values,[f"Q{i+1}" for i in range(len(values))])
        stress[name]={"synthetic_values":values,"metrics":v["metrics"],"trend_comparison":v["trend_comparison"]}
    return dict(source=SOURCE,observations=len(VALUES),backtest_quarters=len(VALUES)-4,
        input_quarters=dict(zip(PERIODS,VALUES)),**evaluate(VALUES,PERIODS),synthetic_stress=stress,
        source_check={"original_source_reopened":False,"first_13_corroborated_by":JULY_SOURCE,
            "last_quarter_total_corroborated_by":MARCH_SOURCE,
            "note":"Later published table contains differing or incomplete historic entries; no silent replacement. Frozen original sample retained. Not a real-time vintage backtest."},
        scope="Aggregate UPI demand forecasting, not credit/fraud model validation; small historical holdout, no deployment claim. No forecast uncertainty calibrated on 10 observations.")


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
