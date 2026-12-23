"""Synthetic model stress laboratory: distribution shifts and estimation uncertainty."""
import argparse
import csv
import json
import math
from pathlib import Path
from random import Random
from statistics import mean
from validate import auc, brier, calibration, logistic, psi, threshold_metrics

SCENARIOS = (("stable", 0.0), ("mild", 0.35), ("moderate", 0.7), ("severe", 1.0))
# Illustrative internal review triggers; NOT regulatory cutoffs.
GATES = dict(psi_review=0.25, auc_drop_review=0.05,
             brier_increase_review=0.035, review_capacity=0.25)


def population(n, seed, severity=0.0):
    if n < 100 or not 0 <= severity <= 1:
        raise ValueError("n >= 100 and severity between zero and one required")
    rng = Random(seed)
    scores, labels = [], []
    for _ in range(n):
        amount = rng.gauss(.65 * severity, 1)
        velocity = rng.gauss(.45 * severity, 1)
        route = rng.random() < (.12 + .16 * severity)
        score_logit = -1.65 + .85*amount + .65*velocity + .95*route
        changed_logit = score_logit + severity*(.65*(velocity > 1)-.55*amount+.30)
        scores.append(logistic(score_logit))
        labels.append(int(rng.random() < logistic(changed_logit)))
    return scores, labels


def percentile(xs, p):
    if not xs:
        return None
    xs = sorted(xs)
    pos = (len(xs)-1)*p
    lo, hi = math.floor(pos), math.ceil(pos)
    return xs[lo] + (xs[hi]-xs[lo])*(pos-lo)


def interval(values, requested):
    valid = [x for x in values if x is not None]
    return dict(lower=percentile(valid, .025), upper=percentile(valid, .975),
                valid_resamples=len(valid), requested_resamples=requested)


def measures(scores, labels, threshold):
    _, ece = calibration(scores, labels, "scenario")
    return dict(auc=auc(scores,labels), brier=brier(scores,labels), ece=ece,
                review_rate=threshold_metrics(scores,labels,threshold)["review_rate"])


def resample(scores, labels, rng):
    idx = rng.choices(range(len(scores)), k=len(scores))
    return [scores[i] for i in idx], [labels[i] for i in idx]


def differences(reference, current, threshold, repeats, seed):
    """Independent case bootstrap for monitoring minus reference.
    These are descriptive percentile intervals; no dependent event histories are simulated.
    """
    rng = Random(seed)
    results = {"auc_delta": [], "brier_delta": [], "review_rate_delta": []}
    for _ in range(repeats):
        a, ay = resample(*reference, rng)
        b, by = resample(*current, rng)
        au_a, au_b = auc(a, ay), auc(b, by)
        results["auc_delta"].append(None if au_a is None or au_b is None else au_b-au_a)
        results["brier_delta"].append(brier(b,by)-brier(a,ay))
        results["review_rate_delta"].append(
            threshold_metrics(b,by,threshold)["review_rate"]-
            threshold_metrics(a,ay,threshold)["review_rate"])
    return {key:interval(values,repeats) for key,values in results.items()}


def review_triggers(score_psi, delta_auc, delta_brier, review_rate, gates=GATES):
    flags=[]
    if score_psi >= gates["psi_review"]: flags.append("SCORE_DISTRIBUTION_DRIFT")
    if delta_auc is None: flags.append("AUC_UNDEFINED")
    elif delta_auc <= -gates["auc_drop_review"]: flags.append("AUC_DEGRADATION")
    if delta_brier >= gates["brier_increase_review"]: flags.append("BRIER_SCORE_DEGRADATION")
    if review_rate > gates["review_capacity"]: flags.append("REVIEW_CAPACITY_EXCEEDED")
    return flags


def run(n=2000, seed=2026, repeats=250, threshold=.5):
    if repeats < 20 or not 0 <= threshold <= 1:
        raise ValueError("At least 20 resamples and a valid threshold required")
    ref=population(n,seed)
    baseline=measures(*ref,threshold)
    rows=[]
    for i,(name,severity) in enumerate(SCENARIOS,1):
        current=population(n,seed+i,severity)
        m=measures(*current,threshold)
        delta=None if m["auc"] is None or baseline["auc"] is None else m["auc"]-baseline["auc"]
        bdelta=m["brier"]-baseline["brier"]
        p=psi(ref[0],current[0])
        flags=review_triggers(p,delta,bdelta,m["review_rate"])
        rows.append(dict(scenario=name,severity=severity,score_psi=p,
                         **m,auc_delta=delta,brier_delta=bdelta,
                         review_rate_delta=m["review_rate"]-baseline["review_rate"],
                         review_triggers=flags,review_status="REVIEW_REQUIRED" if flags else "NO_DEMO_TRIGGER",
                         intervals=differences(ref,current,threshold,repeats,seed+100+i)))
    return dict(synthetic=True,seed=seed,rows_per_population=n,
                resamples=repeats,threshold=threshold,illustrative_gates=GATES,
                reference=baseline,scenarios=rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n",type=int,default=2000)
    parser.add_argument("--seed",type=int,default=2026)
    parser.add_argument("--resamples",type=int,default=250)
    parser.add_argument("--threshold",type=float,default=.5)
    parser.add_argument("--out",default="output")
    a=parser.parse_args(); output=Path(a.out);output.mkdir(parents=True,exist_ok=True)
    r=run(a.n,a.seed,a.resamples,a.threshold)
    (output/"stress_summary.json").write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    fields=["scenario","severity","score_psi","auc","brier","ece","review_rate","auc_delta",
            "brier_delta","review_rate_delta","review_status","review_triggers"]
    with (output/"stress_scenarios.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for row in r["scenarios"]:
            w.writerow({k:"|".join(row[k]) if k=="review_triggers" else row[k] for k in fields})
    for row in r["scenarios"]:
        print(row["scenario"], "PSI", round(row["score_psi"],3), row["review_status"],
              ", ".join(row["review_triggers"]))


if __name__=="__main__":
    main()
