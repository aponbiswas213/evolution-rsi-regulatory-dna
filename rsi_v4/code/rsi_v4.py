#!/usr/bin/env python3
"""RSI v4: context-conditioned genome across regimes.
See ../DESIGN_RSI_V4.md and ../PREREGISTRATION_RSI_V4.md (written before runs).
Predictions are PREDICTIONS. Only oracle-revealed labels are fitness.
Meta-train: Vaishnav complex only. Sealed test: defined + Gosai transfer."""
import os, sys, json, time, argparse, itertools
import numpy as np
from scipy.special import ndtr
from scipy.stats import spearmanr
from multiprocessing import Pool as MPPool

BASE = os.path.expanduser("~/workspace/projects/evolution-rsi")
V4 = os.path.join(BASE, "rsi_v4"); RES = os.path.join(V4, "results")
os.makedirs(RES, exist_ok=True)
sys.path.insert(0, os.path.join(BASE, "rsi_v2", "code"))
from rsi_v2 import hashed_encode, znorm, load_prepared, D_BLOCK, D128_BLOCK  # noqa

CHAMP = {'sigma_scale':0.4,'sigma_decay':1.1063085805289692,'unc_bonus':0.08146164173500592,
 'unc_decay':3.3231474231023777,'a_inh':0.4667319382076603,'a_nov':0.37902235155328623,
 'a_red':0.407929872160087,'explore_frac':0.0,'thompson':0.02963476362820111,
 'calib_strength':0.430450186762445,'resid_lam':25.97854217912943,'target_offset':-0.010799916329558484}
PARAMS = ['sigma_scale','unc_bonus','a_inh','a_nov','a_red','explore_frac','thompson','target_offset_frac']
BOUNDS = {'sigma_scale':(0.4,2.5),'unc_bonus':(0,0.6),'a_inh':(0,1.0),'a_nov':(0,0.6),
 'a_red':(0,2.5),'explore_frac':(0,0.35),'thompson':(0,1.5),'target_offset_frac':(-1.2,1.2)}
LOGP = {'sigma_scale':0.0,'unc_bonus':0.01,'explore_frac':0.005,'thompson':0.01}
STATE_NAMES = ['remaining','recent_log_ratio','cum_log_ratio','calib_mae_norm','revealed_spearman',
 'sigma_norm','coverage','band_width_norm','pool_log','budget_log','prior_frac_log','bias_norm','concentration']
# sparse mask: param -> state indices
MASK = {'sigma_scale':[3,4,0],'unc_bonus':[0,1,5],'a_inh':[1,2,12],'a_nov':[6,12,1],
 'a_red':[8,6,7],'explore_frac':[0,1,3],'thompson':[0,5,4],'target_offset_frac':[11,3]}
PAIRS = [(p,s) for p in PARAMS for s in MASK[p]]  # 23 coefficients
NP_ = len(PARAMS); NW = len(PAIRS); NDIM = NP_ + NW
SHUFFLE_PERM = np.array([5,9,0,12,7,2,11,4,1,10,3,8,6])  # fixed permutation

def base_vec_from_params(d):
    v=[]
    for p in PARAMS:
        x=d[p]
        v.append(np.log(x+LOGP[p]) if p in LOGP else x)
    return np.array(v,float)
def champ_base():
    d=dict(CHAMP); d['target_offset_frac']=CHAMP['target_offset']/0.5
    return base_vec_from_params(d)
def hand_params():
    return {'sigma_scale':1.0,'unc_bonus':0.15,'a_inh':0.2,'a_nov':0.05,'a_red':0.5,
            'explore_frac':0.08,'thompson':0.3,'target_offset_frac':0.0}
def greedy_params():
    return {'sigma_scale':1.0,'unc_bonus':0.0,'a_inh':0.0,'a_nov':0.0,'a_red':0.0,
            'explore_frac':0.0,'thompson':0.0,'target_offset_frac':0.0}
def decode(vec, state):
    """vec: genome (base+W); state: 13-vector or None (zero-state)."""
    base=vec[:NP_].copy(); W=vec[NP_:]
    if state is not None:
        for wi,(p,s) in enumerate(PAIRS):
            base[PARAMS.index(p)] += W[wi]*state[s]
    out={}
    for i,p in enumerate(PARAMS):
        x=np.exp(base[i])-LOGP[p] if p in LOGP else base[i]
        out[p]=float(np.clip(x,*BOUNDS[p]))
    return out
def static_vec(params):  # zero-W genome
    return np.concatenate([base_vec_from_params(params), np.zeros(NW)])
def vec_bounds():
    lo=[];hi=[]
    for p in PARAMS:
        a,b=BOUNDS[p]
        if p in LOGP: lo.append(np.log(a+LOGP[p])); hi.append(np.log(b+LOGP[p]))
        else: lo.append(a); hi.append(b)
    lo+= [-1.5]*NW; hi+=[1.5]*NW
    return np.array(lo),np.array(hi)

class Ctx:
    """Pool + band + prior predictions (labelled predictions) + oracle y."""
    def __init__(self, mu, sigma, Z128, y, lo, hi):
        self.mu=mu.astype(float); self.sigma=np.maximum(sigma.astype(float),1e-6)
        self.y=y.astype(float); self.Zn=znorm(Z128.astype(np.float32))
        self.lo,self.hi,self.target=lo,hi,(lo+hi)/2; self.width=hi-lo
        self.n=len(y)
        self.z_sigma=(self.sigma-self.sigma.mean())/(self.sigma.std()+1e-9)
        pb=ndtr((hi-self.mu)/self.sigma)-ndtr((lo-self.mu)/self.sigma)
        self.prior_frac=float(np.clip(pb.mean(),1e-4,0.9))
        q=np.percentile(self.mu,[25,75]); self.mu_iqr=max(float(q[1]-q[0]),1e-6)
        self.sigma_mean=float(self.sigma.mean())
    def in_band(self,y): return (y>=self.lo)&(y<=self.hi)

def _z(x): return (x-x.mean())/(x.std()+1e-9)

def run_campaign(ctx, budget, seed, arm, genome=None, static_params=None, log=False):
    """arm: greedy/greedy_p/ucb/static/v4/v4_shuffled/v4_zero"""
    rng=np.random.default_rng(seed)
    batch_sz=250 if budget<=2500 else 500
    queried=[]; revealed=[]; qset=np.zeros(ctx.n,bool)
    cs=dict(n=0,smu=0.,sy=0.,smumu=0.,smuy=0.)
    d=ctx.Zn.shape[1]; Gram=np.zeros((d,d)); br=np.zeros(d)
    calib_s = CHAMP['calib_strength'] if arm.startswith('v4') or arm=='static' else 0.7
    resid_lam = CHAMP['resid_lam'] if arm.startswith('v4') or arm=='static' else 1.0
    state_log=[]; param_log=[]
    def calib_ab():
        if cs['n']<50: return 1.0,0.0
        n,smu,sy=cs['n'],cs['smu'],cs['sy']; den=n*cs['smumu']-smu**2
        if den<=1e-9: return 1.0,0.0
        a=(n*cs['smuy']-smu*sy)/den; b=(sy-a*smu)/n
        return 1+calib_s*(a-1), calib_s*b
    def reveal(idx):
        idx=np.asarray(idx,int); y=ctx.y[idx]
        queried.extend(idx.tolist()); revealed.extend(y.tolist()); qset[idx]=True
        muq=ctx.mu[idx]
        cs['n']+=len(idx); cs['smu']+=muq.sum(); cs['sy']+=y.sum()
        cs['smumu']+=(muq**2).sum(); cs['smuy']+=(muq*y).sum()
        a,b=calib_ab(); resid=y-(a*muq+b); Zq=ctx.Zn[idx]
        Gram[:]+=Zq.T@Zq; br[:]+=Zq.T@resid
        return y
    def state_vec():
        n=len(queried); ry=np.array(revealed); hits=ctx.in_band(ry)
        recent=hits[-batch_sz:] if n else hits
        rmu=ctx.mu[np.array(queried)] if n else np.array([0.])
        mae=np.abs(ry-rmu).mean() if n else ctx.mu_iqr
        sp=spearmanr(rmu,ry).statistic if n>=50 else 0.5
        if not np.isfinite(sp): sp=0.0
        conc=float(np.linalg.norm(ctx.Zn[np.array(queried)].mean(0))) if n else 0.0
        s=np.array([
            2*(1-n/budget)-1,
            np.clip(np.log((recent.mean()+0.002)/(ctx.prior_frac+0.002)),-1.5,1.5),
            np.clip(np.log((hits.mean()+0.002)/(ctx.prior_frac+0.002)),-1.5,1.5),
            np.clip(mae/ctx.mu_iqr-1,-1,2),
            sp-0.5,
            np.clip(ctx.sigma_mean/ctx.mu_iqr-0.5,-1,2),
            np.clip(5*n/ctx.n-0.5,-0.5,2),
            np.clip(np.log2(ctx.width/ctx.mu_iqr),-3,1),
            np.log10(ctx.n)-4.5,
            np.log10(budget)-3.7,
            np.clip(np.log10(ctx.prior_frac/0.02),-1.5,1.5),
            np.clip((ry-rmu).mean()/ctx.mu_iqr,-1,1) if n else 0.0,
            np.clip(conc*3-0.5,-0.5,2)])
        return s
    reveal(rng.choice(ctx.n,size=min(200,budget),replace=False))
    while len(queried)<budget:
        batch=min(batch_sz,budget-len(queried)); t=len(queried)/budget
        a,b=calib_ab()
        try: delta=np.linalg.solve(Gram+resid_lam*np.eye(d),br)
        except np.linalg.LinAlgError: delta=np.zeros(d)
        mu_upd=a*ctx.mu+b+ctx.Zn@delta
        q_idx=np.array(queried); q_y=np.array(revealed)
        parents=q_idx[np.argsort(np.abs(q_y-ctx.target))[:50]]
        pc=ctx.Zn[parents].mean(0); pc/=np.linalg.norm(pc)+1e-9
        parent_sim=ctx.Zn@pc
        qc=ctx.Zn[q_idx].mean(0); qc/=np.linalg.norm(qc)+1e-9
        queried_sim=ctx.Zn@qc
        # parameters for this batch
        if arm=='greedy':
            score=-np.abs(mu_upd-ctx.target); score[qset]=-np.inf
            reveal(np.argpartition(-score,batch)[:batch]); continue
        if arm in ('greedy_p','ucb'):
            p=dict(greedy_params()); 
            if arm=='ucb': p['unc_bonus']=0.25
        elif arm=='static':
            p=dict(static_params)
        else:
            s=state_vec()
            if arm=='v4_shuffled': s=s[SHUFFLE_PERM]
            elif arm=='v4_zero': s=None
            p=decode(genome,s)
            if log:
                state_log.append(s.tolist() if s is not None else None)
                param_log.append(dict(p))
        s_t=p['sigma_scale']*np.exp(-CHAMP['sigma_decay']*t)
        mu_s=mu_upd.copy()
        if p['thompson']>0:
            mu_s=mu_s+p['thompson']*np.exp(-CHAMP['unc_decay']*t)*ctx.sigma*rng.standard_normal(ctx.n)
        sig_t=np.maximum(ctx.sigma*s_t,1e-6)
        off=p['target_offset_frac']*ctx.width
        pb=ndtr((ctx.hi-(mu_s-off))/sig_t)-ndtr((ctx.lo-(mu_s-off))/sig_t)
        score=np.log(np.maximum(pb,1e-12)) \
            + p['unc_bonus']*np.exp(-CHAMP['unc_decay']*t)*ctx.z_sigma \
            + p['a_inh']*_z(parent_sim) - p['a_nov']*_z(queried_sim)
        score[qset]=-np.inf
        picks=[]
        if p['explore_frac']>0:
            n_ex=int(round(p['explore_frac']*np.exp(-CHAMP['unc_decay']*t)*batch))
            if n_ex>0:
                near=np.abs(mu_upd-ctx.target)<2.5*ctx.sigma
                es=ctx.z_sigma-p['a_nov']*_z(queried_sim)
                es[qset|~near]=-np.inf
                ex=np.argpartition(-es,n_ex)[:n_ex]
                picks.extend(ex.tolist()); score[ex]=-np.inf
        n_main=batch-len(picks)
        if p['a_red']>0 and n_main>0:
            short=np.argpartition(-score,min(2500,ctx.n-1))[:2500]
            short=short[np.isfinite(score[short])]
            ss=score[short].copy(); alive=np.ones(len(short),bool); picked=[]
            while len(picked)<n_main and alive.any():
                take=min(50,n_main-len(picked)); cand=np.where(alive)[0]
                top=cand[np.argpartition(-ss[cand],min(take,len(cand)-1))[:take]]
                picked.extend(top.tolist()); alive[top]=False
                if alive.any():
                    cent=ctx.Zn[short[top]].mean(0); cent/=np.linalg.norm(cent)+1e-9
                    ss=ss-p['a_red']*np.maximum(ctx.Zn[short]@cent,0)/10.0
            picks.extend(short[picked].tolist())
        elif n_main>0:
            picks.extend(np.argpartition(-score,n_main)[:n_main].tolist())
        reveal(np.array(picks[:batch],int))
    ry=np.array(revealed); hits=ctx.in_band(ry)
    m={'inband_hit_rate':float(hits.mean()),'hits':int(hits.sum()),
       'mean_abs_err':float(np.abs(ry-ctx.target).mean()),
       'duplicate_queries':int(len(queried)-len(set(queried))),'budget':budget}
    for cp in (500,2000,5000,10000):
        if cp<=budget: m[f'inband_at_{cp}']=float(hits[:cp].mean())
    if log:
        m['_queried']=queried; m['_state_log']=state_log; m['_param_log']=param_log
    return m

# ------------------------------------------------------------ inner regimes
DATA=None; CONFIGS=None
def make_inner_configs(data,n_cfg,seed0):
    rng=np.random.default_rng(seed0); cfgs=[]
    for i in range(n_cfg):
        pool_n=int(rng.choice([8000,20000,40000]))
        half=float(rng.choice([0.125,0.25,0.5]))
        shrink=float(rng.choice([1.0,0.75,0.5])); noise=float(rng.choice([0.0,0.8,1.6]))
        budget=int(rng.choice([1500,2500,4000]))
        idx=rng.choice(len(data['meta_y']),size=pool_n,replace=False)
        mu=data['mu_cf'][idx].copy(); centre=np.median(mu)
        mu=centre+shrink*(mu-centre)+rng.standard_normal(pool_n)*noise
        ctx=Ctx(mu,data['sigma_meta'][idx],data['Z128_meta'][idx].astype(np.float32),
                data['meta_y'][idx],13.5-half,13.5+half)
        cfgs.append({'ctx':ctx,'budget':budget,'seed':seed0+1000+i,
                     'regime':{'pool_n':pool_n,'half':half,'shrink':shrink,'noise':noise,'budget':budget}})
    return cfgs

def _eval_one(args):
    vec,mode=args  # mode: genome/greedy/static params dict handled outside
    rates=[]
    for c in CONFIGS:
        if mode=='greedy':
            m=run_campaign(c['ctx'],c['budget'],c['seed'],arm='greedy')
        else:
            m=run_campaign(c['ctx'],c['budget'],c['seed'],arm='v4',genome=np.array(vec))
        rates.append(m['inband_hit_rate'])
    return rates

def eval_pop(pop,configs,workers=3):
    global CONFIGS; CONFIGS=configs
    with MPPool(workers) as mp:
        greedy=np.array(mp.map(_eval_one,[(None,'greedy')])[0])
        all_rates=mp.map(_eval_one,[(v.tolist(),'genome') for v in pop])
    return np.array(all_rates),greedy

def fitness(rates,greedy,pop):
    diff=rates-greedy[None,:]
    se=diff.std(1,ddof=1)/np.sqrt(diff.shape[1]) if diff.shape[1]>1 else np.zeros(len(pop))
    pen=0.0005*np.sum(pop[:,NP_:]**2,axis=1)
    return diff.mean(1)-se-pen, diff

def meta_evolve(data,smoke=False,workers=3):
    t0=time.time(); rng=np.random.default_rng(20261221)
    pop_n=8 if smoke else 20; gens=2 if smoke else 8; n_cfg=3 if smoke else 6
    lo,hi=vec_bounds()
    champ_static=np.concatenate([champ_base(),np.zeros(NW)])
    pop=[champ_static,static_vec(hand_params()),static_vec(greedy_params())]
    while len(pop)<pop_n:
        v=champ_static.copy()
        v[:NP_]+=rng.standard_normal(NP_)*0.25
        v[NP_:]=rng.standard_normal(NW)*0.45
        pop.append(np.clip(v,lo,hi))
    pop=np.array(pop); history=[]
    for gen in range(gens):
        configs=make_inner_configs(data,n_cfg,seed0=60000+gen*100)
        rates,greedy=eval_pop(pop,configs,workers)
        fits,diff=fitness(rates,greedy,pop)
        order=np.argsort(-fits)
        history.append({'gen':gen,'best_fit_pp':float(fits[order[0]]*100),
            'best_diff_pp':float(diff[order[0]].mean()*100),
            'median_diff_pp':float(np.median(diff.mean(1))*100),
            'greedy_rates':greedy.tolist(),
            'regimes':[c['regime'] for c in configs]})
        print(f"gen {gen} best_diff {diff[order[0]].mean()*100:+.3f}pp median {np.median(diff.mean(1))*100:+.3f}pp {time.time()-t0:.0f}s",flush=True)
        elites=pop[order[:4]]; children=[e.copy() for e in elites]
        while len(children)<pop_n:
            def tourney():
                cand=rng.choice(pop_n,size=3,replace=False)
                return pop[cand[np.argmax(fits[cand])]]
            p1,p2=tourney(),tourney()
            child=np.where(rng.random(NDIM)<0.5,p1,p2)
            mut=rng.random(NDIM)<0.35
            child=child+mut*rng.standard_normal(NDIM)*0.15*(hi-lo)
            children.append(np.clip(child,lo,hi))
        pop=np.array(children)
    # nested A2 -> top5 -> B
    cfg_a=make_inner_configs(data,4 if smoke else 8,seed0=88000)
    rates_a,greedy_a=eval_pop(pop,cfg_a,workers)
    fits_a,diff_a=fitness(rates_a,greedy_a,pop)
    top5=np.argsort(-fits_a)[:5]
    cfg_b=make_inner_configs(data,6 if smoke else 16,seed0=99000)
    cand_pop=np.vstack([pop[top5],champ_static[None,:]])
    rates_b,greedy_b=eval_pop(cand_pop,cfg_b,workers)
    fits_b,diff_b=fitness(rates_b,greedy_b,cand_pop)
    labels=[f'top{i}' for i in range(len(top5))]+['v2_fixed']
    nested={lab:{'fit_pp':float(fits_b[i]*100),'diff_pp':float(diff_b[i].mean()*100),
                 'rates':rates_b[i].tolist()} for i,lab in enumerate(labels)}
    champ_i=int(np.argmax(fits_b[:len(top5)]))
    print("nested B",json.dumps(nested,indent=1),flush=True)
    out={'history':history,'nested_b':nested,'champion_label':labels[champ_i],
         'champion_vec':cand_pop[champ_i].tolist(),
         'champion_base_params':decode(cand_pop[champ_i],None),
         'W':{f"{p}|{STATE_NAMES[s]}":float(cand_pop[champ_i][NP_+wi])
              for wi,(p,s) in enumerate(PAIRS)},
         'seconds':time.time()-t0,'smoke':smoke}
    with open(os.path.join(RES,'meta_evolution_smoke.json' if smoke else 'meta_evolution.json'),'w') as f:
        json.dump(out,f,indent=2)
    print("meta done",labels[champ_i],round(time.time()-t0),"s",flush=True)
    return out

# ------------------------------------------------------------ Gosai prior
def prepare_gosai():
    cache=os.path.join(RES,'gosai_prepared.npz')
    if os.path.exists(cache): print("gosai cache exists"); return
    t0=time.time(); z=np.load(os.path.join(BASE,'data/gosai/pools_stage4.npz'))
    dev_seqs=list(z['hepg2_dev_seqs']); dev_y=z['hepg2_dev_y'][:,1].astype(float)  # HepG2
    val_seqs=list(z['hepg2_val_seqs']); val_y=z['hepg2_val_y'][:,1].astype(float)
    D=3*D_BLOCK; Gram=np.zeros((D,D)); b=np.zeros(D)
    for s0 in range(0,len(dev_seqs),5000):
        Z=hashed_encode(dev_seqs[s0:s0+5000],D_BLOCK,seed=0).astype(np.float64)
        Gram+=Z.T@Z; b+=Z.T@dev_y[s0:s0+5000]
        print(f"gosai gram {s0+len(Z)}/{len(dev_seqs)} {time.time()-t0:.0f}s",flush=True)
    def predict(seqs,W):
        out=np.zeros(len(seqs))
        for s0 in range(0,len(seqs),5000):
            Z=hashed_encode(seqs[s0:s0+5000],D_BLOCK,seed=0)
            out[s0:s0+len(Z)]=Z@W
        return out
    best=None
    for lam in (0.01,0.1,1.0,10.0):
        W=np.linalg.solve(Gram+lam*np.eye(D),b)
        pv=predict(val_seqs,W); sp=spearmanr(pv,val_y).statistic
        print(f"gosai lam {lam} val spearman {sp:.4f}",flush=True)
        if best is None or sp>best[0]: best=(sp,lam,W,pv)
    sp,lam,W,pv=best
    A=np.vstack([pv,np.ones_like(pv)]).T
    cal_a,cal_b=np.linalg.lstsq(A,val_y,rcond=None)[0]
    resid=val_y-(cal_a*pv+cal_b); sigma=float(resid.std())
    print(f"gosai chosen lam {lam} spearman {sp:.4f} cal a={cal_a:.3f} b={cal_b:.3f} sigma {sigma:.3f}")
    store={'diag_json':np.array(json.dumps({'lambda':lam,'val_spearman':float(sp),
            'cal_a':float(cal_a),'cal_b':float(cal_b),'sigma_const':sigma}))}
    for name,col in [('k562',0),('sknsh',2)]:
        seqs=list(z[f'{name}_campaign_seqs']); y=z[f'{name}_campaign_y'][:,col].astype(float)
        mu=cal_a*predict(seqs,W)+cal_b
        Z128=np.zeros((len(seqs),3*D128_BLOCK),dtype=np.float32)
        for s0 in range(0,len(seqs),5000):
            Z128[s0:s0+5000]=hashed_encode(seqs[s0:s0+5000],D128_BLOCK,seed=1)
            print(f"gosai {name} z128 {s0+min(5000,len(seqs)-s0)}/{len(seqs)} {time.time()-t0:.0f}s",flush=True)
        store[f'{name}_mu']=mu; store[f'{name}_y']=y; store[f'{name}_Z128']=Z128
        store[f'{name}_sigma']=np.full(len(y),sigma)
    np.savez_compressed(cache,**store)
    print("gosai prepared",round(time.time()-t0),"s",flush=True)

# ------------------------------------------------------------ sealed test
TEST_CTX=None
def build_test_regimes(data,smoke=False):
    regimes={}
    def_ctx=lambda mu,sigma,Z,y,lo,hi: Ctx(mu,sigma,Z,y,lo,hi)
    regimes['T1_greedy_favourable']={'ctx':def_ctx(data['mu_def'],data['sigma_def'],data['Z128_def'],data['def_y'],13.25,13.75),'budget':10000,'seeds':list(range(1000,1008))}
    regimes['T3_weak_surrogate']={'ctx':None,'budget':10000,'seeds':list(range(1000,1008))}  # per-seed mu noise below
    regimes['T4_wide_band']={'ctx':def_ctx(data['mu_def'],data['sigma_def'],data['Z128_def'],data['def_y'],13.0,14.0),'budget':10000,'seeds':list(range(1000,1008))}
    regimes['T5_narrow_band']={'ctx':def_ctx(data['mu_def'],data['sigma_def'],data['Z128_def'],data['def_y'],13.375,13.625),'budget':10000,'seeds':list(range(1000,1008))}
    regimes['T6_low_budget']={'ctx':regimes['T1_greedy_favourable']['ctx'],'budget':2500,'seeds':list(range(1000,1008))}
    # T2 sparse + T3 weak built per seed in task construction (ctx variants)
    regimes['T2_sparse_pool']={'ctx':None,'budget':2500,'seeds':list(range(1000,1008))}
    gz=np.load(os.path.join(RES,'gosai_prepared.npz'))
    for name,reg in [('k562','T7_gosai_k562'),('sknsh','T8_gosai_sknsh')]:
        regimes[reg]={'ctx':Ctx(gz[f'{name}_mu'],gz[f'{name}_sigma'],gz[f'{name}_Z128'],gz[f'{name}_y'],1.10,1.20),
                      'budget':5000,'seeds':list(range(1000,1005))}
    if smoke:
        for r in regimes.values(): r['seeds']=r['seeds'][:2]; r['budget']=min(r['budget'],1000)
    return regimes

def ctx_variant(data,regime,seed):
    if regime=='T2_sparse_pool':
        rng=np.random.default_rng(seed+777)
        idx=rng.choice(len(data['def_y']),size=12000,replace=False)
        return Ctx(data['mu_def'][idx],data['sigma_def'][idx],data['Z128_def'][idx],data['def_y'][idx],13.25,13.75),idx
    if regime=='T3_weak_surrogate':
        rng=np.random.default_rng(seed+888)
        mu=data['mu_def'].copy(); centre=np.median(mu)
        mu=centre+0.55*(mu-centre)+rng.standard_normal(len(mu))*1.2
        return Ctx(mu,data['sigma_def'],data['Z128_def'],data['def_y'],13.25,13.75),np.arange(len(mu))
    return None,None

STATIC_LIB={'static_hand':hand_params(),
 'static_explore':{'sigma_scale':1.0,'unc_bonus':0.3,'a_inh':0.2,'a_nov':0.3,'a_red':1.0,'explore_frac':0.2,'thompson':0.5,'target_offset_frac':0.0},
 'static_inherit':{'sigma_scale':0.6,'unc_bonus':0.0,'a_inh':0.9,'a_nov':0.1,'a_red':0.4,'explore_frac':0.0,'thompson':0.0,'target_offset_frac':0.0}}
CHAMP_PARAMS=dict(CHAMP); CHAMP_PARAMS['target_offset_frac']=CHAMP['target_offset']/0.5
for k in list(CHAMP_PARAMS):
    if k not in PARAMS: del CHAMP_PARAMS[k]

def _test_one(task):
    regime,seed,arm,budget=task
    entry=TEST_CTX[regime]; ctx=entry['ctx']
    if ctx is None:
        ctx,idx=ctx_variant(DATA,regime,seed)
    else:
        idx=np.arange(ctx.n)
    genome=np.array(META['champion_vec']) if arm.startswith('v4') else None
    sp=None
    if arm=='v2_fixed': sp=dict(CHAMP_PARAMS); arm_run='static'
    elif arm in STATIC_LIB: sp=dict(STATIC_LIB[arm]); arm_run='static'
    else: arm_run=arm
    m=run_campaign(ctx,budget,seed,arm=arm_run,genome=genome,static_params=sp,log=True)
    queried=m.pop('_queried'); state_log=m.pop('_state_log'); param_log=m.pop('_param_log')
    m.update(regime=regime,seed=seed,arm=arm,
             queried_global=idx[np.array(queried)].tolist(),
             state_log=state_log,param_log=param_log)
    return m

META=None
def test_arms(data,meta,smoke=False,workers=3):
    global TEST_CTX,DATA,META
    DATA=data; META=meta; TEST_CTX=build_test_regimes(data,smoke)
    arms=['greedy','greedy_p','ucb','v2_fixed','v4','v4_shuffled','v4_zero']+list(STATIC_LIB)
    tasks=[]
    for regime,entry in TEST_CTX.items():
        for seed in entry['seeds']:
            for arm in arms:
                tasks.append((regime,seed,arm,entry['budget']))
    print(f"test tasks {len(tasks)}",flush=True); t0=time.time()
    with MPPool(workers) as mp:
        results=mp.map(_test_one,tasks,chunksize=2)
    for r in results:
        print(r['regime'],r['arm'],r['seed'],round(r['inband_hit_rate'],4),flush=True)
    tag='smoke' if smoke else 'full'
    with open(os.path.join(RES,f'test_metrics_{tag}.json'),'w') as f:
        json.dump(results,f)
    print("test done",round(time.time()-t0),"s",flush=True)
    return results

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('stage',choices=['prepare_gosai','meta','test','all'])
    ap.add_argument('--smoke',action='store_true'); ap.add_argument('--workers',type=int,default=3)
    args=ap.parse_args()
    if args.stage in ('prepare_gosai','all'): prepare_gosai()
    data=load_prepared()
    if args.stage in ('meta','all'): meta_evolve(data,smoke=args.smoke,workers=args.workers)
    if args.stage in ('test','all'):
        with open(os.path.join(RES,'meta_evolution_smoke.json' if args.smoke else 'meta_evolution.json')) as f:
            meta=json.load(f)
        test_arms(data,meta,smoke=args.smoke,workers=args.workers)

if __name__=='__main__': main()
