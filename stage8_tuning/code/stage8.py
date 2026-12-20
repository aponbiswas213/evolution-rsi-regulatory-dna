import pandas as pd, numpy as np, json, os, sys, zlib, time
from scipy.special import ndtr
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'stage6_saturation','code'))
import stage6 as S  # data, UNI, FEAT, Y, MEAS, PRIOR, VALID, TEST, parents
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIT=0.30; INIT=20; BATCH=10
POS={e:np.array([c[0] for c in S.UNI[e]]) for e in S.ELEMENTS}
LEN={e:len(S.parents[e]['seq']) for e in S.ELEMENTS}
GENOME_KEYS=['sharp','w_inh','r_inh','w_nov','r_nov','w_red','r_red']
GENOME_ORIG=np.array([0.40,0.47,15.0,0.38,50.0,0.41,10.0])
GENOME_LO=np.array([0.15,0.0,3.0,0.0,10.0,0.0,3.0])
GENOME_HI=np.array([1.0,1.2,40.0,1.0,120.0,1.0,30.0])
MIX_BEST=np.array([0,.5,.3,.1,.1]); MIX0=np.array([.6,.2,.1,.05,.05])
THOMPSON_VARIANTS={
 'thompson_orig':dict(strength=20,mix0=MIX0.tolist(),reward='hit',gamma=1.0),
 'fast_prior5':dict(strength=5,mix0=MIX0.tolist(),reward='hit',gamma=1.0),
 'fast_prior2':dict(strength=2,mix0=MIX0.tolist(),reward='hit',gamma=1.0),
 'fast_value':dict(strength=20,mix0=MIX0.tolist(),reward='value',gamma=1.0),
 'fast_discount':dict(strength=20,mix0=MIX0.tolist(),reward='hit',gamma=0.95),
 'fast_combo':dict(strength=5,mix0=MIX0.tolist(),reward='value',gamma=0.95),
 'fast_combo2':dict(strength=2,mix0=[.34,.22,.22,.11,.11],reward='value',gamma=0.90),
 'fast_combo3':dict(strength=5,mix0=MIX0.tolist(),reward='value',gamma=0.90),
}

def dist_to(Len, marked):
    d=np.full(Len,10**6)
    if len(marked)==0: return d
    d[np.unique(marked)]=0
    for i in range(1,Len): d[i]=min(d[i],d[i-1]+1)
    for i in range(Len-2,-1,-1): d[i]=min(d[i],d[i+1]+1)
    return d

def run_campaign(e,arm,seed,budget=1000,genome=None,thompson=None,ledger_out=False):
    """arm: greedyP|genome|best_fixed|thompson. genome: 7-vector. thompson: cfg dict."""
    rng=np.random.default_rng(zlib.crc32(f"{e}|{seed}".encode()))
    cands=S.UNI[e]; X=S.FEAT[e]; y=S.Y[e]; meas=S.MEAS[e]; sigma=S.PRIOR[e][3]
    pos=POS[e]; Len=LEN[e]
    measured_idx=np.where(meas)[0]
    init=rng.choice(measured_idx,INIT,replace=False)
    queried=list(init); qmask=np.zeros(len(cands),bool); qmask[init]=True
    ledger=[dict(element=e,arm=arm,seed=seed,order=n+1,idx=int(qi),pos=int(pos[qi]),alt=cands[qi][1],
        value=float(y[qi]),hit=int(y[qi]>=HIT),operator='init',generated=0,measured=1) for n,qi in enumerate(init)] if ledger_out else None
    hits=[int(y[qi]>=HIT) for qi in init]; vals=[float(y[qi]) for qi in init]
    if genome is None: genome=GENOME_ORIG
    sharp,w_inh,r_inh,w_nov,r_nov,w_red,r_red=[float(v) for v in genome]
    alpha=beta=alpha0=beta0=None
    if arm=='thompson':
        mix0=np.array(thompson['mix0'],float); st=float(thompson['strength'])
        alpha0=1+st*mix0; beta0=1+st*(1-mix0)*0.2; alpha=alpha0.copy(); beta=beta0.copy()
    op_counts=np.zeros(5); op_hits=np.zeros(5); gen_total=0; gen_meas=0
    budget_e=min(budget,len(cands)); first_batch=True
    while len(queried)<budget_e:
        if arm=='thompson' and not first_batch and thompson['gamma']<1.0:
            g=float(thompson['gamma']); alpha=alpha0+g*(alpha-alpha0); beta=beta0+g*(beta-beta0)
        first_batch=False
        rev=np.array([q for q in queried if meas[q]])
        XtX,Xty,_,_=S.PRIOR[e]; Xr=X[rev]; yr=y[rev]
        w=np.linalg.solve(XtX+20*(Xr.T@Xr)+10*np.eye(X.shape[1]),Xty+20*(Xr.T@yr))
        mu=X@w; p_hit=ndtr((mu-HIT)/sigma)
        rev_hits=rev[y[rev]>=HIT]
        top_rev=rev[np.argsort(-y[rev])[:10]]
        hit_centers=pos[rev_hits] if len(rev_hits) else pos[top_rev]
        d_hit=dist_to(Len,hit_centers); d_rev=dist_to(Len,pos[rev])
        genome_base=None
        if arm=='genome':
            p_sharp=ndtr((mu-HIT)/(sigma*sharp))
            genome_base=p_sharp+w_inh*np.exp(-d_hit[pos]/r_inh)+w_nov*np.minimum(1.0,d_rev[pos]/r_nov)
        hotspot_mask=d_hit[pos]<=15
        pos_mask=np.isin(pos,pos[top_rev])
        qc=np.bincount(pos[queried],minlength=Len)
        wins=[(qc[i:i+50].sum(),i) for i in range(0,max(1,Len-49),25)]
        lo=min(wins)[1]; window_mask=(pos>=lo)&(pos<lo+50)
        op_masks=[np.ones(len(cands),bool),hotspot_mask,pos_mask,window_mask,None]
        batch_pos=[]
        for _ in range(min(BATCH,budget_e-len(queried))):
            avail=~qmask; avail_meas=avail&meas
            op_name=arm; generated=0
            def pick(mask,score):
                idx=np.where(mask)[0]
                if len(idx)==0: idx=np.where(avail)[0]
                return int(idx[np.argmax(score[idx]+rng.normal(0,1e-9,len(idx)))])
            if arm=='greedyP':
                qi=pick(avail_meas,p_hit)
            elif arm=='genome':
                red_pos=np.zeros(Len)
                for bp in batch_pos: red_pos+=np.exp(-np.abs(np.arange(Len)-bp)/r_red)
                qi=pick(avail_meas,genome_base-w_red*red_pos[pos])
            elif arm in ('best_fixed','thompson'):
                generated=1
                if arm=='thompson': op=int(np.argmax(rng.beta(alpha,beta)))
                else: op=int(rng.choice(5,p=MIX_BEST))
                if op==4:
                    idx=np.where(avail)[0]; qi=int(rng.choice(idx))
                else:
                    qi=pick(avail&op_masks[op],p_hit)
                op_name=f'O{op+1}'; op_counts[op]+=1
                hit=int(meas[qi] and y[qi]>=HIT); op_hits[op]+=hit
                if arm=='thompson':
                    if thompson['reward']=='value':
                        r=float(np.clip((y[qi]+0.2)/0.5,0,1)) if meas[qi] else 0.0
                    else:
                        r=float(hit)
                    alpha[op]+=r; beta[op]+=1-r
                gen_total+=1; gen_meas+=int(meas[qi])
            else: raise ValueError(arm)
            assert not qmask[qi]
            qmask[qi]=True; queried.append(qi); batch_pos.append(int(pos[qi]))
            hit=int(meas[qi] and y[qi]>=HIT); hits.append(hit)
            if meas[qi]: vals.append(float(y[qi]))
            if ledger_out:
                ledger.append(dict(element=e,arm=arm,seed=seed,order=len(queried),idx=int(qi),pos=int(pos[qi]),alt=cands[qi][1],
                    value=(float(y[qi]) if meas[qi] else None),hit=hit,
                    operator=op_name,generated=generated,measured=int(meas[qi])))
    hits=np.array(hits)
    res=dict(element=e,arm=arm,seed=seed,n_queries=int(len(hits)),universe=int(len(cands)),
        hit_rate_200=float(hits[:200].mean()) if len(hits)>=200 else None,
        hit_rate_500=float(hits[:500].mean()) if len(hits)>=500 else None,
        hit_rate_1000=float(hits[:1000].mean()) if len(hits)>=1000 else None,
        incr_201_500=float(hits[200:500].mean()) if len(hits)>=500 else None,
        incr_501_1000=float(hits[500:1000].mean()) if len(hits)>=1000 else None,
        mean_value=float(np.mean(vals)),best=float(np.max(vals)),
        gen_total=int(gen_total),gen_meas=int(gen_meas),
        op_counts=op_counts.tolist(),op_hits=op_hits.tolist())
    return res,ledger

# ---- parallel helpers (top-level for multiprocessing) ----
def _genome_fitness(job):
    genome,elements,seeds=job
    hrs=[];mvs=[]
    for e in elements:
        for s in seeds:
            r,_=run_campaign(e,'genome',s,budget=200,genome=np.array(genome))
            hrs.append(r['hit_rate_200']); mvs.append(r['mean_value'])
    return float(np.mean(hrs)),float(np.mean(mvs))

def _campaign_job(job):
    e,arm,seed,budget,genome,thompson,ledger_out=job
    return run_campaign(e,arm,seed,budget=budget,
        genome=np.array(genome) if genome is not None else None,
        thompson=thompson,ledger_out=ledger_out)

def pool_map(fn,jobs):
    from multiprocessing import Pool
    with Pool(4) as p: return p.map(fn,jobs)

TUNE_SEEDS=list(range(100,106)); FRESH_SEEDS=list(range(200,208))

def tune_genome():
    rng=np.random.default_rng(8)
    def denorm(u): return GENOME_LO+u*(GENOME_HI-GENOME_LO)
    def norm(g): return (g-GENOME_LO)/(GENOME_HI-GENOME_LO)
    pop=[norm(GENOME_ORIG)]
    for _ in range(9): pop.append(np.clip(norm(GENOME_ORIG)+rng.normal(0,0.15,7),0,1))
    for _ in range(10): pop.append(rng.uniform(0,1,7))
    pop=np.array(pop); cache={}; history=[]
    for gen in range(12):
        jobs=[];keys=[]
        for u in pop:
            k=tuple(np.round(u,6)); keys.append(k)
            if k not in cache: jobs.append((denorm(u).tolist(),S.VALID,TUNE_SEEDS))
        if jobs:
            fits=pool_map(_genome_fitness,jobs)
            newkeys=[k for k in keys if k not in cache]
            for k,f in zip(newkeys,fits): cache[k]=f
        fitness=np.array([cache[k][0] for k in keys])
        order=np.argsort(-fitness)
        history.append(dict(generation=gen,best=float(fitness[order[0]]),
            median=float(np.median(fitness)),
            best_genome=denorm(pop[order[0]]).tolist()))
        print(f"gen {gen} best {fitness[order[0]]*100:.3f}% median {np.median(fitness)*100:.3f}% "
              f"genome {np.round(denorm(pop[order[0]]),3)}",flush=True)
        if gen==11: break
        elites=pop[order[:4]]
        children=[e.copy() for e in elites]
        while len(children)<20:
            def tourney():
                idx=rng.choice(20,3,replace=False); return pop[idx[np.argmax(fitness[idx])]]
            a,b=tourney(),tourney()
            child=np.where(rng.uniform(0,1,7)<0.5,a,b)
            child=np.clip(child+rng.normal(0,0.12,7),0,1)
            children.append(child)
        pop=np.array(children)
    # all distinct evaluated genomes ranked
    ranked=sorted(cache.items(),key=lambda kv:-kv[1][0])
    out=dict(history=history,n_evaluated=len(cache),
        ranked=[dict(genome=denorm(np.array(k)).tolist(),tuning_hr200=v[0],tuning_mean_value=v[1]) for k,v in ranked],
        orig_tuning_hr200=cache[tuple(np.round(norm(GENOME_ORIG),6))][0])
    json.dump(out,open(f'{BASE}/results/genome_tuning.json','w'),indent=1)
    print('TUNE DONE evaluated',len(cache),'best',ranked[0][1][0]*100,'orig',out['orig_tuning_hr200']*100,flush=True)

def select_genome():
    tune=json.load(open(f'{BASE}/results/genome_tuning.json'))
    cands=[r['genome'] for r in tune['ranked'][:5]]+[GENOME_ORIG.tolist()]
    labels=[f'top{i+1}' for i in range(5)]+['original']
    jobs=[(g,S.VALID,FRESH_SEEDS) for g in cands]
    fits=pool_map(_genome_fitness,jobs)
    rows=[dict(label=l,genome=g,fresh_hr200=f[0],fresh_mean_value=f[1],
               tuning_hr200=(tune['ranked'][i]['tuning_hr200'] if i<5 else tune['orig_tuning_hr200']))
          for i,(l,g,f) in enumerate(zip(labels,cands,fits))]
    champ=max(rows[:5],key=lambda r:r['fresh_hr200'])
    out=dict(candidates=rows,champion=champ,genome_keys=GENOME_KEYS,
             orig_genome=GENOME_ORIG.tolist())
    json.dump(out,open(f'{BASE}/results/genome_selection.json','w'),indent=1)
    for r in rows: print(r['label'],round(r['fresh_hr200']*100,3),np.round(r['genome'],3),flush=True)
    print('CHAMPION',champ['label'],champ['fresh_hr200']*100,flush=True)

def screen_thompson():
    jobs=[];meta=[]
    for name,cfg in THOMPSON_VARIANTS.items():
        for e in S.VALID:
            for s in TUNE_SEEDS:
                jobs.append((e,'thompson',s,500,None,cfg,False)); meta.append(name)
    out=pool_map(_campaign_job,jobs)
    rows={}
    for name,(r,_) in zip(meta,out): rows.setdefault(name,[]).append(r)
    summary={name:dict(hr200=float(np.mean([r['hit_rate_200'] for r in rs])),
                       hr500=float(np.mean([r['hit_rate_500'] for r in rs if r['hit_rate_500'] is not None])),
                       n500=int(sum(r['hit_rate_500'] is not None for r in rs)))
             for name,rs in rows.items()}
    json.dump(dict(summary=summary,results=out and [r for r,_ in out]),
              open(f'{BASE}/results/thompson_screen.json','w'),indent=1)
    for k,v in sorted(summary.items(),key=lambda kv:-kv[1]['hr200']):
        print(k,round(v['hr200']*100,3),round(v['hr500']*100,3),flush=True)

def select_thompson():
    scr=json.load(open(f'{BASE}/results/thompson_screen.json'))['summary']
    fast=sorted([k for k in scr if k!='thompson_orig'],key=lambda k:-scr[k]['hr200'])[:3]
    names=fast+['thompson_orig']
    jobs=[];meta=[]
    for name in names:
        for e in S.VALID:
            for s in FRESH_SEEDS:
                jobs.append((e,'thompson',s,500,None,THOMPSON_VARIANTS[name],False)); meta.append(name)
    out=pool_map(_campaign_job,jobs)
    rows={}
    for name,(r,_) in zip(meta,out): rows.setdefault(name,[]).append(r)
    summary={name:dict(hr200=float(np.mean([r['hit_rate_200'] for r in rs])),
                       hr500=float(np.mean([r['hit_rate_500'] for r in rs if r['hit_rate_500'] is not None])),
                       screen_hr200=scr[name]['hr200'],screen_hr500=scr[name]['hr500'],
                       cfg=THOMPSON_VARIANTS[name]) for name,rs in rows.items()}
    champ=max(fast,key=lambda k:(summary[k]['hr200'],summary[k]['hr500']))
    json.dump(dict(summary=summary,champion=champ,results=[r for r,_ in out]),
              open(f'{BASE}/results/thompson_selection.json','w'),indent=1)
    for k in names: print(k,round(summary[k]['hr200']*100,3),round(summary[k]['hr500']*100,3),flush=True)
    print('CHAMPION FAST',champ,flush=True)

def sealed_test():
    gsel=json.load(open(f'{BASE}/results/genome_selection.json'))
    tsel=json.load(open(f'{BASE}/results/thompson_selection.json'))
    tuned=gsel['champion']['genome']; fast_name=tsel['champion']
    arm_defs=[('greedyP','greedyP',None,None),
              ('v2_original','genome',GENOME_ORIG.tolist(),None),
              ('v2_tuned','genome',tuned,None),
              ('thompson_original','thompson',None,THOMPSON_VARIANTS['thompson_orig']),
              ('thompson_fast','thompson',None,THOMPSON_VARIANTS[fast_name]),
              ('best_fixed','best_fixed',None,None)]
    jobs=[];meta=[]
    for e in S.TEST:
        for label,arm,genome,cfg in arm_defs:
            for s in range(6):
                jobs.append((e,arm,s,1000,genome,cfg,True)); meta.append(label)
    out=pool_map(_campaign_job,jobs)
    res=[];led=[]
    for label,(r,l) in zip(meta,out):
        r=dict(r); r['arm']=label; res.append(r)
        for row in l: row['arm']=label
        led+=l
    json.dump(res,open(f'{BASE}/results/full.json','w'),indent=1)
    pd.DataFrame(led).to_csv(f'{BASE}/results/ledger_full.tsv.gz',sep='\t',index=False,compression='gzip')
    json.dump(dict(tuned_genome=tuned,genome_keys=GENOME_KEYS,fast_thompson_name=fast_name,
                   fast_thompson_cfg=THOMPSON_VARIANTS[fast_name]),
              open(f'{BASE}/results/frozen_configs.json','w'),indent=1)
    print('TEST DONE',len(res),len(led),flush=True)

if __name__=='__main__':
    mode=sys.argv[1]; os.makedirs(f'{BASE}/results',exist_ok=True)
    if mode=='smoke':
        t0=time.time()
        for arm,kw in [('greedyP',{}),('genome',{}),('best_fixed',{}),
                       ('thompson',dict(thompson=THOMPSON_VARIANTS['fast_combo']))]:
            r,l=run_campaign(S.VALID[0],arm,100,budget=200,ledger_out=True,**kw)
            print(arm,r['hit_rate_200'],len(l),flush=True)
        print('smoke seconds',round(time.time()-t0,2),'valid universes',
              {e:len(S.UNI[e]) for e in S.VALID},flush=True)
    elif mode=='tune_genome': tune_genome()
    elif mode=='select_genome': select_genome()
    elif mode=='screen_thompson': screen_thompson()
    elif mode=='select_thompson': select_thompson()
    elif mode=='test': sealed_test()
    else: raise ValueError(mode)
