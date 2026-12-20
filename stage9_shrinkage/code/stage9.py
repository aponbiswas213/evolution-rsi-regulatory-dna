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
RADIUS_IDX=[2,4,5+1]  # r_inh, r_nov, r_red -> indices 2,4,6
RADIUS_IDX=[2,4,6]
LAMBDAS=[0.0,0.125,0.25,0.375,0.5,0.625,0.75,1.0]
MIX0=np.array([.6,.2,.1,.05,.05])
THOMPSON={
 'thompson_original':dict(strength=20,mix0=MIX0.tolist(),reward='hit',gamma=1.0),
 'thompson_fast':dict(strength=2,mix0=[.34,.22,.22,.11,.11],reward='value',gamma=0.90),
 'thompson_consolidate':dict(strength=2,mix0=[.34,.22,.22,.11,.11],reward='value',gamma=0.90,freeze_at=200),
}
TUNE_SEEDS=list(range(100,106)); FRESH_SEEDS=list(range(200,208)); LOEO_SEEDS=list(range(300,312))

def shrink(g0,g1,lam):
    g0=np.array(g0,float); g1=np.array(g1,float); out=(1-lam)*g0+lam*g1
    for i in RADIUS_IDX: out[i]=g0[i]**(1-lam)*g1[i]**lam
    return out

def norm_dist(g):
    u=(np.array(g,float)-GENOME_LO)/(GENOME_HI-GENOME_LO)
    u0=(GENOME_ORIG-GENOME_LO)/(GENOME_HI-GENOME_LO)
    return float(np.linalg.norm(u-u0))

def dist_to(Len, marked):
    d=np.full(Len,10**6)
    if len(marked)==0: return d
    d[np.unique(marked)]=0
    for i in range(1,Len): d[i]=min(d[i],d[i-1]+1)
    for i in range(Len-2,-1,-1): d[i]=min(d[i],d[i+1]+1)
    return d

def run_campaign(e,arm,seed,budget=1000,genome=None,thompson=None,ledger_out=False):
    """arm: greedyP|genome|thompson. thompson cfg may carry freeze_at."""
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
    alpha=beta=alpha0=beta0=None; frozen_alloc=None
    freeze_at=thompson.get('freeze_at') if thompson else None
    if arm=='thompson':
        mix0=np.array(thompson['mix0'],float); st=float(thompson['strength'])
        alpha0=1+st*mix0; beta0=1+st*(1-mix0)*0.2; alpha=alpha0.copy(); beta=beta0.copy()
    op_counts=np.zeros(5); op_hits=np.zeros(5); gen_total=0; gen_meas=0
    budget_e=min(budget,len(cands)); first_batch=True
    while len(queried)<budget_e:
        if arm=='thompson' and freeze_at and frozen_alloc is None and len(queried)>=freeze_at:
            draws=rng.beta(alpha,beta,size=(20000,5))
            frozen_alloc=np.bincount(np.argmax(draws,axis=1),minlength=5)/20000.0
        if arm=='thompson' and frozen_alloc is None and not first_batch and thompson['gamma']<1.0:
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
            elif arm=='thompson':
                generated=1
                if frozen_alloc is not None: op=int(rng.choice(5,p=frozen_alloc))
                else: op=int(np.argmax(rng.beta(alpha,beta)))
                if op==4:
                    idx=np.where(avail)[0]; qi=int(rng.choice(idx))
                else:
                    qi=pick(avail&op_masks[op],p_hit)
                op_name=f'O{op+1}'; op_counts[op]+=1
                hit=int(meas[qi] and y[qi]>=HIT); op_hits[op]+=hit
                if frozen_alloc is None:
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
        op_counts=op_counts.tolist(),op_hits=op_hits.tolist(),
        frozen_alloc=(frozen_alloc.tolist() if frozen_alloc is not None else None))
    return res,ledger

def _genome_fitness(job):
    genome,elements,seeds=job
    hrs=[]
    for e in elements:
        for s in seeds:
            r,_=run_campaign(e,'genome',s,budget=200,genome=np.array(genome))
            hrs.append(r['hit_rate_200'])
    return float(np.mean(hrs))

def _campaign_job(job):
    e,arm,seed,budget,genome,thompson,ledger_out=job
    return run_campaign(e,arm,seed,budget=budget,
        genome=np.array(genome) if genome is not None else None,
        thompson=thompson,ledger_out=ledger_out)

def pool_map(fn,jobs):
    from multiprocessing import Pool
    with Pool(4) as p: return p.map(fn,jobs)

def meta_evolve(elements,cache_path=None):
    """Stage 8 meta-evolution exactly, fitness on given elements.
    Fitness cache persisted per generation so a killed run resumes
    deterministically (same RNG stream, cached fitness identical)."""
    rng=np.random.default_rng(8)
    def denorm(u): return GENOME_LO+u*(GENOME_HI-GENOME_LO)
    def norm(g): return (g-GENOME_LO)/(GENOME_HI-GENOME_LO)
    pop=[norm(GENOME_ORIG)]
    for _ in range(9): pop.append(np.clip(norm(GENOME_ORIG)+rng.normal(0,0.15,7),0,1))
    for _ in range(10): pop.append(rng.uniform(0,1,7))
    pop=np.array(pop); cache={}
    if cache_path and os.path.exists(cache_path):
        cache={tuple(float(x) for x in k.split(',')):v
               for k,v in json.load(open(cache_path)).items()}
        print(f"  cache resume {len(cache)} genomes",flush=True)
    for gen in range(12):
        keys=[tuple(np.round(u,6)) for u in pop]
        jobs=[(denorm(u).tolist(),elements,TUNE_SEEDS) for u,k in zip(pop,keys) if k not in cache]
        if jobs:
            fits=pool_map(_genome_fitness,jobs)
            for k,f in zip([k for k in keys if k not in cache],fits): cache[k]=f
            if cache_path:
                json.dump({','.join(repr(x) for x in k):v for k,v in cache.items()},
                          open(cache_path,'w'))
        fitness=np.array([cache[k] for k in keys]); order=np.argsort(-fitness)
        print(f"  gen {gen} best {fitness[order[0]]*100:.3f}% median {np.median(fitness)*100:.3f}%",flush=True)
        if gen==11: break
        children=[pop[i].copy() for i in order[:4]]
        while len(children)<20:
            def tourney():
                idx=rng.choice(20,3,replace=False); return pop[idx[np.argmax(fitness[idx])]]
            a,b=tourney(),tourney()
            child=np.where(rng.uniform(0,1,7)<0.5,a,b)
            children.append(np.clip(child+rng.normal(0,0.12,7),0,1))
        pop=np.array(children)
    ranked=sorted(cache.items(),key=lambda kv:-kv[1])
    return [dict(genome=denorm(np.array(k)).tolist(),tuning_hr200=v) for k,v in ranked],len(cache)

def loeo():
    folds=[]
    if os.path.exists(f'{BASE}/results/loeo.json'):
        folds=json.load(open(f'{BASE}/results/loeo.json'))['folds']
        print('RESUME folds done',[f['held'] for f in folds],flush=True)
    for h in S.VALID:
        if h in [f['held'] for f in folds]: continue
        train=[e for e in S.VALID if e!=h]
        print(f"FOLD held={h} train={train}",flush=True)
        ranked,n_eval=meta_evolve(train,cache_path=f'{BASE}/results/loeo_cache_{h}.json')
        cands=[r['genome'] for r in ranked[:5]]
        fresh=pool_map(_genome_fitness,[(g,train,FRESH_SEEDS) for g in cands])
        champ_i=int(np.argmax(fresh)); champ=cands[champ_i]
        print(f"  champion top{champ_i+1} fresh {fresh[champ_i]*100:.3f}% genome {np.round(champ,3)}",flush=True)
        # lambda path on held element, LOEO seeds
        jobs=[];meta=[]
        for lam in LAMBDAS:
            g=shrink(GENOME_ORIG,champ,lam).tolist()
            for s in LOEO_SEEDS:
                jobs.append((h,'genome',s,200,g,None,False)); meta.append(lam)
        out=pool_map(_campaign_job,jobs)
        lam_rows={}
        for lam,(r,_) in zip(meta,out): lam_rows.setdefault(str(lam),[]).append(r['hit_rate_200'])
        folds.append(dict(held=h,train=train,n_genomes_evaluated=n_eval,
            top5=[dict(genome=g,tuning_hr200=ranked[i]['tuning_hr200'],fresh_hr200=fresh[i])
                  for i,g in enumerate(cands)],
            champion=champ,champion_label=f'top{champ_i+1}',
            champion_norm_dist=norm_dist(champ),
            lambda_held_hr200={k:dict(mean=float(np.mean(v)),per_seed=v) for k,v in lam_rows.items()}))
        print('  held lambda means %',{k:round(np.mean(v)*100,3) for k,v in lam_rows.items()},flush=True)
        json.dump(dict(folds=folds,lambdas=LAMBDAS,genome_keys=GENOME_KEYS,
                       orig_genome=GENOME_ORIG.tolist()),
                  open(f'{BASE}/results/loeo.json','w'),indent=1)
    print('LOEO DONE',flush=True)

def select_lambda():
    d=json.load(open(f'{BASE}/results/loeo.json'))
    curve={}
    for lam in LAMBDAS:
        per_el=[f['lambda_held_hr200'][str(lam)]['mean'] for f in d['folds']]
        per_seed=[v for f in d['folds'] for v in f['lambda_held_hr200'][str(lam)]['per_seed']]
        curve[str(lam)]=dict(mean=float(np.mean(per_seed)),per_element=per_el)
    best_lam=max(LAMBDAS,key=lambda l:(curve[str(l)]['mean'],-l))
    gain=curve[str(best_lam)]['mean']-curve['0.0']['mean']
    lam_star=best_lam if gain>0 else 0.0
    # paired CI best vs 0 over element-seed units
    diffs=np.array([a-b for f in d['folds'] for a,b in zip(
        f['lambda_held_hr200'][str(best_lam)]['per_seed'],
        f['lambda_held_hr200']['0.0']['per_seed'])])*100
    rng=np.random.default_rng(7)
    boots=[rng.choice(diffs,len(diffs),replace=True).mean() for _ in range(10000)]
    stage8=json.load(open(os.path.join(BASE,'..','stage8_tuning','results','frozen_configs.json')))
    tuned8=np.array(stage8['tuned_genome'])
    shrunk=shrink(GENOME_ORIG,tuned8,lam_star)
    out=dict(curve=curve,best_lambda_raw=best_lam,loeo_gain_pp=float(gain*100),
        loeo_gain_ci=[float(np.percentile(boots,2.5)),float(np.percentile(boots,97.5))],
        lambda_star=lam_star,stop_tuning=bool(gain<=0),
        stage8_tuned_genome=tuned8.tolist(),shrunk_genome=shrunk.tolist(),
        orig_genome=GENOME_ORIG.tolist(),genome_keys=GENOME_KEYS,
        norm_dist_tuned=norm_dist(tuned8),norm_dist_shrunk=norm_dist(shrunk))
    json.dump(out,open(f'{BASE}/results/lambda_selection.json','w'),indent=1)
    for lam in LAMBDAS: print(lam,round(curve[str(lam)]['mean']*100,3),
        [round(x*100,2) for x in curve[str(lam)]['per_element']],flush=True)
    print('LAMBDA*',lam_star,'gain_pp',round(gain*100,3),'CI',out['loeo_gain_ci'],
          'shrunk',np.round(shrunk,4),flush=True)

def valid_audit():
    jobs=[];meta=[]
    for name,cfg in THOMPSON.items():
        for e in S.VALID:
            for s in FRESH_SEEDS:
                jobs.append((e,'thompson',s,500,None,cfg,False)); meta.append(name)
    # stage8 champion path on validation fresh seeds (audit only)
    sel=json.load(open(f'{BASE}/results/lambda_selection.json'))
    tuned8=np.array(sel['stage8_tuned_genome'])
    for lam in LAMBDAS:
        g=shrink(GENOME_ORIG,tuned8,lam).tolist()
        for e in S.VALID:
            for s in FRESH_SEEDS:
                jobs.append((e,'genome',s,200,g,None,False)); meta.append(f'path_lam{lam}')
    out=pool_map(_campaign_job,jobs)
    rows={}
    for name,(r,_) in zip(meta,out): rows.setdefault(name,[]).append(r)
    summary={name:dict(hr200=float(np.mean([r['hit_rate_200'] for r in rs])),
        hr500=(float(np.mean([r['hit_rate_500'] for r in rs if r['hit_rate_500'] is not None]))
               if any(r['hit_rate_500'] is not None for r in rs) else None),
        n=len(rs)) for name,rs in rows.items()}
    json.dump(dict(summary=summary,results=[r for r,_ in out]),
              open(f'{BASE}/results/valid_audit.json','w'),indent=1)
    for k,v in summary.items(): print(k,round(v['hr200']*100,3),
        None if v['hr500'] is None else round(v['hr500']*100,3),flush=True)

def sealed_test():
    sel=json.load(open(f'{BASE}/results/lambda_selection.json'))
    arm_defs=[('greedyP','greedyP',None,None),
              ('v2_original','genome',GENOME_ORIG.tolist(),None),
              ('v2_shrunk','genome',sel['shrunk_genome'],None),
              ('thompson_original','thompson',None,THOMPSON['thompson_original']),
              ('thompson_fast','thompson',None,THOMPSON['thompson_fast']),
              ('thompson_consolidate','thompson',None,THOMPSON['thompson_consolidate'])]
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
    json.dump(dict(lambda_star=sel['lambda_star'],shrunk_genome=sel['shrunk_genome'],
                   orig_genome=GENOME_ORIG.tolist(),genome_keys=GENOME_KEYS,
                   thompson_configs=THOMPSON),
              open(f'{BASE}/results/frozen_configs.json','w'),indent=1)
    print('TEST DONE',len(res),len(led),flush=True)

if __name__=='__main__':
    mode=sys.argv[1]; os.makedirs(f'{BASE}/results',exist_ok=True)
    if mode=='smoke':
        t0=time.time()
        r1,l1=run_campaign(S.VALID[0],'thompson',200,budget=500,
                           thompson=THOMPSON['thompson_fast'],ledger_out=True)
        r2,l2=run_campaign(S.VALID[0],'thompson',200,budget=500,
                           thompson=THOMPSON['thompson_consolidate'],ledger_out=True)
        pref1=[x['idx'] for x in l1 if x['order']<=200]
        pref2=[x['idx'] for x in l2 if x['order']<=200]
        print('prefix_identical',pref1==pref2,'frozen_alloc',
              None if r2['frozen_alloc'] is None else np.round(r2['frozen_alloc'],3),
              'seconds',round(time.time()-t0,2),flush=True)
        print('shrink lam.5 of stage8 champ check radii geometric:',
              np.round(shrink(GENOME_ORIG,[0.298,0.422,7.729,0.669,71.041,0.598,3.0],0.5),3),flush=True)
    elif mode=='loeo': loeo()
    elif mode=='select_lambda': select_lambda()
    elif mode=='valid_audit': valid_audit()
    elif mode=='test': sealed_test()
    else: raise ValueError(mode)
