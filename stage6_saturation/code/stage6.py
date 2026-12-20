import pandas as pd, numpy as np, json, os, sys, itertools
from math import erf, sqrt
rng_global=np.random.default_rng(0)
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=pd.read_csv(f'{BASE}/data/Kircher_GRCh38_ALL.tsv',sep='\t',dtype={'Chromosome':str})
d=d[d.Alt!='-'].copy()
parents=json.load(open(f'{BASE}/data/parents_from_ref.json'))
GROUPS={'LDLR.2':'LDLR','SORT1-flip':'SORT1','SORT1.2':'SORT1','PKLR-24h':'PKLR','PKLR-48h':'PKLR',
 'TERT-GAa':'TERT','TERT-GBM':'TERT','TERT-GSc':'TERT','TERT-HEK':'TERT','ZRSh-13h2':'ZRSh','ZRSh-13':'ZRSh'}
base=lambda e:GROUPS.get(e,e)
VALID=['ZRSh-13h2','GP1BA','UC88','LDLR.2','TERT-GAa','PKLR-48h']
ELEMENTS=sorted(d.Element.unique()); TEST=[e for e in ELEMENTS if e not in VALID]
BASES='ACGT'; HIT=0.30; BUDGET=200; INIT=20; BATCH=10

# candidate universe per element: all single mutants (pos_idx, alt)
def universe(e):
    seq=parents[e]['seq']; out=[]
    for i,r in enumerate(seq):
        for a in BASES:
            if a!=r: out.append((i,a))
    return out
UNI={e:universe(e) for e in ELEMENTS}
LABELS={}
for e,g in d.groupby('Element'):
    pos_index={p:i for i,p in enumerate(parents[e]['positions'])}
    LABELS[e]={(pos_index[int(r.Position)],r.Alt):float(r.Value) for r in g.itertuples() if int(r.Position) in pos_index}

# features
KMERS=[''.join(p) for p in itertools.product(BASES,repeat=3)]; KIDX={k:i for i,k in enumerate(KMERS)}
def feats(e,cands):
    seq=parents[e]['seq']; L=len(seq); X=np.zeros((len(cands),64+12+3))
    for n,(i,a) in enumerate(cands):
        lo,hi=max(0,i-7),min(L,i+8); w=list(seq[lo:hi]); wi=i-lo
        for s in range(len(w)-2):
            X[n,KIDX[''.join(w[s:s+3])]]-=1
        w2=w.copy(); w2[wi]=a
        for s in range(len(w2)-2):
            X[n,KIDX[''.join(w2[s:s+3])]]+=1
        X[n,64+BASES.index(seq[i])*3+ [b for b in BASES if b!=seq[i]].index(a)]=1
        X[n,76]=np.mean([c in 'GC' for c in seq[lo:hi]]); X[n,77]=i/L; X[n,78]=1.0
    return X
FEAT={e:feats(e,UNI[e]) for e in ELEMENTS}
Y={e:np.array([LABELS[e].get(c,np.nan) for c in UNI[e]]) for e in ELEMENTS}
MEAS={e:~np.isnan(Y[e]) for e in ELEMENTS}

# prior ridge sufficient stats per base group (exclude group)
PRIOR={}
for e in ELEMENTS:
    Xs=[];ys=[]
    for e2 in ELEMENTS:
        if base(e2)==base(e): continue
        m=MEAS[e2]; Xs.append(FEAT[e2][m]); ys.append(Y[e2][m])
    X=np.vstack(Xs); y=np.concatenate(ys)
    PRIOR[e]=(X.T@X, X.T@y, len(y))
    # sigma from prior fit residuals approx via subsample
    w=np.linalg.solve(PRIOR[e][0]+10*np.eye(X.shape[1]),PRIOR[e][1])
    idx=np.random.default_rng(1).choice(len(y),20000,replace=False)
    PRIOR[e]+=(float(np.std(y[idx]-X[idx]@w)),)
    print('prior',e,'n',len(y),'sigma',round(PRIOR[e][3],3),flush=True)

def phi(z): return 0.5*(1+np.vectorize(erf)(z/sqrt(2)))

def run_campaign(e,arm,seed,mix=None):
    rng=np.random.default_rng(hash((e,seed))%2**32)
    cands=UNI[e]; X=FEAT[e]; y=Y[e]; meas=MEAS[e]; sigma=PRIOR[e][3]
    measured_idx=np.where(meas)[0]
    init=rng.choice(measured_idx,INIT,replace=False)
    queried=list(init); qset=set(queried); ledger=[]
    for qi in init: ledger.append(dict(element=e,arm=arm,seed=seed,idx=int(qi),pos=int(cands[qi][0]),alt=cands[qi][1],value=float(y[qi]),hit=int(y[qi]>=HIT),operator='init',generated=0,measured=1))
    # thompson state: 5 genes fixed: prior_strength=20, incumbent_bonus via mix0, reward=hit, decay=1.0, floor via mix
    mix0=np.array(mix if mix is not None else [0.6,0.2,0.1,0.05,0.05],dtype=float)
    alpha=1+20*mix0; beta=1+20*(1-mix0)*0.2
    op_counts=np.zeros(5); op_hits=np.zeros(5); gen_total=0; gen_meas=0
    while len(queried)<BUDGET:
        rev=np.array([q for q in queried if meas[q]])
        XtX,Xty,_,_=PRIOR[e]
        Xr=X[rev]; yr=y[rev]
        w=np.linalg.solve(XtX+20*(Xr.T@Xr)+10*np.eye(X.shape[1]),Xty+20*(Xr.T@yr))
        mu=X@w; p_hit=1-phi((HIT-mu)/sigma)
        avail=np.array([i for i in range(len(cands)) if i not in qset])
        avail_meas=avail[meas[avail]]
        rev_hits=[q for q in rev if y[q]>=HIT]
        top_rev=rev[np.argsort(-y[rev])[:10]]
        def op_pick(op):
            av=[i for i in avail if i not in qset]
            if op==0: pool=np.array(av)
            elif op==1:
                centers=[cands[q][0] for q in (rev_hits or list(top_rev))]
                pool=np.array([i for i in av if any(abs(cands[i][0]-c)<=15 for c in centers)]) if centers else av
            elif op==2:
                poss={cands[q][0] for q in top_rev}
                pool=np.array([i for i in av if cands[i][0] in poss])
            elif op==3:
                qc=np.zeros(len(parents[e]['seq']))
                for q in queried: qc[cands[q][0]]+=1
                wins=[(qc[i:i+50].sum(),i) for i in range(0,len(qc)-49,25)]
                lo=min(wins)[1]
                pool=np.array([i for i in av if lo<=cands[i][0]<lo+50])
            else:
                return int(rng.choice(av))
            if len(pool)==0: pool=np.array(av)
            return int(pool[np.argmax(p_hit[pool]+rng.normal(0,1e-9,len(pool)))])
        batch=[]
        for _ in range(min(BATCH,BUDGET-len(queried))):
            op_name=arm; generated=0
            if arm=='random_pool': qi=int(rng.choice([i for i in avail_meas if i not in qset]))
            elif arm=='greedy': pool=np.array([i for i in avail_meas if i not in qset]); qi=int(pool[np.argmax(mu[pool])])
            elif arm=='greedyP': pool=np.array([i for i in avail_meas if i not in qset]); qi=int(pool[np.argmax(p_hit[pool])])
            elif arm=='v2_genome':
                pool=np.array([i for i in avail_meas if i not in qset])
                p_sharp=1-phi((HIT-mu[pool])/(sigma*0.40))
                inh=np.zeros(len(pool)); nov=np.ones(len(pool))
                rev_pos=np.array([cands[q][0] for q in rev]); hit_pos=np.array([cands[q][0] for q in rev_hits]) if rev_hits else np.array([-999])
                for n,i in enumerate(pool):
                    inh[n]=np.exp(-np.min(np.abs(hit_pos-cands[i][0]))/15)
                    nov[n]=min(1,np.min(np.abs(rev_pos-cands[i][0]))/50)
                red=np.zeros(len(pool))
                for b in batch: red+=np.exp(-np.abs(np.array([cands[i][0] for i in pool])-cands[b][0])/10)
                score=p_sharp+0.47*inh+0.38*nov-0.41*red
                qi=int(pool[np.argmax(score)])
            elif arm in ('generation_fixed','generation_best_fixed','rsi_thompson','random_mutation'):
                generated=1
                if arm=='random_mutation': op=4
                elif arm=='rsi_thompson':
                    draws=rng.beta(alpha,beta); op=int(np.argmax(draws))
                else: op=int(rng.choice(5,p=mix0))
                qi=op_pick(op); op_name=f'O{op+1}'
                op_counts[op]+=1
                if meas[qi] and y[qi]>=HIT: op_hits[op]+=1
                if arm=='rsi_thompson':
                    if meas[qi] and y[qi]>=HIT: alpha[op]+=1
                    else: beta[op]+=1
                gen_total+=1; gen_meas+=int(meas[qi])
            else: raise ValueError(arm)
            if qi in qset: # repair: random avail (charged, disclosed via operator suffix)
                pool=np.array([i for i in avail if i not in qset]); qi=int(rng.choice(pool)); op_name+='_repair'
            qset.add(qi); queried.append(qi); batch.append(qi)
            ledger.append(dict(element=e,arm=arm,seed=seed,idx=int(qi),pos=int(cands[qi][0]),alt=cands[qi][1],
                value=(float(y[qi]) if meas[qi] else None),hit=int(meas[qi] and y[qi]>=HIT),operator=op_name,generated=generated,measured=int(meas[qi])))
    vals=[r['value'] for r in ledger if r['value'] is not None]
    return dict(element=e,arm=arm,seed=seed,hits=sum(r['hit'] for r in ledger),hit_rate=sum(r['hit'] for r in ledger)/BUDGET,
        mean_value=float(np.mean(vals)),best=float(np.max(vals)),gen_total=gen_total,gen_meas=gen_meas,
        op_counts=op_counts.tolist(),op_hits=op_hits.tolist(),alpha=alpha.tolist(),beta=beta.tolist()),ledger

def run(elements,arms,seeds,mixes=None):
    res=[];led=[]
    for e in elements:
        for arm in arms:
            for s in seeds:
                mix=(mixes or {}).get(arm)
                r,l=run_campaign(e,arm,s,mix); res.append(r); led+=l
                print(e,arm,s,'hits',r['hits'],flush=True)
    return res,led

if __name__=='__main__':
    mode=sys.argv[1]
    os.makedirs(f'{BASE}/results',exist_ok=True)
    if mode=='pilot':
        res,led=run(VALID,['greedyP','generation_fixed','random_mutation','random_pool'],[0,1,2])
        # best fixed mix grid
        grid=[[1,0,0,0,0],[.6,.2,.1,.05,.05],[.4,.3,.15,.1,.05],[.4,.2,.2,.1,.1],[.2,.4,.2,.1,.1],[0,.5,.3,.1,.1],[.7,.1,.1,.05,.05],[.3,.3,.3,.05,.05]]
        mix_res=[]
        for gi,mix in enumerate(grid):
            r,l=run(VALID,['generation_fixed'],[0,1,2],mixes={'generation_fixed':mix})
            mix_res.append(dict(grid=gi,mix=mix,hit_rate=float(np.mean([x['hit_rate'] for x in r]))))
            print('MIX',gi,mix,mix_res[-1]['hit_rate'],flush=True)
        json.dump(dict(results=res,mix_grid=mix_res),open(f'{BASE}/results/pilot.json','w'),indent=1)
        pd.DataFrame(led).to_csv(f'{BASE}/results/ledger_pilot.tsv',sep='\t',index=False)
    elif mode=='full':
        pilot=json.load(open(f'{BASE}/results/pilot.json'))
        best=max(pilot['mix_grid'],key=lambda x:x['hit_rate'])
        arms=['random_pool','greedy','greedyP','v2_genome','generation_fixed','generation_best_fixed','rsi_thompson','random_mutation']
        res,led=run(TEST,arms,list(range(6)),mixes={'generation_best_fixed':best['mix']})
        json.dump(dict(results=res,best_mix=best),open(f'{BASE}/results/full.json','w'),indent=1)
        pd.DataFrame(led).to_csv(f'{BASE}/results/ledger_full.tsv',sep='\t',index=False)
