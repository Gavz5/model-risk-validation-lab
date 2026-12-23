"""Independent risk model metrics on seeded fictional populations."""
import argparse
import csv
import json
import math
from pathlib import Path
from random import Random
from statistics import mean

BINS=10
THRESHOLDS=(.20,.30,.40,.50,.60,.70,.80)


def logistic(x):
    return 1/(1+math.exp(-x))


def make_population(n,seed,shifted=False):
    rng=Random(seed)
    scores=[];labels=[]
    for _ in range(n):
        amount_signal=rng.gauss(.65 if shifted else 0,1)
        velocity_signal=rng.gauss(.45 if shifted else 0,1)
        unusual_route=rng.random()<(.28 if shifted else .12)
        fixed_score=logistic(-1.65+.85*amount_signal+.65*velocity_signal+.95*unusual_route)
        # The shifted environment has an omitted nonlinear interaction.
        logit=(-1.65+.85*amount_signal+.65*velocity_signal+.95*unusual_route)
        if shifted:
            logit+=.65*(velocity_signal>1)-.55*amount_signal+.30
        actual_probability=logistic(logit)
        scores.append(fixed_score);labels.append(int(rng.random()<actual_probability))
    return scores,labels


def check(scores,labels):
    if len(scores)!=len(labels) or not scores:
        raise ValueError("Scores and labels must be nonempty and aligned")
    if any(not math.isfinite(x) or not 0<=x<=1 for x in scores) or any(y not in (0,1) for y in labels):
        raise ValueError("Scores must be finite probabilities; labels must be binary")


def auc(scores,labels):
    check(scores,labels)
    n1=sum(labels);n0=len(labels)-n1
    if not n1 or not n0: return None
    ordered=sorted(zip(scores,labels))
    rank_sum=0.0;i=0
    while i<len(ordered):
        j=i+1
        while j<len(ordered) and ordered[j][0]==ordered[i][0]: j+=1
        average_rank=(i+1+j)/2
        rank_sum+=sum(y for _,y in ordered[i:j])*average_rank;i=j
    return (rank_sum-n1*(n1+1)/2)/(n1*n0)


def brier(scores,labels):
    check(scores,labels)
    return mean((s-y)**2 for s,y in zip(scores,labels))


def bucket(x):
    if not math.isfinite(x) or not 0<=x<=1: raise ValueError("Score out of range")
    return min(int(x*BINS),BINS-1)


def hist(scores):
    counts=[0]*BINS
    for x in scores: counts[bucket(x)]+=1
    return counts


def psi(ref,current,epsilon=.5):
    if not ref or not current or not math.isfinite(epsilon) or epsilon<=0: raise ValueError("Nonempty samples and positive smoothing required")
    r,c=hist(ref),hist(current)
    rp=[(x+epsilon)/(len(ref)+epsilon*BINS) for x in r]
    cp=[(x+epsilon)/(len(current)+epsilon*BINS) for x in c]
    return sum((y-x)*math.log(y/x) for x,y in zip(rp,cp))


def threshold_metrics(scores,labels,threshold):
    check(scores,labels)
    if not 0<=threshold<=1: raise ValueError("Threshold must lie in [0,1]")
    tp=fp=tn=fn=0
    for score,label in zip(scores,labels):
        if score>=threshold:
            if label: tp+=1
            else: fp+=1
        elif label: fn+=1
        else: tn+=1
    safe=lambda a,b: a/b if b else None
    return dict(threshold=threshold,tp=tp,fp=fp,tn=tn,fn=fn,precision=safe(tp,tp+fp),
                recall=safe(tp,tp+fn),false_positive_rate=safe(fp,fp+tn),review_rate=safe(tp+fp,len(scores)))


def calibration(scores,labels,population):
    check(scores,labels)
    groups=[[] for _ in range(BINS)]
    for s,y in zip(scores,labels): groups[bucket(s)].append((s,y))
    rows=[]
    for i,g in enumerate(groups):
        rows.append(dict(population=population,bin_lower=i/BINS,bin_upper=(i+1)/BINS,count=len(g),
            mean_score=mean(x for x,_ in g) if g else None,observed_rate=mean(y for _,y in g) if g else None))
    ece=sum(r["count"]*abs(r["mean_score"]-r["observed_rate"]) for r in rows if r["count"])/len(scores)
    return rows,ece


def run(n=2000,seed=2026):
    if n<100: raise ValueError("At least 100 observations required for this demo")
    ref,ref_y=make_population(n,seed)
    obs,obs_y=make_population(n,seed+1,True)
    summary=dict(seed=seed,rows_per_population=n,score_psi=psi(ref,obs),synthetic=True,selected_threshold=.5)
    sensitivity=[];calibration_rows=[]
    for name,s,y in (("reference",ref,ref_y),("monitoring",obs,obs_y)):
        bins,ece=calibration(s,y,name);calibration_rows.extend(bins)
        summary[name]=dict(rows=len(s),positive_rate=mean(y),auc=auc(s,y),brier=brier(s,y),ece=ece,
                           at_threshold=threshold_metrics(s,y,.5))
        sensitivity.extend(dict(population=name,**threshold_metrics(s,y,t)) for t in THRESHOLDS)
    distribution=[dict(bin_lower=i/BINS,bin_upper=(i+1)/BINS,reference=r,monitoring=c) for i,(r,c) in enumerate(zip(hist(ref),hist(obs)))]
    return summary,sensitivity,calibration_rows,distribution


def write_csv(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n",type=int,default=2000);p.add_argument("--seed",type=int,default=2026);p.add_argument("--out",default="output")
    a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    summary,sensitivity,cal,dist=run(a.n,a.seed)
    (out/"validation_summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False),encoding="utf-8")
    write_csv(out/"threshold_sensitivity.csv",sensitivity);write_csv(out/"calibration.csv",cal);write_csv(out/"score_distribution.csv",dist)
    print(json.dumps(summary,indent=2,allow_nan=False))


if __name__=="__main__": main()
