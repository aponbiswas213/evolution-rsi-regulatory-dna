import json, pandas as pd, numpy as np, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
full=json.load(open(f'{BASE}/results/full.json')); r=pd.DataFrame(full['results'])
led=pd.read_csv(f'{BASE}/results/ledger_full.tsv',sep='\t')
# verification
g=led.groupby(['element','arm','seed']).agg(n=('idx','size'),hits=('hit','sum'),dup=('idx',lambda s:s.duplicated().sum())).reset_index()
m=r.merge(g,on=['element','arm','seed'],suffixes=('','_led'))
ver=dict(campaigns=len(r),ledger_rows=len(led),budget_exact=bool((g.n==200).all()),duplicates=int(g.dup.sum()),
 max_hit_diff=int((m.hits-m.hits_led).abs().max()),gen_yield=float(r.gen_meas.sum()/r.gen_total.sum()),
 best_mix=full['best_mix'])
# memorization audit: generated within 10bp of earlier revealed in same campaign
frac=[]
for (e,a,s),gg in led[led.generated==1].groupby(['element','arm','seed']):
    allc=led[(led.element==e)&(led.arm==a)&(led.seed==s)]
    pos=allc.pos.values
    for i,row in enumerate(gg.itertuples()):
        earlier=pos[:list(allc.idx).index(row.idx)] if False else None
    # simpler: fraction within 10bp of any init mutant
    init_pos=allc[allc.operator=='init'].pos.values
    frac.append(np.mean([np.min(np.abs(init_pos-p))<=10 for p in gg.pos]))
ver['gen_within10bp_of_init']=float(np.mean(frac))
print(ver)
summ=r.groupby('arm').agg(hit_rate=('hit_rate','mean'),sd=('hit_rate','std'),hits=('hits','mean'),
 mean_value=('mean_value','mean'),best=('best','mean')).sort_values('hit_rate',ascending=False)
print((summ*100).round(3).to_string())
rng=np.random.default_rng(0)
def paired(a,b):
    pa=r[r.arm==a].set_index(['element','seed']).hit_rate; pb=r[r.arm==b].set_index(['element','seed']).hit_rate
    df=(pa-pb).dropna().values*100
    boots=[np.mean(rng.choice(df,len(df),replace=True)) for _ in range(5000)]
    per_el=r[r.arm==a].groupby('element').hit_rate.mean()-r[r.arm==b].groupby('element').hit_rate.mean()
    return dict(diff_pp=float(df.mean()),ci=[float(np.percentile(boots,2.5)),float(np.percentile(boots,97.5))],
      win_frac=float((df>0).mean()),elements_won=int((per_el>0).sum()),elements=int(len(per_el)))
pairs={f'rsi_vs_{b}':paired('rsi_thompson',b) for b in ['greedyP','v2_genome','generation_best_fixed','generation_fixed','greedy','random_mutation']}
pairs['bestfixed_vs_greedyP']=paired('generation_best_fixed','greedyP')
pairs['v2_vs_greedyP']=paired('v2_genome','greedyP')
for k,v in pairs.items(): print(k,{kk:(round(vv,3) if isinstance(vv,float) else vv) for kk,vv in v.items()})
ops=r[r.arm=='rsi_thompson']
print('RSI op counts mean',np.mean([x for x in ops.op_counts],axis=0),'op hits mean',np.mean([x for x in ops.op_hits],axis=0))
per_el=r.groupby(['element','arm']).hit_rate.mean().unstack()*100
print(per_el.round(2).to_string())
json.dump(dict(verification=ver,summary={k:{kk:float(vv) for kk,vv in v.items()} for k,v in summ.iterrows()},
 pairs=pairs,per_element={e:{a:float(per_el.loc[e,a]) for a in per_el.columns} for e in per_el.index}),
 open(f'{BASE}/results/summary_full.json','w'),indent=1)
fig,ax=plt.subplots(1,2,figsize=(11,4.2))
order=summ.index[::-1]
ax[0].barh(order,summ.loc[order,'hit_rate']*100,xerr=summ.loc[order,'sd']*100,color=['#c0392b' if a=='rsi_thompson' else '#2471a3' if a in('greedyP','v2_genome') else '#95a5a6' for a in order])
ax[0].set_xlabel('Hit rate % (Value≥0.30) @200 queries'); ax[0].set_title('Stage 6 saturation arena: 23 elements × 6 seeds')
labels=list(pairs)[:3]; diffs=[pairs[k]['diff_pp'] for k in labels]
ax[1].barh(labels,diffs,color='#c0392b'); ax[1].axvline(0,color='k'); ax[1].axvline(1,color='gray',ls='--')
ax[1].set_xlabel('RSI Thompson paired diff (pp)'); ax[1].set_title('Gates G1–G3 (dashed = +1pp practical bar)')
plt.tight_layout(); plt.savefig(f'{BASE}/results/stage6_figure.png',dpi=150)
print('figure saved')
