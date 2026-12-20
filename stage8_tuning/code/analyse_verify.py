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
      op_hits=np.array(g.op_hits.tolist()).sum(0).tolist())
pairs=[('v2_tuned','v2_original'),('v2_tuned','greedyP'),('v2_original','greedyP'),
       ('thompson_fast','thompson_original'),('thompson_fast','v2_original'),
       ('thompson_original','v2_original'),('thompson_fast','greedyP'),
       ('thompson_original','greedyP'),('thompson_fast','v2_tuned'),
       ('v2_tuned','best_fixed'),('best_fixed','greedyP')]
out['paired_200']=[paired(a,b,'hit_rate_200') for a,b in pairs]
out['paired_200_scaling']=[paired(a,b,'hit_rate_200',scaling) for a,b in pairs]
out['paired_500_scaling']=[paired(a,b,'hit_rate_500',scaling) for a,b in pairs]
out['paired_1000_scaling']=[paired(a,b,'hit_rate_1000',scaling) for a,b in pairs]
out['paired_incr201_500']=[paired(a,b,'incr_201_500',scaling) for a,b in pairs]
out['paired_incr501_1000']=[paired(a,b,'incr_501_1000',scaling) for a,b in pairs]
# gates
def get(lst,a,b): return [x for x in lst if x['a']==a and x['b']==b][0]
g1=get(out['paired_200'],'v2_tuned','v2_original')
g2=get(out['paired_200'],'v2_tuned','greedyP')
g3=get(out['paired_200'],'thompson_fast','thompson_original')
parity={}
for ck,lst in [('200',out['paired_200_scaling']),('500',out['paired_500_scaling']),('1000',out['paired_1000_scaling'])]:
    parity[ck]=dict(fast_minus_v2=get(lst,'thompson_fast','v2_original')['diff_pp'],
                    orig_minus_v2=get(lst,'thompson_original','v2_original')['diff_pp'])
g4=any(parity[ck]['fast_minus_v2']>=-0.25 and parity[ck]['orig_minus_v2']<-0.25 for ck in ['200','500'])
out['gates']=dict(
  G1_tuned_gt_original=dict(diff_pp=g1['diff_pp'],ci=g1['ci'],pass_=bool(g1['diff_pp']>0)),
  G2_tuned_gt_greedyP_plus1pp=dict(diff_pp=g2['diff_pp'],ci=g2['ci'],
      pass_point=bool(g2['diff_pp']>0),pass_plus1pp=bool(g2['diff_pp']>=1.0)),
  G3_fast_gt_original_thompson=dict(diff_pp=g3['diff_pp'],ci=g3['ci'],pass_=bool(g3['diff_pp']>0)),
  G4_parity_earlier=dict(parity_scaling=parity,pass_=bool(g4)))
# operator usage by window for thompson arms
out['ops_by_window']={}
for arm in ['thompson_original','thompson_fast','best_fixed']:
    th=led[led.arm==arm]; out['ops_by_window'][arm]={}
    for name,lo,hi in [('21_200',21,200),('201_500',201,500),('501_1000',501,1000)]:
        w=th[(th.order>=lo)&(th.order<=hi)]
        out['ops_by_window'][arm][name]=w.operator.value_counts(normalize=True).round(4).to_dict()
# overfitting audit
gsel=json.load(open(f'{BASE}/results/genome_selection.json'))
tsel=json.load(open(f'{BASE}/results/thompson_selection.json'))
gtune=json.load(open(f'{BASE}/results/genome_tuning.json'))
frozen=json.load(open(f'{BASE}/results/frozen_configs.json'))
champ=gsel['champion']; orig_row=[r for r in gsel['candidates'] if r['label']=='original'][0]
fast=tsel['champion']
def pct(x): return float(x*100)
out['overfitting_audit']=dict(
  genome=dict(n_genomes_evaluated=gtune['n_evaluated'],
    champion_label=champ['label'],champion_genome=champ['genome'],
    orig_genome=gsel['orig_genome'],genome_keys=gsel['genome_keys'],
    tuned_tuning_hr200=pct(champ['tuning_hr200']),tuned_fresh_hr200=pct(champ['fresh_hr200']),
    tuned_test_hr200=out['arms']['v2_tuned']['hr200'][0],
    orig_tuning_hr200=pct(orig_row['tuning_hr200']),orig_fresh_hr200=pct(orig_row['fresh_hr200']),
    orig_test_hr200=out['arms']['v2_original']['hr200'][0],
    candidates=[dict(label=r['label'],genome=r['genome'],tuning=pct(r['tuning_hr200']),
                     fresh=pct(r['fresh_hr200'])) for r in gsel['candidates']],
    history=gtune['history']),
  thompson=dict(fast_name=fast,fast_cfg=tsel['summary'][fast]['cfg'],
    fast_screen_hr200=pct(tsel['summary'][fast]['screen_hr200']),
    fast_fresh_hr200=pct(tsel['summary'][fast]['hr200']),
    fast_test_hr200=out['arms']['thompson_fast']['hr200'][0],
    orig_screen_hr200=pct(tsel['summary']['thompson_orig']['screen_hr200']),
    orig_fresh_hr200=pct(tsel['summary']['thompson_orig']['hr200']),
    orig_test_hr200=out['arms']['thompson_original']['hr200'][0],
    screen_all={k:dict(hr200=pct(v['hr200']),hr500=pct(v['hr500']))
                for k,v in json.load(open(f'{BASE}/results/thompson_screen.json'))['summary'].items()},
    fresh_top={k:dict(hr200=pct(v['hr200']),hr500=pct(v['hr500'])) for k,v in tsel['summary'].items()}),
  frozen_configs=frozen)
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
# init identical across arms within element-seed?
init=led[led.order<=20].sort_values(['element','seed','arm','order'])
piv=init.pivot_table(index=['element','seed','order'],columns='arm',values='idx')
ver['init_identical_across_arms_frac']=float((piv.nunique(axis=1)==1).mean())
out['verification']=ver
json.dump(out,open(f'{BASE}/results/summary_full.json','w'),indent=1)
print(json.dumps({k:out[k] for k in ['arms','gates','verification']},indent=1))
for lst_name in ['paired_200','paired_500_scaling','paired_1000_scaling']:
    print(lst_name)
    for x in out[lst_name]:
        print(f" {x['a']}-{x['b']} {x['diff_pp']:+.3f} CI[{x['ci'][0]:+.3f},{x['ci'][1]:+.3f}] el {x['elements_pos']}/{x['n_elements']}")
print('AUDIT',json.dumps(out['overfitting_audit'],indent=1)[:4000])
