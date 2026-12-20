import pandas as pd, numpy as np, json, itertools, os
rng_global=np.random.default_rng(0)
BASE="/home/hatch/workspace/projects/evolution-rsi/hybrid_lnp"
df=pd.read_csv(f"{BASE}/data/toehold.csv",low_memory=False,usecols=["source_sequence","on_value","off_value","on_qc","off_qc","switch_sequence"])
df=df[(df.on_qc>=1.1)&(df.off_qc>=1.1)].dropna(subset=["on_value","off_value"]).reset_index(drop=True)
counts=df.source_sequence.value_counts()
ctx=[c for c in sorted(counts[counts>=600].index) if c not in ("smallpox","random_sequences")]
dev,test=ctx[:8],ctx[8:20]
print("dev",dev); print("test",test)
# features 4mer
kmers=[''.join(p) for p in itertools.product("ACGT",repeat=4)]; kidx={k:i for i,k in enumerate(kmers)}
def feats(seqs):
    X=np.zeros((len(seqs),257),dtype=np.float32)
    for i,s in enumerate(seqs):
        for j in range(len(s)-3):
            k=s[j:j+4]
            if k in kidx: X[i,kidx[k]]+=1
        X[i,:256]/=max(1,len(s)-3); X[i,256]=np.mean([c in "GC" for c in s])
    return X
df["tight"]=1-df.off_value
prior=df[df.source_sequence.isin(dev)].sample(n=min(5000,len(df[df.source_sequence.isin(dev)])),random_state=1)
Xp=feats(prior.switch_sequence.values); Yp=prior[["on_value","tight"]].values
Xp_b=np.hstack([Xp,np.ones((len(Xp),1),dtype=np.float32)])
PRIOR_XTX=Xp_b.T@Xp_b; PRIOR_XTY=Xp_b.T@Yp
def fit(X,Y,rng,B=4,lam=10.0):
    # X,Y here are prior+revealed concatenated; use revealed tail beyond len(Xp)
    Xr=X[len(Xp):]; Yr=Y[len(Yp):]
    Xb=np.hstack([Xr,np.ones((len(Xr),1),dtype=np.float32)]) if len(Xr) else np.zeros((0,Xp_b.shape[1]),dtype=np.float32)
    XtX=PRIOR_XTX+(Xb.T@Xb if len(Xr) else 0); XtY=PRIOR_XTY+(Xb.T@Yr if len(Xr) else 0)
    return [np.linalg.solve(XtX+l*np.eye(XtX.shape[0]),XtY) for l in (3,10,30,100)]
def predict(models,X):
    Xb=np.hstack([X,np.ones((len(X),1),dtype=np.float32)])
    P=np.stack([Xb@m for m in models]); return P.mean(0),P.std(0)+1e-6,P
def hv(pts):
    pts=np.array(sorted([p for p in pts if p[0]>0 and p[1]>0],key=lambda x:-x[0]))
    if len(pts)==0: return 0.0
    # pareto max
    keep=[]; best=-1
    for p in pts:
        if p[1]>best: keep.append(p); best=p[1]
    keep=np.array(keep); area=0; prevx=0
    for p in keep[::-1]:
        area+=(p[0]-prevx)*p[1]; prevx=p[0]
    return float(area)
def ehvi(mu,sd,cur,rng,S=32):
    # analytic approx: expected rectangle beyond current front max per objective
    # improvement approx E[max(0,X-a)]*E[max(0,Y-b)] + cross terms simplified
    from math import erf
    a,b=cur.max(0)
    def emax(m,s,t):
        z=(m-t)/s; cdf=0.5*(1+np.vectorize(erf)(z/np.sqrt(2))); pdf=np.exp(-z**2/2)/np.sqrt(2*np.pi)
        return s*pdf+(m-t)*cdf
    return emax(mu[:,0],sd[:,0],a)*np.clip(mu[:,1],0,1)+emax(mu[:,1],sd[:,1],b)*np.clip(mu[:,0],0,1)

ARMS=["greedy","greedy_p","ehvi","qpots","fixed_evolution","frozen","hybrid","hybrid_no_detector","hybrid_no_online","hybrid_no_generator"]
# genome frozen weights (dev-tuned claim avoided: fixed a priori, disclosed)
GENOME=dict(w_mu=1.0,w_sd=0.5,w_nov=0.2,w_red=0.3)
results=[]; ledger=[]
for context in test:
    pool=df[df.source_sequence==context].reset_index(drop=True)
    X=feats(pool.switch_sequence.values); Y=pool[["on_value","tight"]].values
    seq_to_idx={s:i for i,s in enumerate(pool.switch_sequence.values)}
    for seed in range(5):
        rng0=np.random.default_rng(1000+seed)
        init=rng0.choice(len(pool),50,replace=False)
        for arm in ARMS:
            rng=np.random.default_rng(hash((context,seed,arm))%2**32)
            revealed=list(init); remaining=[i for i in range(len(pool)) if i not in set(init)]
            online_w=0.5; detector_fired=False; gen_waste=0; checkpoints={}
            while len(revealed)<300:
                batch=min(50,300-len(revealed))
                Xr=np.vstack([Xp,X[revealed]]); Yr=np.vstack([Yp,Y[revealed]])
                models=fit(Xr,Yr,rng)
                mu,sd,P=predict(models,X[remaining])
                rem=np.array(remaining)
                # novelty: distance to revealed centroid
                cent=X[revealed].mean(0); nov=np.linalg.norm(X[remaining]-cent,axis=1); nov=(nov-nov.mean())/(nov.std()+1e-9)
                if arm=="greedy": score=mu.sum(1)
                elif arm=="greedy_p":
                    from math import erf
                    # P(on>.5 & tight>.5) approx independent normal via cdf approx logistic
                    def cdf(z): return 1/(1+np.exp(-1.702*z))
                    score=cdf((mu[:,0]-0.5)/sd[:,0])*cdf((mu[:,1]-0.5)/sd[:,1])
                elif arm=="ehvi": score=ehvi(mu,sd,Y[revealed],rng)
                elif arm in ("qpots","frozen","hybrid","hybrid_no_detector","hybrid_no_online","hybrid_no_generator","fixed_evolution"):
                    # Thompson sample
                    samp=P[rng.integers(0,len(P))]
                    if arm=="qpots": score=samp.sum(1)
                    elif arm=="fixed_evolution":
                        # inheritance: similarity to top revealed
                        top=np.array(revealed)[np.argsort(-Y[revealed].sum(1))[:20]]
                        sim=X[remaining]@X[top].mean(0); score=samp.sum(1)+0.5*(sim-sim.mean())/(sim.std()+1e-9)
                    else:
                        w_tight=online_w if arm=="hybrid" else 0.5
                        score=GENOME["w_mu"]*((1-w_tight)*samp[:,0]+w_tight*samp[:,1])*2+GENOME["w_sd"]*sd.sum(1)+GENOME["w_nov"]*nov
                # hybrid generator: 10% batch mutations exact-match
                chosen=[]
                if arm in ("hybrid","hybrid_no_detector","hybrid_no_online") :
                    n_gen=5
                    top=np.array(revealed)[np.argsort(-Y[revealed].sum(1))[:20]]
                    for _ in range(n_gen):
                        s=list(pool.switch_sequence.values[rng.choice(top)])
                        for _ in range(rng.integers(1,4)):
                            pos=rng.integers(0,len(s)); s[pos]=rng.choice(list("ACGT"))
                        mut=''.join(s)
                        if mut in seq_to_idx and seq_to_idx[mut] in remaining:
                            chosen.append(seq_to_idx[mut]); remaining.remove(seq_to_idx[mut])
                        else:
                            gen_waste+=1; chosen.append(-1)  # charged, no label
                    batch-=n_gen
                order=np.argsort(-score)
                # redundancy greedy batch for frozen/hybrid
                sel=[]
                for o in order:
                    if rem[o] not in remaining: continue
                    if arm.startswith(("frozen","hybrid")) and sel:
                        sim=max(float(X[rem[o]]@X[s]) for s in sel)
                        if sim>0.02 and len(sel)<batch-5: continue
                    sel.append(int(rem[o]))
                    if len(sel)>=batch: break
                if len(sel)<batch:
                    for o in order:
                        if int(rem[o]) in remaining and int(rem[o]) not in sel:
                            sel.append(int(rem[o]))
                            if len(sel)>=batch: break
                for s in sel: remaining.remove(s)
                revealed.extend([c for c in chosen if c>=0]+sel)
                for cp in (100,200):
                    if len(revealed)>=cp and cp not in checkpoints: checkpoints[cp]=hv(Y[revealed[:cp]])
                # detector + online after first batch
                if arm=="hybrid" and len(revealed)<=100:
                    mu_init,_ ,_=predict(models,X[init])
                    cal=np.mean(np.abs(mu_init-Y[init]))
                    if cal>0.18:
                        detector_fired=True
                        # adapt tightness weight toward objective with lower revealed mean, shrinkage
                        gap=Y[revealed][:,0].mean()-Y[revealed][:,1].mean()
                        online_w=float(np.clip(0.5+0.5*gap,0.2,0.8))
                if arm=="hybrid_no_detector":
                    gap=Y[revealed][:,0].mean()-Y[revealed][:,1].mean()
                    online_w=float(np.clip(0.5+0.5*gap,0.2,0.8)); detector_fired=True
            h=hv(Y[revealed]); checkpoints[300]=h
            results.append(dict(context=context,seed=seed,arm=arm,hv=h,mean_on=float(Y[revealed][:,0].mean()),mean_tight=float(Y[revealed][:,1].mean()),detector=bool(detector_fired),gen_waste=int(gen_waste),n=len(revealed),hv100=checkpoints.get(100),hv200=checkpoints.get(200)))
            print(context,seed,arm,round(h,4),detector_fired,gen_waste)
res=pd.DataFrame(results); res.to_csv(f"{BASE}/results/h1_results.csv",index=False)
summ=res.groupby("arm").hv.agg(["mean","std","count"]).sort_values("mean",ascending=False)
print(summ)
# paired vs frozen/best baseline
piv=res.pivot_table(index=["context","seed"],columns="arm",values="hv")
def paired(a,b):
    d=(piv[a]-piv[b]).dropna(); rng=np.random.default_rng(0)
    boots=[rng.choice(d,len(d),replace=True).mean() for _ in range(2000)]
    return dict(diff=float(d.mean()),ci=[float(np.percentile(boots,2.5)),float(np.percentile(boots,97.5))],win_frac=float((d>0).mean()))
out=dict(dev=dev,test=test,summary=summ.reset_index().to_dict("records"),
 hybrid_vs_frozen=paired("hybrid","frozen"),
 hybrid_vs_best_baseline={b:paired("hybrid",b) for b in ["greedy","greedy_p","ehvi","qpots","fixed_evolution"]},
 hybrid_vs_no_online=paired("hybrid","hybrid_no_online"),
 detector_rate=float(res[res.arm=="hybrid"].detector.mean()))
json.dump(out,open(f"{BASE}/results/h1_summary.json","w"),indent=2)
print(json.dumps(out,indent=2))
