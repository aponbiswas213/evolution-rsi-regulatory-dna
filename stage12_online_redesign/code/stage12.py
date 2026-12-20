import numpy as np, json, os, sys, zlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'stage11_factorial','code'))
import stage11 as S
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THETA0=np.array([1.0,0.47,0.38,0.41])

def sig(z): return 1/(1+np.exp(-np.clip(z,-30,30)))
def profile_loglik(z,y):
    # fit intercept a for sigmoid(a+z), return max loglik
    a=0.0
    for _ in range(30):
        p=sig(a+z); g=np.sum(y-p); h=np.sum(p*(1-p))+1e-9; step=g/h; a+=step
        if abs(step)<1e-10: break
    zz=a+z; return float(np.sum(y*zz-np.logaddexp(0,zz))),a

def fit_sign(Xf,yf,tau=10.0):
    theta=THETA0.copy(); a=-1.0
    for _ in range(50):
        p=sig(a+Xf@theta)
        g=Xf.T@(yf-p)-tau*(theta-THETA0); ga=np.sum(yf-p)
        W=p*(1-p)+1e-9; H=(Xf*W[:,None]).T@Xf+tau*np.eye(4)
        theta=theta+np.linalg.solve(H,g); a+=ga/(np.sum(W)+1e-9)
        theta[0]=np.clip(theta[0],0.2,3.0); theta[1:]=np.clip(theta[1:],0.0,1.5)
    return theta

def run(u,arm,seed):
    rng=np.random.default_rng(zlib.crc32(f"{u['uid']}|{seed}".encode()))
    X,y,meas,pos=u['X'],u['y'],u['meas'],u['pos']; Len=len(u['seq']); sigma=u['sigma']
    init=rng.choice(np.where(meas)[0],S.INIT,replace=False)
    queried=list(init); qmask=np.zeros(len(y),bool); qmask[init]=True
    ledger=[]; explore=[]  # (comp,hit) unbiased points; comp filled at init below approx p only later
    # init exploration comps computed in first batch loop via stored idx
    init_idx=list(init)
    for n,qi in enumerate(init):
        ledger.append(dict(cluster=u['cluster'],unit=u['uid'],dataset=u['dataset'],arm=arm['label'],seed=seed,
            order=n+1,idx=int(qi),pos=int(pos[qi]),alt=u['cands'][qi][1],value=float(y[qi]),
            hit=int(y[qi]>=S.HIT),operator='init',propensity=float(S.INIT/meas.sum()),explore=1))
    theta=THETA0.copy(); temp=1.0; sharp=0.40
    mix0=np.array([.6,.2,.1,.05,.05]); alpha=1+20*mix0; beta=1+20*(1-mix0)*0.2
    queried_X=[]; queried_y=[]; adoptions=0; updates=0; traj=[]
    arangeL=np.arange(Len); eps=arm.get('eps',0.0)
    while len(queried)<S.BUDGET:
        rev=np.array([q for q in queried if meas[q]]); Xr,yr=X[rev],y[rev]
        w=np.linalg.solve(u['XtX']+20*(Xr.T@Xr)+10*np.eye(79),u['Xty']+20*(Xr.T@yr))
        mu=X@w; p_s=1-S.phi((S.HIT-mu)/(sigma*sharp))
        rev_hits=rev[y[rev]>=S.HIT]; top_rev=rev[np.argsort(-y[rev])[:10]]
        hit_centers=pos[rev_hits] if len(rev_hits) else pos[top_rev]
        d_hit=S.dist_to(Len,hit_centers); d_rev=S.dist_to(Len,pos[rev])
        inh=np.exp(-d_hit[pos]/15.0); nov=np.minimum(1.0,d_rev[pos]/50.0)
        hotspot=d_hit[pos]<=15; pos_mask=np.isin(pos,pos[top_rev])
        qc=np.bincount(pos[queried],minlength=Len)
        wins=[(qc[i:i+50].sum(),i) for i in range(0,max(1,Len-49),25)]; lo=min(wins)[1]
        op_masks=[np.ones(len(y),bool),hotspot,pos_mask,(pos>=lo)&(pos<lo+50),None]
        red_pos=np.zeros(Len)
        # seed exploration comps from init once
        if init_idx:
            for qi in init_idx:
                explore.append((np.array([p_s[qi],inh[qi],nov[qi],0.0]),int(y[qi]>=S.HIT)))
            init_idx=[]
        for _ in range(min(S.BATCH,S.BUDGET-len(queried))):
            avail=(~qmask)&meas; navail=int(avail.sum())
            comp=np.column_stack([p_s,inh,nov,-red_pos[pos]])
            score=temp*(comp@theta)
            def pick(mask):
                idx=np.where(mask)[0]
                if len(idx)==0: idx=np.where(avail)[0]
                return int(idx[np.argmax(score[idx]+rng.normal(0,1e-9,len(idx)))])
            is_explore=0; prop=np.nan
            if eps>0 and rng.random()<eps:
                qi=int(rng.choice(np.where(avail)[0])); op_name='explore'; is_explore=1; prop=eps/navail
            else:
                op=int(np.argmax(rng.beta(alpha,beta)))
                if op==4: qi=int(rng.choice(np.where(avail)[0]))
                else: qi=pick(avail&op_masks[op])
                op_name=f'O{op+1}'
                if y[qi]>=S.HIT: alpha[op]+=1
                else: beta[op]+=1
            assert not qmask[qi] and meas[qi]
            qmask[qi]=True; queried.append(qi)
            red_pos+=np.exp(-np.abs(arangeL-pos[qi])/10.0)
            queried_X.append(comp[qi]); queried_y.append(int(y[qi]>=S.HIT))
            if is_explore: explore.append((comp[qi].copy(),int(y[qi]>=S.HIT)))
            ledger.append(dict(cluster=u['cluster'],unit=u['uid'],dataset=u['dataset'],arm=arm['label'],
                seed=seed,order=len(queried),idx=int(qi),pos=int(pos[qi]),alt=u['cands'][qi][1],
                value=float(y[qi]),hit=int(y[qi]>=S.HIT),operator=op_name,propensity=float(prop) if is_explore else np.nan,explore=is_explore))
        # adaptation
        kind=arm['kind']
        if kind!='frozen':
            if kind=='sign_queried':
                Xf=np.array(queried_X); yf=np.array(queried_y,float)
            else:
                Xf=np.array([e[0] for e in explore]); yf=np.array([e[1] for e in explore],float)
            updates+=1
            if kind=='scalar_temp':
                base=Xf@THETA0; best=(profile_loglik(base*temp,yf)[0]-(np.log(temp)**2)/(2*0.25),temp)
                for T in np.exp(np.linspace(np.log(0.5),np.log(2.0),25)):
                    ll=profile_loglik(base*T,yf)[0]-(np.log(T)**2)/(2*0.25)
                    if ll>best[0]: best=(ll,float(T))
                if best[1]!=temp: adoptions+=1
                temp=best[1]
            elif kind=='scalar_red':
                best=None
                for wr in np.linspace(0,1.0,21):
                    th=THETA0.copy(); th[3]=wr
                    ll=profile_loglik(Xf@th,yf)[0]-((wr-THETA0[3])**2)/(2*0.25)
                    if best is None or ll>best[0]: best=(ll,wr)
                if abs(best[1]-theta[3])>1e-9: adoptions+=1
                theta=THETA0.copy(); theta[3]=best[1]
            elif kind in ('sign_explore','sign_queried'):
                new=fit_sign(Xf,yf,tau=arm.get('tau',10.0))
                # OPE gate: exploration loglik must improve (for queried arm use explore too)
                Xe=np.array([e[0] for e in explore]); ye=np.array([e[1] for e in explore],float)
                if profile_loglik(Xe@new,ye)[0]>=profile_loglik(Xe@theta,ye)[0]:
                    theta=new; adoptions+=1
            traj.append(dict(theta=theta.tolist(),temp=temp))
    hits=np.array([r['hit'] for r in ledger])
    return dict(cluster=u['cluster'],unit=u['uid'],dataset=u['dataset'],arm=arm['label'],seed=seed,
        hit_rate=float(hits.mean()),hits=int(hits.sum()),theta_final=theta.tolist(),temp_final=temp,
        adoptions=adoptions,updates=updates,n_explore=int(sum(r['explore'] for r in ledger)),
        init_hit_rate=float(np.mean([r['hit'] for r in ledger[:S.INIT]])),traj=traj),ledger

ARMS=[
 dict(label='frozen_thompson',kind='frozen',eps=0.0),
 dict(label='scalar_temp_eps05',kind='scalar_temp',eps=0.05),
 dict(label='scalar_temp_eps10',kind='scalar_temp',eps=0.10),
 dict(label='scalar_red_eps10',kind='scalar_red',eps=0.10),
 dict(label='sign_explore_eps10',kind='sign_explore',eps=0.10,tau=10.0),
 dict(label='sign_explore_eps10_tau50',kind='sign_explore',eps=0.10,tau=50.0),
 dict(label='sign_explore_eps10_tau2',kind='sign_explore',eps=0.10,tau=2.0),
 dict(label='sign_queried',kind='sign_queried',eps=0.10,tau=10.0),
]
if __name__=='__main__':
    import pandas as pd
    mode=sys.argv[1]; os.makedirs(f'{BASE}/results',exist_ok=True)
    if mode=='smoke':
        u=sorted(S.UNITS.values(),key=lambda x:x['uid'])[0]
        for arm in ARMS:
            r,l=run(u,arm,0); print(arm['label'],round(r['hit_rate'],3),r['adoptions'],[round(t,3) for t in r['theta_final']],round(r['temp_final'],3),r['n_explore'])
    elif mode=='full':
        from multiprocessing import Pool
        def work(uid):
            u=S.UNITS[uid]; res=[];led=[]
            for arm in ARMS:
                for s in (0,1,2):
                    r,l=run(u,arm,s); res.append(r); led+=l
            return uid,res,led
        res=[];led=[]
        with Pool(4) as pool:
            for uid,r,l in pool.imap_unordered(work,sorted(S.UNITS.keys())):
                res+=r; led+=l; print(uid,'done',flush=True)
        json.dump(res,open(f'{BASE}/results/full.json','w'),indent=1)
        pd.DataFrame(led).to_csv(f'{BASE}/results/ledger_full.tsv.gz',sep='\t',index=False,compression='gzip')
        print('FULL DONE',len(res),len(led))
