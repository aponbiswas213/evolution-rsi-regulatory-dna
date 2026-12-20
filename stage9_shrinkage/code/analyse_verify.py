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
    gs=g[g.element.isin(scaling)]
    out['arms'][arm]=dict(
      hr200=[float(g.hit_rate_200.mean()*100),float(g.hit_rate_200.std()*100)],
      hr200_scaling=float(gs.hit_rate_200.mean()*100),
      hr500=[float(gs.hit_rate_500.mean()*100),float(gs.hit_rate_500.std()*100)],
      hr1000=[float(gs.hit_rate_1000.mean()*100),float(gs.hit_rate_1000.std()*100)],
      incr201_500=float(gs.incr_201_500.mean()*100),
      incr501_1000=float(gs.incr_501_1000.mean()*100),
      mean_value=float(g.mean_value.mean()),best=float(g.best.mean()),
      gen_yield=(float(g.gen_meas.sum()/g.gen_total.sum()) if g.gen_total.sum() else None),
      op_counts=np.array(g.op_counts.tolist()).sum(0).tolist(),
      op_hits=np.array(g.op_hits.tolist()).sum(0).tolist(),
      frozen_alloc_mean=(np.array([x for x in g.frozen_alloc if x is not None]).mean(0).tolist()
                         if g.frozen_alloc.notna().any() else None))
pairs=[('v2_shrunk','v2_original'),('v2_shrunk','greedyP'),('v2_original','greedyP'),
       ('thompson_consolidate','thompson_fast'),('thompson_consolidate','thompson_original'),
       ('thompson_fast','thompson_original'),('thompson_consolidate','greedyP'),
       ('thompson_fast','greedyP'),('thompson_original','greedyP'),
       ('thompson_consolidate','v2_original'),('thompson_fast','v2_original'),
       ('thompson_original','v2_original'),('thompson_consolidate','v2_shrunk')]
out['paired_200']=[paired(a,b,'hit_rate_200') for a,b in pairs]
out['paired_200_scaling']=[paired(a,b,'hit_rate_200',scaling) for a,b in pairs]
out['paired_500_scaling']=[paired(a,b,'hit_rate_500',scaling) for a,b in pairs]
out['paired_1000_scaling']=[paired(a,b,'hit_rate_1000',scaling) for a,b in pairs]
out['paired_incr201_500']=[paired(a,b,'incr_201_500',scaling) for a,b in pairs]
out['paired_incr501_1000']=[paired(a,b,'incr_501_1000',scaling) for a,b in pairs]
def get(lst,a,b): return [x for x in lst if x['a']==a and x['b']==b][0]
sel=json.load(open(f'{BASE}/results/lambda_selection.json'))
g1=get(out['paired_200'],'v2_shrunk','v2_original')
g2=get(out['paired_200'],'v2_shrunk','greedyP')
g3=get(out['paired_1000_scaling'],'thompson_consolidate','thompson_fast')
g4=get(out['paired_500_scaling'],'thompson_consolidate','thompson_original')
g5a=get(out['paired_200'],'thompson_consolidate','greedyP')
g5b=get(out['paired_1000_scaling'],'thompson_consolidate','greedyP')
parity={ck:get(out[f'paired_{ck}_scaling'],'thompson_consolidate','v2_original')['diff_pp']
        for ck in ['200','500','1000']}
out['gates']=dict(
  G0_loeo_gain=dict(lambda_star=sel['lambda_star'],gain_pp=sel['loeo_gain_pp'],
                    ci=sel['loeo_gain_ci'],pass_=bool(sel['loeo_gain_pp']>0 and sel['lambda_star']>0),
                    stop_tuning=sel['stop_tuning']),
  G1_shrunk_gt_original=dict(diff_pp=g1['diff_pp'],ci=g1['ci'],pass_=bool(g1['diff_pp']>0)),
  G2_shrunk_gt_greedyP_plus1pp=dict(diff_pp=g2['diff_pp'],ci=g2['ci'],
      pass_point=bool(g2['diff_pp']>0),pass_plus1pp=bool(g2['diff_pp']>=1.0)),
  G3_consolidate_gt_fast_1000=dict(diff_pp=g3['diff_pp'],ci=g3['ci'],pass_=bool(g3['diff_pp']>0)),
  G4_consolidate_gt_original_500=dict(diff_pp=g4['diff_pp'],ci=g4['ci'],pass_=bool(g4['diff_pp']>0)),
  G5_consolidate_plus1pp_vs_greedyP=dict(diff_200=g5a['diff_pp'],diff_1000_scaling=g5b['diff_pp'],
      pass_=bool(g5a['diff_pp']>=1.0 or g5b['diff_pp']>=1.0),parity_vs_v2_scaling=parity))
out['ops_by_window']={}
for arm in ['thompson_original','thompson_fast','thompson_consolidate']:
    th=led[led.arm==arm]; out['ops_by_window'][arm]={}
    for name,lo,hi in [('21_200',21,200),('201_500',201,500),('501_1000',501,1000)]:
        w=th[(th.order>=lo)&(th.order<=hi)]
        out['ops_by_window'][arm][name]=w.operator.value_counts(normalize=True).round(4).to_dict()
# overfitting audit
loeo=json.load(open(f'{BASE}/results/loeo.json'))
va=json.load(open(f'{BASE}/results/valid_audit.json'))['summary']
out['overfitting_audit']=dict(
  lambda_selection=sel,
  loeo_folds=[dict(held=f['held'],n_genomes_evaluated=f['n_genomes_evaluated'],
                   champion_label=f['champion_label'],champion=f['champion'],
                   champion_norm_dist=f['champion_norm_dist'],
                   lambda_held_means={k:v['mean']*100 for k,v in f['lambda_held_hr200'].items()})
              for f in loeo['folds']],
  valid_audit={k:dict(hr200=v['hr200']*100,hr500=(None if v['hr500'] is None else v['hr500']*100),n=v['n'])
               for k,v in va.items()},
  test_hr200={a:out['arms'][a]['hr200'][0] for a in out['arms']},
  frozen_configs=json.load(open(f'{BASE}/results/frozen_configs.json')))
# verification from ledger
ver={}
ver['ledger_rows']=int(len(led)); ver['campaigns']=int(led.groupby(['element','arm','seed']).ngroups)
ver['duplicates']=int(led.duplicated(['element','arm','seed','idx']).sum())
maxdiff=0.0
for (e,arm,s),g in led.groupby(['element','arm','seed']):
    g=g.sort_values('order'); r=res[(res.element==e)&(res.arm==arm)&(res.seed==s)].iloc[0]
    assert len(g)==r.n_queries and (g.order.values==np.arange(1,len(g)+1)).all()
    assert len(g)==min(1000,r.universe)
    maxdiff=max(maxdiff,abs(g[g.order<=200].hit.mean()-r.hit_rate_200))
    if r.universe>=1000:
        maxdiff=max(maxdiff,abs(g[g.order<=500].hit.mean()-r.hit_rate_500))
        maxdiff=max(maxdiff,abs(g[g.order<=1000].hit.mean()-r.hit_rate_1000))
ver['max_hitrate_diff']=float(maxdiff)
ver['gen_yield_overall']=float(led[led.generated==1].measured.mean())
ver['elements']=sorted(led.element.unique().tolist())
ver['arms']=sorted(led.arm.unique().tolist())
init=led[led.order<=20].sort_values(['element','seed','arm','order'])
piv=init.pivot_table(index=['element','seed','order'],columns='arm',values='idx')
ver['init_identical_across_arms_frac']=float((piv.nunique(axis=1)==1).mean())
# consolidate == fast prefix <=200 per campaign
pref=led[led.order<=200]
pf=pref[pref.arm=='thompson_fast'].sort_values(['element','seed','order'])
pc=pref[pref.arm=='thompson_consolidate'].sort_values(['element','seed','order'])
ver['consolidate_fast_prefix_rows']=int(len(pf))
ver['consolidate_fast_prefix_identical']=bool(
    (pf[['element','seed','order','idx','operator']].values==
     pc[['element','seed','order','idx','operator']].values).all())
json.dump(out,open(f'{BASE}/results/summary_full.json','w'),indent=1)
out['verification']=ver
json.dump(out,open(f'{BASE}/results/summary_full.json','w'),indent=1)
print(json.dumps({k:out[k] for k in ['arms','gates','verification']},indent=1))
for lst_name in ['paired_200','paired_500_scaling','paired_1000_scaling',
                 'paired_incr201_500','paired_incr501_1000']:
    print(lst_name)
    for x in out[lst_name]:
        print(f" {x['a']}-{x['b']} {x['diff_pp']:+.3f} CI[{x['ci'][0]:+.3f},{x['ci'][1]:+.3f}] el {x['elements_pos']}/{x['n_elements']}")
print('OPS',json.dumps(out['ops_by_window'],indent=1))
