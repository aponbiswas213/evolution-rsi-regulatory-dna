import pandas as pd, numpy as np, json, os, hashlib, itertools
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res=pd.DataFrame(json.load(open(f'{BASE}/results/full.json')))
led=pd.read_csv(f'{BASE}/results/ledger_full.tsv.gz',sep='\t')
rng=np.random.default_rng(11)
# verification
ver={}
ver['campaigns']=int(len(res)); ver['ledger_rows']=int(len(led))
g=led.groupby(['unit','arm','seed'])
ver['budgets_exact']=bool((g.size()==200).all())
ver['duplicates']=int(led.duplicated(subset=['unit','arm','seed','idx']).sum())
rec=g['hit'].mean().rename('hr_rec').reset_index()
m=res.merge(rec,on=['unit','arm','seed'])
ver['max_hitrate_diff']=float(np.abs(m.hit_rate-m.hr_rec).max())
init=led[led.order<=20].sort_values(['unit','seed','arm','order'])
piv=init.pivot_table(index=['unit','seed','order'],columns='arm',values='idx')
ver['init_identical_frac']=float((piv.nunique(axis=1)==1).mean())
# arm means: unit-weighted and cluster-weighted
def cluster_mean(df):
    return df.groupby('cluster')['hit_rate'].mean().mean()
arms=sorted(res.arm.unique())
summary={}
for a in arms:
    d=res[res.arm==a]
    summary[a]=dict(hit_rate=float(d.hit_rate.mean()),cluster_weighted=float(cluster_mean(d)),
        sd=float(d.hit_rate.std()),mean_value=float(d.mean_value.mean()),
        adoptions=float(d.adoptions.mean()),rollbacks=float(d.rollbacks.mean()),
        theta_final=np.mean(np.array(d.theta_final.tolist()),axis=0).tolist(),
        by_dataset={k:float(v) for k,v in d.groupby('dataset')['hit_rate'].mean().items()})
# paired diffs with cluster bootstrap
wide=res.pivot_table(index=['cluster','unit','seed'],columns='arm',values='hit_rate').reset_index()
clusters=sorted(wide.cluster.unique())
def paired_ci(diff_series_by_cluster):
    # diff_series_by_cluster: dict cluster -> array of paired diffs (pp)
    vals=np.concatenate(list(diff_series_by_cluster.values()))
    boots=[]
    cl=list(diff_series_by_cluster.keys())
    for _ in range(10000):
        pick=rng.choice(cl,len(cl),replace=True)
        boots.append(np.concatenate([diff_series_by_cluster[c] for c in pick]).mean())
    boots=np.array(boots)
    return dict(mean_pp=float(vals.mean()),ci=[float(np.quantile(boots,0.025)),float(np.quantile(boots,0.975))],
                cluster_weighted_pp=float(np.mean([v.mean() for v in diff_series_by_cluster.values()])))
def diff_dict(expr):
    # expr: function of wide row-df -> diff in pp per row
    d=expr(wide)*100
    return {c:d[wide.cluster==c].values for c in clusters}
cells={(G,O,S):f'G{G}O{O}{S}' for G in (0,1) for O in (0,1) for S in ('greedy','thompson')}
def main_effect(factor):
    # average diff over other factors
    diffs=[]
    if factor=='G':
        for O in (0,1):
            for S in ('greedy','thompson'): diffs.append(wide[cells[(1,O,S)]]-wide[cells[(0,O,S)]])
    elif factor=='O':
        for G in (0,1):
            for S in ('greedy','thompson'): diffs.append(wide[cells[(G,1,S)]]-wide[cells[(G,0,S)]])
    else:
        for G in (0,1):
            for O in (0,1): diffs.append(wide[cells[(G,O,'thompson')]]-wide[cells[(G,O,'greedy')]])
    return np.mean(diffs,axis=0)
effects={}
for f in ('G','O','S'):
    d=main_effect(f)*100
    effects[f]=paired_ci({c:d[wide.cluster.values==c] for c in clusters})
# interactions: difference of differences
def inter(kind):
    if kind=='GxO':
        a=np.mean([wide[cells[(1,1,S)]]-wide[cells[(1,0,S)]] for S in ('greedy','thompson')],axis=0)
        b=np.mean([wide[cells[(0,1,S)]]-wide[cells[(0,0,S)]] for S in ('greedy','thompson')],axis=0)
    elif kind=='GxS':
        a=np.mean([wide[cells[(1,O,'thompson')]]-wide[cells[(1,O,'greedy')]] for O in (0,1)],axis=0)
        b=np.mean([wide[cells[(0,O,'thompson')]]-wide[cells[(0,O,'greedy')]] for O in (0,1)],axis=0)
    else:
        a=np.mean([wide[cells[(G,1,'thompson')]]-wide[cells[(G,1,'greedy')]] for G in (0,1)],axis=0)
        b=np.mean([wide[cells[(G,0,'thompson')]]-wide[cells[(G,0,'greedy')]] for G in (0,1)],axis=0)
    return (a-b)*100
for k in ('GxO','GxS','OxS'):
    d=inter(k); effects[k]=paired_ci({c:d[wide.cluster.values==c] for c in clusters})
# key paired contrasts
contrasts={}
for name,a,b in [('v2-GreedyP','G1O0greedy','G0O0greedy'),
                 ('online_default-v2','G1O1greedy','G1O0greedy'),
                 ('thompson_genome-v2','G1O0thompson','G1O0greedy'),
                 ('online_thompson-v2','G1O1thompson','G1O0greedy')]:
    contrasts[name]=paired_ci(diff_dict(lambda w,a=a,b=b: w[a]-w[b]))
# online grid + nested grouped CV
grid=[(2.0,0.25),(2.0,0.5),(2.0,1.0),(10.0,0.25),(10.0,0.5),(10.0,1.0),(50.0,0.25),(50.0,0.5),(50.0,1.0)]
def grid_label(tau,eta):
    return 'G1O1greedy' if (tau,eta)==(10.0,0.5) else f'online_tau{tau:g}_eta{eta:g}'
# cluster-weighted mean hit rate per config per cluster
cw={}
for tau,eta in grid:
    lab=grid_label(tau,eta)
    cw[lab]=res[res.arm==lab].groupby('cluster')['hit_rate'].mean()
frozen_cw=res[res.arm=='G1O0greedy'].groupby('cluster')['hit_rate'].mean()
# outer folds stratified by dataset, round-robin by sha256
fold={}
for ds in ('siraj','kircher'):
    cl=sorted([c for c in clusters if c.startswith(ds)],key=lambda c:hashlib.sha256(c.encode()).hexdigest())
    for i,c in enumerate(cl): fold[c]=i%5
outer_rows=[]; selections=[]
for f in range(5):
    test_cl=[c for c in clusters if fold[c]==f]; train_cl=[c for c in clusters if fold[c]!=f]
    scores={lab:float(cw[lab][train_cl].mean()) for lab in cw}
    best=max(scores,key=scores.get); selections.append(dict(fold=f,selected=best,inner_scores=scores))
    for c in test_cl:
        outer_rows.append(dict(cluster=c,fold=f,selected=best,
            diff_pp=float((cw[best][c]-frozen_cw[c])*100),
            sel_hr=float(cw[best][c]),frozen_hr=float(frozen_cw[c])))
outer=pd.DataFrame(outer_rows)
nested=dict(mean_diff_pp=float(outer.diff_pp.mean()),
    ci=paired_ci({r.cluster:np.array([r.diff_pp]) for r in outer.itertuples()})['ci'],
    folds=selections,outer=outer_rows,
    wins=int((outer.diff_pp>0).sum()),n_clusters=int(len(outer)))
all_scores={lab:float(cw[lab].mean()) for lab in cw}
candidate=max(all_scores,key=all_scores.get)
nested['candidate_all_dev']=candidate
nested['candidate_all_dev_diff_pp']=float((cw[candidate].mean()-frozen_cw.mean())*100)
nested['grid_cluster_weighted']={k:float(v.mean()) for k,v in cw.items()}
nested['frozen_cluster_weighted']=float(frozen_cw.mean())
# per-dataset grid
nested['grid_by_dataset']={lab:summary[lab]['by_dataset'] for lab in cw}
out=dict(verification=ver,arms=summary,effects=effects,contrasts=contrasts,nested_cv=nested)
json.dump(out,open(f'{BASE}/results/summary_full.json','w'),indent=1)
print(json.dumps({k:out[k] for k in ('verification','effects','contrasts')},indent=1))
print('nested mean diff pp',nested['mean_diff_pp'],'ci',nested['ci'],'candidate',candidate)
for a in arms: print(a,round(summary[a]['hit_rate']*100,3),round(summary[a]['cluster_weighted']*100,3),summary[a]['by_dataset'])
# figure
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,3,figsize=(15,4.2))
cell_labels=[cells[k] for k in sorted(cells,key=lambda k:(k[2],k[0],k[1]))]
vals=[summary[a]['hit_rate']*100 for a in cell_labels]
axes[0].bar(range(8),vals,color=['#4C72B0' if 'greedy' in a else '#DD8452' for a in cell_labels])
axes[0].set_xticks(range(8)); axes[0].set_xticklabels(cell_labels,rotation=45,ha='right',fontsize=8)
axes[0].set_ylabel('hit rate % @200'); axes[0].set_title('Factorial cells (dev units)')
eff_names=['G','O','S','GxO','GxS','OxS']
means=[effects[e]['mean_pp'] for e in eff_names]
los=[effects[e]['mean_pp']-effects[e]['ci'][0] for e in eff_names]
his=[effects[e]['ci'][1]-effects[e]['mean_pp'] for e in eff_names]
axes[1].errorbar(means,range(len(eff_names)),xerr=[los,his],fmt='o',capsize=3)
axes[1].axvline(0,color='k',lw=0.8); axes[1].set_yticks(range(len(eff_names))); axes[1].set_yticklabels(eff_names)
axes[1].set_xlabel('effect (pp, cluster CI)'); axes[1].set_title('Main effects + interactions')
glabs=[grid_label(t,e) for t,e in grid]
gvals=[(cw[l].mean()-frozen_cw.mean())*100 for l in glabs]
axes[2].bar(range(len(glabs)),gvals,color=['#55A868' if v>0 else '#C44E52' for v in gvals])
axes[2].axhline(0,color='k',lw=0.8); axes[2].axhline(nested['mean_diff_pp'],color='k',ls='--',label='nested CV')
axes[2].set_xticks(range(len(glabs))); axes[2].set_xticklabels([l.replace('online_','') for l in glabs],rotation=45,ha='right',fontsize=8)
axes[2].set_ylabel('pp vs frozen v2 (cluster-wtd)'); axes[2].set_title('Online grid (dev, selection-biased)'); axes[2].legend(fontsize=8)
plt.tight_layout(); plt.savefig(f'{BASE}/results/stage11_figure.png',dpi=150)
print('figure saved')
