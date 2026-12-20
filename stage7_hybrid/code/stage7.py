import pandas as pd, numpy as np, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'stage6_saturation','code'))
import stage6 as S  # data, UNI, FEAT, Y, MEAS, PRIOR, TEST, parents, phi
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIT=0.30; INIT=20; BATCH=10; BUDGET=1000
POS={e:np.array([c[0] for c in S.UNI[e]]) for e in S.ELEMENTS}
L={e:len(S.parents[e]['seq']) for e in S.ELEMENTS}

def dist_to(Len, marked):
    # min distance from each position to any marked position
    d=np.full(Len,10**6); 
    if len(marked)==0: return d
    d[np.unique(marked)]=0
    for i in range(1,Len): d[i]=min(d[i],d[i-1]+1)
    for i in range(Len-2,-1,-1): d[i]=min(d[i],d[i+1]+1)
    return d

def run_campaign(e,arm,seed):
    rng=np.random.default_rng(hash((e,seed))%2**32)
    cands=S.UNI[e]; X=S.FEAT[e]; y=S.Y[e]; meas=S.MEAS[e]; sigma=S.PRIOR[e][3]
    pos=POS[e]; Len=L[e]
    measured_idx=np.where(meas)[0]
    init=rng.choice(measured_idx,INIT,replace=False)
    queried=list(init); qmask=np.zeros(len(cands),bool); qmask[init]=True
    ledger=[dict(element=e,arm=arm,seed=seed,order=n+1,idx=int(qi),pos=int(pos[qi]),alt=cands[qi][1],
        value=float(y[qi]),hit=int(y[qi]>=HIT),operator='init',generated=0,measured=1) for n,qi in enumerate(init)]
    mix_best=np.array([0,.5,.3,.1,.1]); mix0=np.array([.6,.2,.1,.05,.05])
    alpha=1+20*mix0; beta=1+20*(1-mix0)*0.2
    op_counts=np.zeros(5); op_hits=np.zeros(5); gen_total=0; gen_meas=0
    slot=0; budget_e=min(BUDGET,len(cands))
    while len(queried)<budget_e:
        rev=np.array([q for q in queried if meas[q]])
        XtX,Xty,_,_=S.PRIOR[e]; Xr=X[rev]; yr=y[rev]
        w=np.linalg.solve(XtX+20*(Xr.T@Xr)+10*np.eye(X.shape[1]),Xty+20*(Xr.T@yr))
        mu=X@w; p_hit=1-S.phi((HIT-mu)/sigma)
        p_sharp=1-S.phi((HIT-mu)/(sigma*0.40))
        rev_hits=rev[y[rev]>=HIT]
        top_rev=rev[np.argsort(-y[rev])[:10]]
        hit_centers=pos[rev_hits] if len(rev_hits) else pos[top_rev]
        d_hit=dist_to(Len,hit_centers); d_rev=dist_to(Len,pos[rev])
        inh_pos=np.exp(-d_hit/15.0); nov_pos=np.minimum(1.0,d_rev/50.0)
        genome_base=p_sharp+0.47*inh_pos[pos]+0.38*nov_pos[pos]
        # operator candidate masks
        hotspot_mask=d_hit[pos]<=15
        pos_mask=np.isin(pos,pos[top_rev])
        qc=np.bincount(pos[queried],minlength=Len)
        wins=[(qc[i:i+50].sum(),i) for i in range(0,max(1,Len-49),25)]
        lo=min(wins)[1]; window_mask=(pos>=lo)&(pos<lo+50)
        op_masks=[np.ones(len(cands),bool),hotspot_mask,pos_mask,window_mask,None]
        batch_pos=[]
        for _ in range(min(BATCH,budget_e-len(queried))):
            avail=~qmask; avail_meas=avail&meas
            red_pos=np.zeros(Len)
            for bp in batch_pos: red_pos+=np.exp(-np.abs(np.arange(Len)-bp)/10.0)
            genome=genome_base-0.41*red_pos[pos]
            op_name=arm; generated=0
            def pick(mask,score):
                idx=np.where(mask)[0]
                if len(idx)==0: idx=np.where(avail)[0]
                return int(idx[np.argmax(score[idx]+rng.normal(0,1e-9,len(idx)))])
            if arm=='greedyP':
                qi=pick(avail_meas,p_hit)
            elif arm in ('v2_genome','hybrid_no_operator'):
                qi=pick(avail_meas,genome)
            elif arm in ('hybrid','hybrid_no_genome'):
                score=genome if arm=='hybrid' else p_hit
                if slot%2==0:  # operator slot
                    qi=pick(avail&(hotspot_mask|pos_mask),score); generated=1; op_name='operator_local'
                    gen_total+=1; gen_meas+=int(meas[qi])
                else:
                    qi=pick(avail_meas,score); op_name='global'
                slot+=1
            elif arm in ('best_fixed','rsi_thompson'):
                generated=1
                if arm=='rsi_thompson':
                    op=int(np.argmax(rng.beta(alpha,beta)))
                else:
                    op=int(rng.choice(5,p=mix_best))
                if op==4:
                    idx=np.where(avail)[0]; qi=int(rng.choice(idx))
                else:
                    qi=pick(avail&op_masks[op],p_hit)
                op_name=f'O{op+1}'; op_counts[op]+=1
                hit=int(meas[qi] and y[qi]>=HIT); op_hits[op]+=hit
                if arm=='rsi_thompson':
                    if hit: alpha[op]+=1
                    else: beta[op]+=1
                gen_total+=1; gen_meas+=int(meas[qi])
            else: raise ValueError(arm)
            assert not qmask[qi]
            qmask[qi]=True; queried.append(qi); batch_pos.append(int(pos[qi]))
            ledger.append(dict(element=e,arm=arm,seed=seed,order=len(queried),idx=int(qi),pos=int(pos[qi]),alt=cands[qi][1],
                value=(float(y[qi]) if meas[qi] else None),hit=int(meas[qi] and y[qi]>=HIT),
                operator=op_name,generated=generated,measured=int(meas[qi])))
    hits=np.array([r['hit'] for r in ledger])
    vals=[r['value'] for r in ledger if r['value'] is not None]
    res=dict(element=e,arm=arm,seed=seed,
        n_queries=int(len(hits)),universe=int(len(cands)),
        hit_rate_200=float(hits[:200].mean()),
        hit_rate_500=(float(hits[:500].mean()) if len(hits)>=500 else None),
        hit_rate_1000=(float(hits[:1000].mean()) if len(hits)>=1000 else None),
        incr_201_500=(float(hits[200:500].mean()) if len(hits)>=500 else None),
        incr_501_1000=(float(hits[500:1000].mean()) if len(hits)>=1000 else None),
        mean_value=float(np.mean(vals)),best=float(np.max(vals)),
        gen_total=int(gen_total),gen_meas=int(gen_meas),
        op_counts=op_counts.tolist(),op_hits=op_hits.tolist())
    return res,ledger

ARMS=['greedyP','v2_genome','best_fixed','rsi_thompson','hybrid','hybrid_no_operator','hybrid_no_genome']
if __name__=='__main__':
    mode=sys.argv[1]; os.makedirs(f'{BASE}/results',exist_ok=True)
    if mode=='smoke':
        for arm in ARMS:
            r,l=run_campaign(S.TEST[0],arm,0); print(arm,r['hit_rate_200'],r['hit_rate_1000'],len(l),flush=True)
    elif mode=='full':
        res=[]; led=[]
        for e in S.TEST:
            for arm in ARMS:
                for s in range(6):
                    r,l=run_campaign(e,arm,s); res.append(r); led+=l
                print(e,arm,'done',flush=True)
        json.dump(res,open(f'{BASE}/results/full.json','w'),indent=1)
        pd.DataFrame(led).to_csv(f'{BASE}/results/ledger_full.tsv.gz',sep='\t',index=False,compression='gzip')
        print('ALL DONE',len(res),len(led))
