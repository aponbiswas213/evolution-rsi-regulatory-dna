import pandas as pd, numpy as np, json, os
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res=pd.DataFrame(json.load(open(f'{BASE}/results/full.json')))
led=pd.read_csv(f'{BASE}/results/ledger_full.tsv.gz',sep='\t')
rng=np.random.default_rng(7)
def paired(a,b,col,subset=None):
    d=res if subset is None else res[res.element.isin(subset)]
    pa=d[d.arm==a].set_index(['element','seed'])[col]
    pb=d[d.arm==b].set_index(['element','seed'])[col]
    diff=(pa-pb).dropna().values*100
    boots=[rng.choice(diff,len(diff),replace=True).mean() for _ in range(10000)]
    lo,hi=np.percentile(boots,[2.5,97.5])
    el=d[d.arm==a].groupby('element')[col].mean()-d[d.arm==b].groupby('element')[col].mean()
    return dict(a=a,b=b,col=col,n=len(diff),diff_pp=float(diff.mean()),ci=[float(lo),float(hi)],
                frac_pos=float((diff>0).mean()),elements_pos=int((el>0).sum()),n_elements=int(len(el)))
scaling=sorted(res[res.universe>=1000].element.unique())
out=dict(scaling_elements=scaling,arms={})
for arm,g in res.groupby('arm'):
    out['arms'][arm]=dict(
      hr200=[float(g.hit_rate_200.mean()*100),float(g.hit_rate_200.std()*100)],
      hr500=[float(g[g.element.isin(scaling)].hit_rate_500.mean()*100),float(g[g.element.isin(scaling)].hit_rate_500.std()*100)],
      hr1000=[float(g[g.element.isin(scaling)].hit_rate_1000.mean()*100),float(g[g.element.isin(scaling)].hit_rate_1000.std()*100)],
      incr201_500=float(g[g.element.isin(scaling)].incr_201_500.mean()*100),
      incr501_1000=float(g[g.element.isin(scaling)].incr_501_1000.mean()*100),
      mean_value=float(g.mean_value.mean()),best=float(g.best.mean()),
      gen_yield=(float(g.gen_meas.sum()/g.gen_total.sum()) if g.gen_total.sum() else None),
      op_counts=np.array(g.op_counts.tolist()).sum(0).tolist(),
      op_hits=np.array(g.op_hits.tolist()).sum(0).tolist())
pairs=[('hybrid','greedyP'),('hybrid','v2_genome'),('hybrid','best_fixed'),('hybrid','rsi_thompson'),
       ('hybrid','hybrid_no_operator'),('hybrid','hybrid_no_genome'),
       ('rsi_thompson','greedyP'),('rsi_thompson','v2_genome'),('v2_genome','greedyP'),('best_fixed','greedyP')]
out['paired_200']=[paired(a,b,'hit_rate_200') for a,b in pairs]
out['paired_500_scaling']=[paired(a,b,'hit_rate_500',scaling) for a,b in pairs]
out['paired_1000_scaling']=[paired(a,b,'hit_rate_1000',scaling) for a,b in pairs]
out['paired_incr501_1000']=[paired(a,b,'incr_501_1000',scaling) for a,b in pairs]
out['paired_incr201_500']=[paired(a,b,'incr_201_500',scaling) for a,b in pairs]
# Thompson operator usage by window from ledger
th=led[led.arm=='rsi_thompson']
out['thompson_ops_by_window']={}
for name,lo,hi in [('21_200',21,200),('201_500',201,500),('501_1000',501,1000)]:
    w=th[(th.order>=lo)&(th.order<=hi)]
    out['thompson_ops_by_window'][name]=w.operator.value_counts(normalize=True).round(4).to_dict()
# verification from ledger
ver={}
ver['ledger_rows']=int(len(led)); ver['campaigns']=int(led.groupby(['element','arm','seed']).ngroups)
ver['duplicates']=int(led.duplicated(['element','arm','seed','idx']).sum())
maxdiff=0.0
for (e,arm,s),g in led.groupby(['element','arm','seed']):
    g=g.sort_values('order'); r=res[(res.element==e)&(res.arm==arm)&(res.seed==s)].iloc[0]
    assert len(g)==r.n_queries and (g.order.values==np.arange(1,len(g)+1)).all()
    maxdiff=max(maxdiff,abs(g[g.order<=200].hit.mean()-r.hit_rate_200))
    if r.universe>=1000:
        maxdiff=max(maxdiff,abs(g[g.order<=1000].hit.mean()-r.hit_rate_1000))
ver['max_hitrate_diff']=float(maxdiff)
# identity hybrid_no_operator vs v2
a=led[led.arm=='v2_genome'].sort_values(['element','seed','order']).idx.values
b=led[led.arm=='hybrid_no_operator'].sort_values(['element','seed','order']).idx.values
ver['v2_vs_no_operator_identical_idx_frac']=float((a==b).mean())
ver['gen_yield_overall']=float(led[led.generated==1].measured.mean())
out['verification']=ver
json.dump(out,open(f'{BASE}/results/summary_full.json','w'),indent=1)
print(json.dumps(out,indent=1))
