"""Walk-forward UPI transaction-volume model validation using official NPCI quarterly observations."""
import json
import math
from statistics import mean

SOURCE = "https://www.npci.org.in/uploads/Retail_Payments_Statistics_Sep25_f79e09d07c.pdf"
# UPI volume row, quarterly values (million transactions). Last period sums July–September 2025.
VALUES = [17401.00,19648.83,22444.36,24256.95,27648.39,31106.31,34664.30,37745.70,
          41224.97,44440.35,48797.00,51403.70,54965.89,round(19467.95+20008.31+19633.43,2)]
PERIODS = [f"FY{y}-{y+1:02d} Q{q}" for y in range(22,26) for q in range(1,5)][:len(VALUES)]

def predict_trend(history):
    ys = history[-4:]; xs = range(4); xbar=mean(xs); ybar=mean(ys)
    slope=sum((x-xbar)*(y-ybar) for x,y in zip(xs,ys))/sum((x-xbar)**2 for x in xs)
    return ybar+slope*(4-xbar)

def run():
    rows=[]
    for i in range(4,len(VALUES)):
        past=VALUES[:i]
        rows.append(dict(period=PERIODS[i],actual_million=VALUES[i],
                         naive_million=round(past[-1],2),trend_million=round(predict_trend(past),2)))
    metrics={}
    for model in ("naive","trend"):
        errs=[r[model+"_million"]-r["actual_million"] for r in rows]
        metrics[model]=dict(mae_million=round(mean(map(abs,errs)),2),rmse_million=round(math.sqrt(mean(e*e for e in errs)),2))
    return dict(source=SOURCE,observations=len(VALUES),backtest_quarters=len(rows),
                input_quarters=dict(zip(PERIODS,VALUES)),walk_forward=rows,metrics=metrics,
                scope="Aggregate UPI demand forecasting, not credit/fraud model validation; small historical holdout, no deployment claim.")

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
