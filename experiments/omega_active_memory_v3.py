"""Ω-ACTIVE-MEMORY v3: simultaneous state combinations.
Dependencies: numpy, pandas, scikit-learn.
Synthetic benchmark only; interactions are planted in the data generator.
"""
from itertools import combinations
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

SEED, N, TRAIN = 20261225, 12000, 8000
TASKS = {
 "T1": (np.array([1.2,.1,.1,0.0]), {(0,1):1.8,(1,2):-.2}),
 "T2": (np.array([.1,1.1,.2,.1]), {(1,2):1.7,(0,3):.2}),
 "T3": (np.array([.1,.1,1.0,.2]), {(0,2):-1.6,(2,3):1.4}),
 "T4": (np.array([.2,.1,.1,1.1]), {(0,1):1.2,(1,3):-1.5,(0,3):1.0}),
}
PAIRS=list(combinations(range(4),2))

def features(x, pairwise=True):
    cols=[x[:,i] for i in range(4)]
    if pairwise:
        cols += [x[:,i]*x[:,j] for i,j in PAIRS]
    return np.column_stack(cols)

def main():
    rng=np.random.default_rng(SEED)
    rows=[]
    for task,(main_effects, interactions) in TASKS.items():
        x=rng.integers(0,2,size=(N,4))
        coef=np.r_[main_effects,[interactions.get(p,0.0) for p in PAIRS]]
        z=features(x)@coef-1.0
        prob=1/(1+np.exp(-z))
        y=rng.binomial(1,prob)
        idx=rng.permutation(N); tr,te=idx[:TRAIN],idx[TRAIN:]
        model=LogisticRegression(C=10,max_iter=1000).fit(features(x[tr]),y[tr])
        for size in range(1,5):
            for subset in combinations(range(4),size):
                xm=x[te].copy()
                for j in set(range(4))-set(subset): xm[:,j]=0
                pred=model.predict_proba(features(xm))[:,1]>=.5
                rows.append({"task":task,"combination":"+".join("ABCD"[i] for i in subset),
                             "n_states":size,"accuracy":float(np.mean(pred==y[te]))})
    df=pd.DataFrame(rows)
    print("Mean accuracy by task and number of active states")
    print(df.groupby(["task","n_states"]).accuracy.mean().round(4).to_string())
    print("\nBest and worst combinations per task")
    for task in TASKS:
        s=df[df.task==task].sort_values("accuracy",ascending=False)
        print(task,"BEST",s.iloc[0].combination,round(s.iloc[0].accuracy,4),
              "WORST",s.iloc[-1].combination,round(s.iloc[-1].accuracy,4))
    df.to_csv("omega_active_memory_v3_results.csv",index=False)

if __name__=="__main__": main()
