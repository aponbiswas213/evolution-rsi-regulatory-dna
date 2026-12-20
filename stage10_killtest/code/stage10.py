import pandas as pd, numpy as np, json, os, sys, itertools, zlib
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
# Kircher prior (all SNVs, frozen)
def kircher_prior():
    cache=f'{BASE}/results/kircher_prior.npz'
    if os.path.exists(cache):
        z=np.load(cache); return z['XtX'],z['Xty'],float(z['sigma']),int(z['n'])
    d=pd.read_csv(f'{ROOT}/stage6_saturation/data/Kircher_GRCh38_ALL.tsv',sep='\t',dtype={'Chromosome':str})
    d=d[d.Alt!='-']; parents=json.load(open(f'{ROOT}/stage6_saturation/data/parents_from_ref.json'))
    Xs=[];ys=[]
    for e,g in d.groupby('Element'):
        seq=parents[e]['seq']; pos_index={p:i for i,p in enumerate(parents[e]['positions'])}
        cands=[];yy=[]
        for r in g.itertuples():
            if int(r.Position) in pos_index:
                cands.append((pos_index[int(r.Position)],r.Alt)); yy.append(float(r.Value))
        Xs.append(feats(seq,cands)); ys.append(np.array(yy))
    X=np.vstack(Xs); y=np.concatenate(ys); XtX=X.T@X; Xty=X.T@y
    w=np.linalg.solve(XtX+10*np.eye(79),Xty)
    idx=np.random.default_rng(1).choice(len(y),20000,replace=False)
    sigma=float(np.std(y[idx]-X[idx]@w))
    np.savez(cache,XtX=XtX,Xty=Xty,sigma=sigma,n=len(y))
    print('kircher prior n',len(y),'sigma',sigma,flush=True)
    return XtX,Xty,sigma,len(y)
XtX0,Xty0,SIGMA,PRIOR_N=kircher_prior()
# Siraj primary data
cols=['cell_type','sat_ref_parent','sat_ref','allele','mut_pos','mut_base','is_haplo','oligomut','log2Skew']
d=pd.read_csv(f'{BASE}/data/data/satmut/satmut.txt.gz',sep='\t',usecols=cols,low_memory=False)
final128=set(pd.read_csv(f'{BASE}/data/data/satmut/satmut_final_128elements.txt',sep='\t').sat_ref_parent)
d=d[d.sat_ref_parent.isin(final128)&d.allele.isin(['R','A'])&(d.is_haplo==False)&(d.oligomut!='m0')].copy()
meta=pd.read_csv(f'{BASE}/data/data/satmut/satmut_meta.txt',sep='\t',dtype=str)
meta_map={r.final_id[:-3]:r.sequence for r in meta.itertuples() if str(r.final_id).endswith(':m0')}
# parent seq per sat_ref: R from meta; A = R with centre (pos100, index99) -> alt allele from CRE id
PARENTS={}
for cre,g in d.groupby('sat_ref_parent'):
    r_ref=[s for s in g.sat_ref.unique() if ':R:' in s][0]
    a_ref=[s for s in g.sat_ref.unique() if ':A:' in s][0]
    rseq=meta_map[r_ref]; alt=cre.split(':')[3]
    aseq=rseq[:99]+alt+rseq[100:]
    PARENTS[r_ref]=rseq; PARENTS[a_ref]=aseq
UNITS={}
for (cre,sat_ref,allele,cell),g in d.groupby(['sat_ref_parent','sat_ref','allele','cell_type']):
    seq=PARENTS[sat_ref]; cands=universe(seq)
    lab={(int(r.mut_pos)-1,r.mut_base):float(r.log2Skew) for r in g.itertuples()}
    y=np.array([lab.get(c,np.nan) for c in cands])
    uid=f"{cre}|{allele}|{cell}"
    UNITS[uid]=dict(uid=uid,cre=cre,sat_ref=sat_ref,allele=allele,cell=cell,seq=seq,cands=cands,
                    X=feats(seq,cands),y=y,meas=~np.isnan(y),pos=np.array([c[0] for c in cands]))
print('units',len(UNITS),'cres',len(set(u['cre'] for u in UNITS.values())),flush=True)
def phi(z): return 0.5*(1+np.vectorize(erf)(z/sqrt(2)))
def dist_to(Len,marked):
    dd=np.full(Len,10**6)
    if len(marked)==0: return dd
    dd[np.unique(marked)]=0
    for i in range(1,Len): dd[i]=min(dd[i],dd[i-1]+1)
    for i in range(Len-2,-1,-1): dd[i]=min(dd[i],dd[i+1]+1)
    return dd
def run_campaign(u,arm,seed):
    rng=np.random.default_rng(zlib.crc32(f"{u['uid']}|{seed}".encode()))
    X,y,meas,pos=u['X'],u['y'],u['meas'],u['pos']; Len=len(u['seq'])
    init=rng.choice(np.where(meas)[0],INIT,replace=False)
    queried=list(init); qmask=np.zeros(len(y),bool); qmask[init]=True
    ledger=[dict(cre=u['cre'],unit=u['uid'],allele=u['allele'],cell=u['cell'],arm=arm,seed=seed,order=n+1,
        idx=int(qi),pos=int(pos[qi]),alt=u['cands'][qi][1],value=float(y[qi]),hit=int(y[qi]>=HIT),
        operator='init',generated=0,measured=1) for n,qi in enumerate(init)]
    mix0=np.array([.6,.2,.1,.05,.05]); alpha=1+20*mix0; beta=1+20*(1-mix0)*0.2
    op_counts=np.zeros(5); op_hits=np.zeros(5); gen_total=0; gen_meas=0; slot=0
    while len(queried)<BUDGET:
        rev=np.array([q for q in queried if meas[q]]); Xr,yr=X[rev],y[rev]
        w=np.linalg.solve(XtX0+20*(Xr.T@Xr)+10*np.eye(79),Xty0+20*(Xr.T@yr))
        mu=X@w; p_hit=1-phi((HIT-mu)/SIGMA); p_sharp=1-phi((HIT-mu)/(SIGMA*0.40))
        rev_hits=rev[y[rev]>=HIT]; top_rev=rev[np.argsort(-y[rev])[:10]]
        hit_centers=pos[rev_hits] if len(rev_hits) else pos[top_rev]
        d_hit=dist_to(Len,hit_centers); d_rev=dist_to(Len,pos[rev])
        genome_base=p_sharp+0.47*np.exp(-d_hit[pos]/15.0)+0.38*np.minimum(1.0,d_rev[pos]/50.0)
        hotspot=d_hit[pos]<=15; pos_mask=np.isin(pos,pos[top_rev])
        qc=np.bincount(pos[queried],minlength=Len)
        wins=[(qc[i:i+50].sum(),i) for i in range(0,max(1,Len-49),25)]; lo=min(wins)[1]
        op_masks=[np.ones(len(y),bool),hotspot,pos_mask,(pos>=lo)&(pos<lo+50),None]
        batch_pos=[]
        for _ in range(min(BATCH,BUDGET-len(queried))):
            avail=~qmask; avail_meas=avail&meas
            red=np.zeros(Len)
            for bp in batch_pos: red+=np.exp(-np.abs(np.arange(Len)-bp)/10.0)
            genome=genome_base-0.41*red[pos]
            op_name=arm; generated=0
            def pick(mask,score):
                idx=np.where(mask)[0]
                if len(idx)==0: idx=np.where(avail)[0]
                return int(idx[np.argmax(score[idx]+rng.normal(0,1e-9,len(idx)))])
            if arm=='greedyP': qi=pick(avail_meas,p_hit)
            elif arm=='random_pool': qi=int(rng.choice(np.where(avail_meas)[0]))
            elif arm=='v2_frozen': qi=pick(avail_meas,genome)
            elif arm=='hybrid_frozen':
                if slot%2==0:
                    qi=pick(avail&(hotspot|pos_mask),genome); generated=1; op_name='operator_local'
                    gen_total+=1; gen_meas+=int(meas[qi])
                else: qi=pick(avail_meas,genome); op_name='global'
                slot+=1
            elif arm=='thompson_original':
                generated=1; op=int(np.argmax(rng.beta(alpha,beta)))
                if op==4: qi=int(rng.choice(np.where(avail)[0]))
                else: qi=pick(avail&op_masks[op],p_hit)
                op_name=f'O{op+1}'; op_counts[op]+=1
                hit=int(meas[qi] and y[qi]>=HIT); op_hits[op]+=hit
                if hit: alpha[op]+=1
                else: beta[op]+=1
                gen_total+=1; gen_meas+=int(meas[qi])
            else: raise ValueError(arm)
            assert not qmask[qi]
            qmask[qi]=True; queried.append(qi); batch_pos.append(int(pos[qi]))
            ledger.append(dict(cre=u['cre'],unit=u['uid'],allele=u['allele'],cell=u['cell'],arm=arm,seed=seed,
                order=len(queried),idx=int(qi),pos=int(pos[qi]),alt=u['cands'][qi][1],
                value=(float(y[qi]) if meas[qi] else None),hit=int(meas[qi] and y[qi]>=HIT),
                operator=op_name,generated=generated,measured=int(meas[qi])))
    hits=np.array([r['hit'] for r in ledger]); vals=[r['value'] for r in ledger if r['value'] is not None]
    return dict(cre=u['cre'],unit=u['uid'],allele=u['allele'],cell=u['cell'],arm=arm,seed=seed,
        hit_rate=float(hits.mean()),hits=int(hits.sum()),mean_value=float(np.mean(vals)),best=float(np.max(vals)),
        gen_total=int(gen_total),gen_meas=int(gen_meas),op_counts=op_counts.tolist(),op_hits=op_hits.tolist()),ledger
def run(cres,arms,seeds):
    units=[u for u in UNITS.values() if u['cre'] in set(cres)]
    res=[];led=[]
    for u in sorted(units,key=lambda x:x['uid']):
        for arm in arms:
            for s in seeds:
                r,l=run_campaign(u,arm,s); res.append(r); led+=l
        print(u['uid'],'done',flush=True)
    return res,led
if __name__=='__main__':
    mode=sys.argv[1]; split=json.load(open(f'{BASE}/results/split_manifest.json'))
    os.makedirs(f'{BASE}/results',exist_ok=True)
    if mode=='smoke':
        u=sorted([x for x in UNITS.values() if x['cre']==split['validation'][0]],key=lambda x:x['uid'])[0]
        for arm in ['greedyP','v2_frozen','hybrid_frozen','thompson_original','random_pool']:
            r,l=run_campaign(u,arm,0); print(arm,r)
    elif mode=='pilot':
        res,led=run(split['validation'],['greedyP','v2_frozen','hybrid_frozen','thompson_original','random_pool'],[0,1,2])
        json.dump(res,open(f'{BASE}/results/pilot.json','w'),indent=1)
        pd.DataFrame(led).to_csv(f'{BASE}/results/ledger_pilot.tsv.gz',sep='\t',index=False,compression='gzip')
        print('PILOT DONE',len(res),len(led))
    elif mode=='test':
        res,led=run(split['test'],['greedyP','v2_frozen','hybrid_frozen','thompson_original'],[0,1,2])
        json.dump(res,open(f'{BASE}/results/test.json','w'),indent=1)
        pd.DataFrame(led).to_csv(f'{BASE}/results/ledger_test.tsv.gz',sep='\t',index=False,compression='gzip')
        print('TEST DONE',len(res),len(led))
