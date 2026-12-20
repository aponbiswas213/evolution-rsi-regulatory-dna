import pandas as pd, numpy as np, json, os, sys, itertools, zlib, hashlib
from math import erf, sqrt
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT=os.path.dirname(BASE)
BASES='ACGT'; HIT=0.30; BUDGET=200; INIT=20; BATCH=10
KMERS=[''.join(p) for p in itertools.product(BASES,repeat=3)]; KIDX={k:i for i,k in enumerate(KMERS)}
def feats(seq,cands):
    L=len(seq); X=np.zeros((len(cands),79))
    for n,(i,a) in enumerate(cands):
        lo,hi=max(0,i-7),min(L,i+8); w=list(seq[lo:hi]); wi=i-lo
        for s in range(len(w)-2): X[n,KIDX[''.join(w[s:s+3])]]-=1
        w2=w.copy(); w2[wi]=a
        for s in range(len(w2)-2): X[n,KIDX[''.join(w2[s:s+3])]]+=1
        X[n,64+BASES.index(seq[i])*3+[b for b in BASES if b!=seq[i]].index(a)]=1
        X[n,76]=np.mean([c in 'GC' for c in seq[lo:hi]]); X[n,77]=i/L; X[n,78]=1.0
    return X
def universe(seq): return [(i,a) for i,r in enumerate(seq) for a in BASES if a!=r]
def phi(z): return 0.5*(1+np.vectorize(erf)(z/sqrt(2)))
def dist_to(Len,marked):
    dd=np.full(Len,10**6)
    if len(marked)==0: return dd
    dd[np.unique(marked)]=0
    for i in range(1,Len): dd[i]=min(dd[i],dd[i-1]+1)
    for i in range(Len-2,-1,-1): dd[i]=min(dd[i],dd[i+1]+1)
    return dd

UNITS={}
# ---- Siraj validation units (Stage 10 protocol, Kircher prior) ----
z=np.load(f'{ROOT}/stage10_killtest/results/kircher_prior.npz')
KXtX,KXty,KSIG=z['XtX'],z['Xty'],float(z['sigma'])
split=json.load(open(f'{ROOT}/stage10_killtest/results/split_manifest.json'))
VAL_CRE=set(split['validation'])
cols=['cell_type','sat_ref_parent','sat_ref','allele','mut_pos','mut_base','is_haplo','oligomut','log2Skew']
d=pd.read_csv(f'{ROOT}/stage10_killtest/data/data/satmut/satmut.txt.gz',sep='\t',usecols=cols,low_memory=False)
d=d[d.sat_ref_parent.isin(VAL_CRE)&d.allele.isin(['R','A'])&(d.is_haplo==False)&(d.oligomut!='m0')].copy()
meta=pd.read_csv(f'{ROOT}/stage10_killtest/data/data/satmut/satmut_meta.txt',sep='\t',dtype=str)
meta_map={r.final_id[:-3]:r.sequence for r in meta.itertuples() if str(r.final_id).endswith(':m0')}
PARENTS={}
for cre,g in d.groupby('sat_ref_parent'):
    r_ref=[s for s in g.sat_ref.unique() if ':R:' in s][0]
    a_ref=[s for s in g.sat_ref.unique() if ':A:' in s][0]
    rseq=meta_map[r_ref]; alt=cre.split(':')[3]
    PARENTS[r_ref]=rseq; PARENTS[a_ref]=rseq[:99]+alt+rseq[100:]
for (cre,sat_ref,allele,cell),g in d.groupby(['sat_ref_parent','sat_ref','allele','cell_type']):
    seq=PARENTS[sat_ref]; cands=universe(seq)
    lab={(int(r.mut_pos)-1,r.mut_base):float(r.log2Skew) for r in g.itertuples()}
    y=np.array([lab.get(c,np.nan) for c in cands])
    uid=f"siraj|{cre}|{allele}|{cell}"
    UNITS[uid]=dict(uid=uid,cluster=f"siraj|{cre}",dataset='siraj',seq=seq,cands=cands,
        X=feats(seq,cands),y=y,meas=~np.isnan(y),pos=np.array([c[0] for c in cands]),
        XtX=KXtX,Xty=KXty,sigma=KSIG)
print('siraj units',len(UNITS),flush=True)
# ---- Kircher validation elements (Stage 6 protocol, leave-group-out prior) ----
kd=pd.read_csv(f'{ROOT}/stage6_saturation/data/Kircher_GRCh38_ALL.tsv',sep='\t',dtype={'Chromosome':str})
kd=kd[kd.Alt!='-'].copy()
parents=json.load(open(f'{ROOT}/stage6_saturation/data/parents_from_ref.json'))
GROUPS={'LDLR.2':'LDLR','SORT1-flip':'SORT1','SORT1.2':'SORT1','PKLR-24h':'PKLR','PKLR-48h':'PKLR',
 'TERT-GAa':'TERT','TERT-GBM':'TERT','TERT-GSc':'TERT','TERT-HEK':'TERT','ZRSh-13h2':'ZRSh','ZRSh-13':'ZRSh'}
base=lambda e:GROUPS.get(e,e)
VALID=['ZRSh-13h2','GP1BA','UC88','LDLR.2','TERT-GAa','PKLR-48h']
ELEMENTS=sorted(kd.Element.unique())
KUNI={e:universe(parents[e]['seq']) for e in ELEMENTS}
KLAB={}
for e,g in kd.groupby('Element'):
    pos_index={p:i for i,p in enumerate(parents[e]['positions'])}
    KLAB[e]={(pos_index[int(r.Position)],r.Alt):float(r.Value) for r in g.itertuples() if int(r.Position) in pos_index}
KFEAT={e:feats(parents[e]['seq'],KUNI[e]) for e in ELEMENTS}
KY={e:np.array([KLAB[e].get(c,np.nan) for c in KUNI[e]]) for e in ELEMENTS}
KMEAS={e:~np.isnan(KY[e]) for e in ELEMENTS}
for e in VALID:
    Xs=[];ys=[]
    for e2 in ELEMENTS:
        if base(e2)==base(e): continue
        m=KMEAS[e2]; Xs.append(KFEAT[e2][m]); ys.append(KY[e2][m])
    X=np.vstack(Xs); y=np.concatenate(ys); XtX=X.T@X; Xty=X.T@y
    w=np.linalg.solve(XtX+10*np.eye(79),Xty)
    idx=np.random.default_rng(1).choice(len(y),20000,replace=False)
    sigma=float(np.std(y[idx]-X[idx]@w))
    uid=f"kircher|{e}"
    UNITS[uid]=dict(uid=uid,cluster=uid,dataset='kircher',seq=parents[e]['seq'],cands=KUNI[e],
        X=KFEAT[e],y=KY[e],meas=KMEAS[e],pos=np.array([c[0] for c in KUNI[e]]),
        XtX=XtX,Xty=Xty,sigma=sigma)
    print('kircher prior',e,'sigma',round(sigma,3),flush=True)
print('total units',len(UNITS),'clusters',len(set(u['cluster'] for u in UNITS.values())),flush=True)

def fit_logistic(Xf,yf,theta0,tau):
    theta=theta0.copy()
    for _ in range(25):
        z=Xf@theta; p=1/(1+np.exp(-np.clip(z,-30,30)))
        g=Xf.T@(yf-p)-tau*(theta-theta0)
        W=p*(1-p)+1e-9
        H=(Xf*W[:,None]).T@Xf+tau*np.eye(4)
        step=np.linalg.solve(H,g); theta=theta+step
        if np.max(np.abs(step))<1e-8: break
    return theta
def loglik(Xf,yf,theta):
    z=np.clip(Xf@theta,-30,30)
    return float(np.sum(yf*z-np.logaddexp(0,z)))
def clip_theta(theta):
    t=theta.copy(); t[0]=np.clip(t[0],0.2,3.0); t[1:]=np.clip(t[1:],-0.5,1.5); return t

def run_campaign(u,arm,seed):
    # arm: dict label,G,O,S,tau,eta
    rng=np.random.default_rng(zlib.crc32(f"{u['uid']}|{seed}".encode()))
    X,y,meas,pos=u['X'],u['y'],u['meas'],u['pos']; Len=len(u['seq']); sigma=u['sigma']
    init=rng.choice(np.where(meas)[0],INIT,replace=False)
    queried=list(init); qmask=np.zeros(len(y),bool); qmask[init]=True
    ledger=[dict(cluster=u['cluster'],unit=u['uid'],dataset=u['dataset'],arm=arm['label'],seed=seed,
        order=n+1,idx=int(qi),pos=int(pos[qi]),alt=u['cands'][qi][1],value=float(y[qi]),
        hit=int(y[qi]>=HIT),operator='init') for n,qi in enumerate(init)]
    theta0=np.array([1.0,0.47,0.38,0.41]) if arm['G'] else np.array([1.0,0.0,0.0,0.0])
    theta=theta0.copy(); sharp=0.40 if arm['G'] else 1.0
    mix0=np.array([.6,.2,.1,.05,.05]); alpha=1+20*mix0; beta=1+20*(1-mix0)*0.2
    fit_X=[]; fit_y=[]; adoptions=0; rollbacks=0; theta_traj=[]
    arangeL=np.arange(Len)
    while len(queried)<BUDGET:
        rev=np.array([q for q in queried if meas[q]]); Xr,yr=X[rev],y[rev]
        w=np.linalg.solve(u['XtX']+20*(Xr.T@Xr)+10*np.eye(79),u['Xty']+20*(Xr.T@yr))
        mu=X@w; p_s=1-phi((HIT-mu)/(sigma*sharp))
        rev_hits=rev[y[rev]>=HIT]; top_rev=rev[np.argsort(-y[rev])[:10]]
        hit_centers=pos[rev_hits] if len(rev_hits) else pos[top_rev]
        d_hit=dist_to(Len,hit_centers); d_rev=dist_to(Len,pos[rev])
        inh=np.exp(-d_hit[pos]/15.0); nov=np.minimum(1.0,d_rev[pos]/50.0)
        hotspot=d_hit[pos]<=15; pos_mask=np.isin(pos,pos[top_rev])
        qc=np.bincount(pos[queried],minlength=Len)
        wins=[(qc[i:i+50].sum(),i) for i in range(0,max(1,Len-49),25)]; lo=min(wins)[1]
        op_masks=[np.ones(len(y),bool),hotspot,pos_mask,(pos>=lo)&(pos<lo+50),None]
        red_pos=np.zeros(Len)
        for _ in range(min(BATCH,BUDGET-len(queried))):
            avail=(~qmask)&meas
            comp=np.column_stack([p_s,inh,nov,-red_pos[pos]])
            score=comp@theta
            def pick(mask):
                idx=np.where(mask)[0]
                if len(idx)==0: idx=np.where(avail)[0]
                return int(idx[np.argmax(score[idx]+rng.normal(0,1e-9,len(idx)))])
            if arm['S']=='greedy':
                qi=pick(avail); op_name='greedy'
            else:
                op=int(np.argmax(rng.beta(alpha,beta)))
                if op==4: qi=int(rng.choice(np.where(avail)[0]))
                else: qi=pick(avail&op_masks[op])
                op_name=f'O{op+1}'
                if y[qi]>=HIT: alpha[op]+=1
                else: beta[op]+=1
            assert not qmask[qi] and meas[qi]
            qmask[qi]=True; queried.append(qi)
            red_pos+=np.exp(-np.abs(arangeL-pos[qi])/10.0)
            fit_X.append(comp[qi]); fit_y.append(int(y[qi]>=HIT))
            ledger.append(dict(cluster=u['cluster'],unit=u['uid'],dataset=u['dataset'],arm=arm['label'],
                seed=seed,order=len(queried),idx=int(qi),pos=int(pos[qi]),alt=u['cands'][qi][1],
                value=float(y[qi]),hit=int(y[qi]>=HIT),operator=op_name))
        if arm['O']:
            Xf=np.array(fit_X); yf=np.array(fit_y,dtype=float); h=len(yf)//2
            theta_half=fit_logistic(Xf[:h],yf[:h],theta0,arm['tau'])
            if loglik(Xf[h:],yf[h:],theta_half)>loglik(Xf[h:],yf[h:],theta):
                theta_full=fit_logistic(Xf,yf,theta0,arm['tau'])
                theta=clip_theta(theta+arm['eta']*(theta_full-theta)); adoptions+=1
            else: rollbacks+=1
            theta_traj.append(theta.tolist())
    hits=np.array([r['hit'] for r in ledger]); vals=[r['value'] for r in ledger]
    return dict(cluster=u['cluster'],unit=u['uid'],dataset=u['dataset'],arm=arm['label'],seed=seed,
        hit_rate=float(hits.mean()),hits=int(hits.sum()),mean_value=float(np.mean(vals)),
        best=float(np.max(vals)),theta_final=theta.tolist(),adoptions=adoptions,rollbacks=rollbacks,
        theta_traj=theta_traj),ledger

def arms_list():
    arms=[]
    for G in (0,1):
        for O in (0,1):
            for S in ('greedy','thompson'):
                arms.append(dict(label=f'G{G}O{O}{S}',G=G,O=O,S=S,tau=10.0,eta=0.5))
    for tau in (2.0,10.0,50.0):
        for eta in (0.25,0.5,1.0):
            if tau==10.0 and eta==0.5: continue
            arms.append(dict(label=f'online_tau{tau:g}_eta{eta:g}',G=1,O=1,S='greedy',tau=tau,eta=eta))
    return arms

if __name__=='__main__':
    mode=sys.argv[1]; os.makedirs(f'{BASE}/results',exist_ok=True)
    if mode=='smoke':
        u=sorted(UNITS.values(),key=lambda x:x['uid'])[0]
        for arm in arms_list():
            r,l=run_campaign(u,arm,0); print(arm['label'],r['hit_rate'],r['adoptions'],r['rollbacks'],[round(t,3) for t in r['theta_final']])
    elif mode=='full':
        from multiprocessing import Pool
        def work(uid):
            u=UNITS[uid]; res=[];led=[]
            for arm in arms_list():
                for s in (0,1,2):
                    r,l=run_campaign(u,arm,s); res.append(r); led+=l
            return uid,res,led
        res=[];led=[]
        with Pool(4) as pool:
            for uid,r,l in pool.imap_unordered(work,sorted(UNITS.keys())):
                res+=r; led+=l; print(uid,'done',flush=True)
        json.dump(res,open(f'{BASE}/results/full.json','w'),indent=1)
        pd.DataFrame(led).to_csv(f'{BASE}/results/ledger_full.tsv.gz',sep='\t',index=False,compression='gzip')
        print('FULL DONE',len(res),len(led))
