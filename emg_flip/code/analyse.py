import numpy as np, json, itertools, os
from scipy.stats import kendalltau
rng=np.random.default_rng(0)
d=np.load(os.path.expanduser("~/workspace/projects/evolution-rsi/emg_flip/data/features.npz"))
X,meta=d['X'],d['meta']  # meta s,p,g,t ; X trial,12,84 (mav28,rms28,wl28)
# flatten windows
Xw=X.reshape(-1,84); mw=np.repeat(meta,12,axis=0)
def get(s,p,trials):
    m=(mw[:,0]==s)&(mw[:,1]==p)&np.isin(mw[:,3],trials)
    return Xw[m],mw[m,2]-1
def lda_fit(X,y,shrink=0.1):
    classes=np.unique(y); mu=X.mean(0); sd=X.std(0)+1e-6
    Z=(X-mu)/sd; means=np.stack([Z[y==c].mean(0) for c in classes])
    Zc=Z-means[np.searchsorted(classes,y)]
    cov=(Zc.T@Zc)/len(Z); cov=(1-shrink)*cov+shrink*np.eye(X.shape[1])*np.trace(cov)/X.shape[1]
    W=np.linalg.solve(cov+1e-4*np.eye(X.shape[1]),means.T)
    b=-0.5*np.sum(means@W,axis=1)
    return dict(mu=mu,sd=sd,W=W,b=b,classes=classes)
def lda_pred(m,X): return m['classes'][np.argmax(((X-m['mu'])/m['sd'])@m['W']+m['b'],axis=1)]
def nc_fit(X,y):
    mu,sd=X.mean(0),X.std(0)+1e-6; Z=(X-mu)/sd
    return dict(mu=mu,sd=sd,cent=np.stack([Z[y==c].mean(0) for c in range(17)]))
def nc_pred(m,X):
    Z=(X-m['mu'])/m['sd']; return np.argmin(((Z[:,None,:]-m['cent'][None])**2).sum(2),axis=1)
FORE=list(range(16))+list(range(28,44))+list(range(56,72))
WRIST=list(range(16,28))+list(range(44,56))+list(range(72,84))
STRATS=['frozen_lda','recal2','recal5','pooled_recal2','forearm_recal2','wrist_recal2','znorm_frozen','nc_recal2']
COST=[0,2,5,2,2,2,0,2]
acc={}  # (p,s,strat)
drift={}
for p in range(1,17):
    X1,y1=get(1,p,[1,2,3,4,5]); frozen=lda_fit(X1,y1)
    for s in (1,2,3):
        Xt,yt=get(s,p,[6,7]); Xc2,yc2=get(s,p,[1,2]); Xc5,yc5=get(s,p,[1,2,3,4,5])
        drift[(p,s)]=float(np.linalg.norm(Xc2.mean(0)-X1.mean(0))/np.sqrt(84))
        preds={}
        preds['frozen_lda']=lda_pred(frozen,Xt)
        preds['recal2']=lda_pred(lda_fit(Xc2,yc2),Xt)
        preds['recal5']=lda_pred(lda_fit(Xc5,yc5),Xt)
        preds['pooled_recal2']=lda_pred(lda_fit(np.vstack([X1,Xc2]),np.concatenate([y1,yc2])),Xt)
        preds['forearm_recal2']=lda_pred(lda_fit(Xc2[:,FORE],yc2),Xt[:,FORE])
        preds['wrist_recal2']=lda_pred(lda_fit(Xc2[:,WRIST],yc2),Xt[:,WRIST])
        # znorm: renormalise test by calibration-session mean/sd relative to S1
        Xa=(Xt-Xc2.mean(0))/(Xc2.std(0)+1e-6)*(X1.std(0)+1e-6)+X1.mean(0)
        preds['znorm_frozen']=lda_pred(frozen,Xa)
        preds['nc_recal2']=nc_pred(nc_fit(Xc2,yc2),Xt)
        for k,v in preds.items(): acc[(p,s,k)]=float((v==yt).mean())
# summaries
def mean_acc(users,sessions,strat): return float(np.mean([acc[(p,s,strat)] for p in users for s in sessions]))
dev=list(range(1,9)); test=list(range(9,17))
table={st:{f"S{s}":mean_acc(range(1,17),[s],st) for s in (1,2,3)} for st in STRATS}
dev_best=max(STRATS,key=lambda st:mean_acc(dev,[2,3],st))
# ranking flips
taus={}; bestdiff=[]
for a,b in [(1,2),(1,3),(2,3)]:
    ts=[]
    for p in range(1,17):
        va=[acc[(p,a,st)] for st in STRATS]; vb=[acc[(p,b,st)] for st in STRATS]
        ts.append(kendalltau(va,vb).statistic)
    taus[f"S{a}-S{b}"]=dict(mean=float(np.mean(ts)),median=float(np.median(ts)))
for p in range(1,17):
    b2=STRATS[int(np.argmax([acc[(p,2,st)] for st in STRATS]))]
    b3=STRATS[int(np.argmax([acc[(p,3,st)] for st in STRATS]))]
    bestdiff.append(b2!=b3)
# oracle gap test episodes
eps=[(p,s) for s in (2,3) for p in test]
oracle=np.mean([max(acc[(p,s,st)] for st in STRATS) for p,s in eps])
frozenbest=np.mean([acc[(p,s,dev_best)] for p,s in eps])
# meta arms sequential episodes
def thompson(seed):
    r=np.random.default_rng(seed); a=np.ones(len(STRATS)); b=np.ones(len(STRATS)); tot=0
    # prior from dev episodes
    for p in dev:
        for s in (2,3):
            for i,st in enumerate(STRATS):
                a[i]+=acc[(p,s,st)]*10; b[i]+=(1-acc[(p,s,st)])*10
    for p,s in eps:
        i=int(np.argmax(r.beta(a,b))); rew=acc[(p,s,STRATS[i])]; tot+=rew
        a[i]+=rew*10; b[i]+=(1-rew)*10
    return tot/len(eps)
thom=float(np.mean([thompson(i) for i in range(50)]))
dev_drift_med=float(np.median([drift[(p,s)] for p in dev for s in (2,3)]))
online=float(np.mean([acc[(p,s,'recal2' if drift[(p,s)]>dev_drift_med else 'frozen_lda')] for p,s in eps]))
# interaction permutation: strategy x session (S2 vs S3) diff-of-diffs variance
def interaction_stat(A):
    # A[p,s,st]
    m=A.mean(0); return float(((m-m.mean(0)-m.mean(1)[:,None]+m.mean())**2).sum())
A=np.array([[[acc[(p,s,st)] for st in STRATS] for s in (2,3)] for p in range(1,17)])
obs=interaction_stat(A); cnt=0
for _ in range(2000):
    B=A.copy()
    for p in range(16):
        if rng.random()<0.5: B[p]=B[p,::-1]
    cnt+=interaction_stat(B)>=obs
perm_p=(cnt+1)/2001
# cluster bootstrap oracle-frozen gap and thompson approx (episode resample by user)
gaps=[]
for _ in range(2000):
    users=rng.choice(test,size=len(test),replace=True)
    e=[(p,s) for p in users for s in (2,3)]
    gaps.append(np.mean([max(acc[(p,s,st)] for st in STRATS)-acc[(p,s,dev_best)] for p,s in e]))
out=dict(table=table,dev_best=dev_best,taus=taus,best_diff_frac=float(np.mean(bestdiff)),
 oracle=float(oracle),frozen_best=float(frozenbest),oracle_gap_pp=float((oracle-frozenbest)*100),
 oracle_gap_ci_pp=[float(np.percentile(gaps,2.5)*100),float(np.percentile(gaps,97.5)*100)],
 thompson=thom,online_drift=online,interaction_perm_p=float(perm_p),
 drift={f"S{s}":float(np.mean([drift[(p,s)] for p in range(1,17)])) for s in (1,2,3)},
 cost_adj={st:mean_acc(test,[2,3],st)-0.01*COST[i] for i,st in enumerate(STRATS)},
 test_mean={st:mean_acc(test,[2,3],st) for st in STRATS},
 dev_mean={st:mean_acc(dev,[2,3],st) for st in STRATS})
os.makedirs(os.path.expanduser("~/workspace/projects/evolution-rsi/emg_flip/results"),exist_ok=True)
json.dump(out,open(os.path.expanduser("~/workspace/projects/evolution-rsi/emg_flip/results/summary.json"),"w"),indent=1)
# figure
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(13,4))
for st in STRATS: ax[0].plot([1,2,3],[table[st][f"S{s}"]*100 for s in (1,2,3)],marker='o',label=st)
ax[0].set_xlabel('session (day 1/8/29)'); ax[0].set_ylabel('accuracy %'); ax[0].set_title('Strategy accuracy by session'); ax[0].legend(fontsize=6)
ax[1].bar(list(taus),[taus[k]['mean'] for k in taus]); ax[1].axhline(0.6,color='r',ls='--'); ax[1].axhline(0.8,color='g',ls='--')
ax[1].set_ylabel('mean Kendall tau'); ax[1].set_title('Ranking stability')
arms=['frozen_best','thompson','online_drift','oracle']; vals=[frozenbest,thom,online,oracle]
ax[2].bar(arms,[v*100 for v in vals]); ax[2].set_ylabel('test accuracy %'); ax[2].set_title('Meta arms (test users)')
plt.tight_layout(); plt.savefig(os.path.expanduser("~/workspace/projects/evolution-rsi/emg_flip/results/emg_flip_figure.png"),dpi=160)
print(json.dumps(out,indent=1))
