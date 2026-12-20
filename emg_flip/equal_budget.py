import numpy as np, json, os
from scipy.stats import kendalltau
# Reuse exact computation from emg_flip/code/analyse.py up to acc dict, by exec of its first part
src=open(os.path.expanduser("~/workspace/projects/evolution-rsi/emg_flip/code/analyse.py")).read()
cut=src.index("# summaries")
g={}
exec(src[:cut], g)
acc=g['acc']; STRATS_ALL=g['STRATS']; COST=g['COST']
STRATS=[s for s,c in zip(STRATS_ALL,COST) if c<=2]
dev=list(range(1,9)); test=list(range(9,17))
def mean_acc(users,sessions,strat): return float(np.mean([acc[(p,s,strat)] for p in users for s in sessions]))
dev_best=max(STRATS,key=lambda st:mean_acc(dev,[2,3],st))
eps=[(p,s) for s in (2,3) for p in test]
oracle=float(np.mean([max(acc[(p,s,st)] for st in STRATS) for p,s in eps]))
frozenbest=float(np.mean([acc[(p,s,dev_best)] for p,s in eps]))
rng=np.random.default_rng(0); gaps=[]
for _ in range(2000):
    users=rng.choice(test,size=len(test),replace=True)
    e=[(p,s) for p in users for s in (2,3)]
    gaps.append(np.mean([max(acc[(p,s,st)] for st in STRATS)-acc[(p,s,dev_best)] for p,s in e]))
def thompson(seed):
    r=np.random.default_rng(seed); a=np.ones(len(STRATS)); b=np.ones(len(STRATS)); tot=0
    for p in dev:
        for s in (2,3):
            for i,st in enumerate(STRATS):
                a[i]+=acc[(p,s,st)]*10; b[i]+=(1-acc[(p,s,st)])*10
    for p,s in eps:
        i=int(np.argmax(r.beta(a,b))); rew=acc[(p,s,STRATS[i])]; tot+=rew
        a[i]+=rew*10; b[i]+=(1-rew)*10
    return tot/len(eps)
taus={}
for a_,b_ in [(1,2),(1,3),(2,3)]:
    ts=[kendalltau([acc[(p,a_,st)] for st in STRATS],[acc[(p,b_,st)] for st in STRATS]).statistic for p in range(1,17)]
    taus[f"S{a_}-S{b_}"]=dict(mean=float(np.mean(ts)),median=float(np.median(ts)))
bestdiff=float(np.mean([STRATS[int(np.argmax([acc[(p,2,st)] for st in STRATS]))]!=STRATS[int(np.argmax([acc[(p,3,st)] for st in STRATS]))] for p in range(1,17)]))
# per-episode oracle winner counts test
from collections import Counter
winners=Counter(STRATS[int(np.argmax([acc[(p,s,st)] for st in STRATS]))] for p,s in eps)
out=dict(portfolio=STRATS,dev_best=dev_best,
 dev_mean={st:mean_acc(dev,[2,3],st) for st in STRATS},
 test_mean={st:mean_acc(test,[2,3],st) for st in STRATS},
 oracle=oracle,frozen_best=frozenbest,oracle_gap_pp=(oracle-frozenbest)*100,
 oracle_gap_ci_pp=[float(np.percentile(gaps,2.5)*100),float(np.percentile(gaps,97.5)*100)],
 thompson=float(np.mean([thompson(i) for i in range(50)])),
 taus=taus,best_diff_frac=bestdiff,oracle_winners_test=dict(winners))
json.dump(out,open(os.path.expanduser("~/workspace/proactivity/evolution-emg-equal-budget/summary.json"),"w"),indent=1)
print(json.dumps(out,indent=1))
