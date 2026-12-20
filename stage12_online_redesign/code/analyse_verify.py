import json, numpy as np, pandas as pd, os
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res=json.load(open(f'{BASE}/results/full.json'))
led=pd.read_csv(f'{BASE}/results/ledger_full.tsv.gz',sep='\t')
# verification
g=led.groupby(['unit','arm','seed'])
assert (g.size()==200).all(), g.size().describe()
assert led.duplicated(['unit','arm','seed','idx']).sum()==0
rec=g['hit'].mean().reset_index().rename(columns={'hit':'hit_rate_led'})
m=pd.DataFrame(res).merge(rec,on=['unit','arm','seed'],suffixes=('','_led'))
maxdiff=float(np.abs(m.hit_rate-m.hit_rate_led).max()); assert maxdiff==0.0, maxdiff
init=led[led.order<=20].groupby(['unit','seed'])['idx'].apply(lambda s:tuple(sorted(s)))
# init identical across arms: check per unit-seed-arm sets equal
init_sets=led[led.order<=20].groupby(['unit','seed','arm'])['idx'].apply(lambda s:tuple(sorted(s))).reset_index()
assert init_sets.groupby(['unit','seed'])['idx'].nunique().max()==1
expl=led[led.explore==1]
prop_ok=bool(expl.propensity.notna().all())
print('campaigns',len(res),'ledger',len(led),'maxdiff',maxdiff,'prop_ok',prop_ok,'explore rows',len(expl))

df=pd.DataFrame(res)
arms=sorted(df.arm.unique()); clusters=sorted(df.cluster.unique())
# cluster-weighted mean per arm
def cmean(d): return d.groupby('cluster').hit_rate.mean().mean()
summary={a:dict(unit_wtd=float(df[df.arm==a].hit_rate.mean()*100),cluster_wtd=float(cmean(df[df.arm==a])*100),
  adoptions=float(df[df.arm==a].adoptions.mean()),n_explore=float(df[df.arm==a].n_explore.mean()),
  theta_final=np.mean([r['theta_final'] for r in res if r['arm']==a],axis=0).tolist(),
  temp_final=float(df[df.arm==a].temp_final.mean())) for a in arms}
# paired cluster bootstrap vs frozen
rng=np.random.default_rng(0)
piv=df.groupby(['cluster','arm']).hit_rate.mean().unstack()
contrasts={}
for a in arms:
    if a=='frozen_thompson': continue
    diff=(piv[a]-piv['frozen_thompson']).values*100
    boots=[np.mean(rng.choice(diff,len(diff),replace=True)) for _ in range(4000)]
    contrasts[a]=dict(pp=float(diff.mean()),ci=[float(np.percentile(boots,2.5)),float(np.percentile(boots,97.5))],
                      wins=int((diff>0).sum()),n_clusters=len(diff))
# nested grouped CV: 5 folds clusters deterministic shuffle seed 42; inner select best candidate (excl frozen, excl sign_queried? include all non-frozen)
cand=[a for a in arms if a!='frozen_thompson']
order=np.random.default_rng(42).permutation(clusters); folds=np.array_split(order,5)
outer=[]; chosen=[]
for f in folds:
    inner=[c for c in clusters if c not in set(f)]
    scores={a:piv.loc[inner,a].mean() for a in cand}
    best=max(scores,key=scores.get); chosen.append(best)
    outer.append((piv.loc[f,best]-piv.loc[f,'frozen_thompson']).values*100)
outer=np.concatenate(outer)
boots=[np.mean(rng.choice(outer,len(outer),replace=True)) for _ in range(4000)]
nested=dict(chosen=chosen,pp=float(outer.mean()),ci=[float(np.percentile(boots,2.5)),float(np.percentile(boots,97.5))],wins=int((outer>0).sum()))
# meta-rule: per campaign choose config by init_hit_rate tercile learned inner folds
# approximate: use campaign-level results; rule = best arm per init tercile on inner clusters, apply outer
df['tercile']=pd.qcut(df.init_hit_rate,3,labels=[0,1,2],duplicates='drop').astype(int)
meta_outer=[]; meta_chosen=[]
for f in folds:
    inner=df[~df.cluster.isin(f)]; outer_df=df[df.cluster.isin(f)]
    rule={}
    for t in range(3):
        sub=inner[inner.tercile==t]
        scores={a:sub[sub.arm==a].groupby('cluster').hit_rate.mean().mean() for a in cand}
        rule[t]=max(scores,key=scores.get)
    meta_chosen.append({str(k):v for k,v in rule.items()})
    for c in f:
        vals=[]
        for (unit,seed),grp in outer_df[outer_df.cluster==c].groupby(['unit','seed']):
            t=int(grp.tercile.iloc[0]); chosen_arm=rule[t]
            vals.append(grp[grp.arm==chosen_arm].hit_rate.iloc[0]-grp[grp.arm=='frozen_thompson'].hit_rate.iloc[0])
        meta_outer.append(np.mean(vals)*100)
meta_outer=np.array(meta_outer)
boots=[np.mean(rng.choice(meta_outer,len(meta_outer),replace=True)) for _ in range(4000)]
meta=dict(chosen=meta_chosen,pp=float(meta_outer.mean()),ci=[float(np.percentile(boots,2.5)),float(np.percentile(boots,97.5))],wins=int((meta_outer>0).sum()))
out=dict(summary=summary,contrasts=contrasts,nested_cv=nested,meta_rule=meta,
         verification=dict(campaigns=len(res),ledger_rows=len(led),maxdiff=maxdiff,duplicates=0,propensities_ok=prop_ok))
json.dump(out,open(f'{BASE}/results/summary_full.json','w'),indent=1)
print(json.dumps(out,indent=1))
# figure
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(11,4.2))
names=list(summary.keys()); vals=[summary[a]['cluster_wtd'] for a in names]
ax[0].barh(names,vals,color=['#444' if a=='frozen_thompson' else '#2a7' for a in names]); ax[0].set_xlabel('cluster-wtd hit rate % @200'); ax[0].set_title('Stage 12 arms (dev only)')
cn=list(contrasts.keys()); pp=[contrasts[a]['pp'] for a in cn]
lo=[contrasts[a]['pp']-contrasts[a]['ci'][0] for a in cn]; hi=[contrasts[a]['ci'][1]-contrasts[a]['pp'] for a in cn]
ax[1].barh(cn,pp,xerr=[lo,hi],color='#47a'); ax[1].axvline(0,color='k'); ax[1].axvline(0.3,color='r',ls='--',label='+0.30pp bar'); ax[1].set_xlabel('pp vs frozen genome+Thompson'); ax[1].set_title('Paired cluster bootstrap'); ax[1].legend()
plt.tight_layout(); plt.savefig(f'{BASE}/results/stage12_figure.png',dpi=150)
print('figure saved')
