import pandas as pd, numpy as np, json, os
from scipy import stats
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
r=pd.DataFrame(json.load(open(f'{BASE}/results/test.json')))
led=pd.read_csv(f'{BASE}/results/ledger_test.tsv.gz',sep='\t')
# verification
ver={}
ver['campaigns']=int(r.groupby(['unit','arm','seed']).ngroups)
ver['ledger_rows']=int(len(led))
g=led.groupby(['unit','arm','seed'])
ver['budget_exact']=bool((g.size()==200).all())
ver['duplicates']=int(led.duplicated(['unit','arm','seed','idx']).sum())
# hit rate recompute
hr=g.hit.mean().reset_index().rename(columns={'hit':'hr_ledger'})
m=r.merge(hr,on=['unit','arm','seed'])
ver['max_hitrate_diff']=float((m.hit_rate-m.hr_ledger).abs().max())
# init identical across arms
init=led[led.operator=='init']
sets=init.groupby(['unit','seed','arm']).idx.apply(lambda x:tuple(sorted(x))).reset_index()
ver['init_identical_frac']=float(sets.groupby(['unit','seed']).idx.nunique().eq(1).mean())
ver['gen_yield']=float(led[led.generated==1].measured.mean())
ver['test_cres']=int(r.cre.nunique()); ver['units']=int(r.unit.nunique())
print('VER',ver)
arms=['greedyP','v2_frozen','hybrid_frozen','thompson_original']
summ={}
for a in arms:
    x=r[r.arm==a]; summ[a]=dict(hit_rate=float(x.hit_rate.mean()),sd=float(x.hit_rate.std()),
        mean_value=float(x.mean_value.mean()),best=float(x.best.mean()),
        gen_yield=(float(x.gen_meas.sum()/x.gen_total.sum()) if x.gen_total.sum() else None))
print(summ)
piv=r.pivot_table(index=['cre','unit','allele','cell','seed'],columns='arm',values='hit_rate').reset_index()
cres=sorted(piv.cre.unique()); rng=np.random.default_rng(10)
# pre-group indices by cre
by_cre={c:piv[piv.cre==c] for c in cres}
def pair_stats(a,b):
    diff=(piv[a]-piv[b]).values; rel=piv[a].mean()/piv[b].mean()-1
    # cluster bootstrap
    boot_d=[];boot_r=[]
    cre_d={c:(by_cre[c][a]-by_cre[c][b]).values for c in cres}
    cre_a={c:by_cre[c][a].values for c in cres}; cre_b={c:by_cre[c][b].values for c in cres}
    for _ in range(10000):
        samp=rng.choice(cres,size=len(cres),replace=True)
        dd=np.concatenate([cre_d[c] for c in samp]); aa=np.concatenate([cre_a[c] for c in samp]); bb=np.concatenate([cre_b[c] for c in samp])
        boot_d.append(dd.mean()); boot_r.append(aa.mean()/bb.mean()-1)
    ci_d=np.percentile(boot_d,[2.5,97.5]); ci_r=np.percentile(boot_r,[2.5,97.5])
    # CRE-level mean diff t CI (cluster robust equivalent for balanced)
    cre_means=np.array([cre_d[c].mean() for c in cres])
    se=cre_means.std(ddof=1)/np.sqrt(len(cres)); tcrit=stats.t.ppf(0.975,len(cres)-1)
    # naive CI
    se_n=diff.std(ddof=1)/np.sqrt(len(diff))
    return dict(diff_pp=float(diff.mean()*100),rel=float(rel),
        cluster_ci_pp=[float(ci_d[0]*100),float(ci_d[1]*100)],cluster_ci_rel=[float(ci_r[0]),float(ci_r[1])],
        cre_t_ci_pp=[float((cre_means.mean()-tcrit*se)*100),float((cre_means.mean()+tcrit*se)*100)],
        naive_ci_pp=[float((diff.mean()-1.96*se_n)*100),float((diff.mean()+1.96*se_n)*100)],
        cres_won=int((cre_means>0).sum()),cres=len(cres),units_won_frac=float((diff>0).mean()))
pairs={}
for a,b in [('v2_frozen','greedyP'),('hybrid_frozen','greedyP'),('thompson_original','greedyP'),
            ('thompson_original','v2_frozen'),('hybrid_frozen','v2_frozen'),('thompson_original','hybrid_frozen')]:
    pairs[f'{a}_vs_{b}']=pair_stats(a,b); print(a,b,pairs[f'{a}_vs_{b}'])
gates=dict(
 K1_v2=bool(pairs['v2_frozen_vs_greedyP']['rel']>=0.20 and pairs['v2_frozen_vs_greedyP']['cluster_ci_pp'][0]>0),
 K1b_hybrid=bool(pairs['hybrid_frozen_vs_greedyP']['rel']>=0.20 and pairs['hybrid_frozen_vs_greedyP']['cluster_ci_pp'][0]>0),
 K2_rsi=bool(pairs['thompson_original_vs_v2_frozen']['diff_pp']>0 and pairs['thompson_original_vs_v2_frozen']['cluster_ci_pp'][0]>0
             and pairs['thompson_original_vs_greedyP']['rel']>=0.20 and pairs['thompson_original_vs_greedyP']['cluster_ci_pp'][0]>0))
print('GATES',gates)
# breakdowns
bd={}
for key in ['cell','allele']:
    bd[key]={str(k):{a:float(v) for a,v in row.items()} for k,row in r.groupby([key,'arm']).hit_rate.mean().unstack().iterrows()}
# prevalence test init
init_prev=float(led[led.operator=='init'].drop_duplicates(['unit','seed','idx']).hit.mean())
# ICC test
icc={}
for arm,gx in r.groupby('arm'):
    groups=[x.hit_rate.values for _,x in gx.groupby('cre')]; k=len(groups); N=sum(len(x) for x in groups)
    grand=gx.hit_rate.mean(); msb=sum(len(x)*(x.mean()-grand)**2 for x in groups)/(k-1)
    msw=sum(((x-x.mean())**2).sum() for x in groups)/(N-k); n0=(N-sum(len(x)**2 for x in groups)/N)/(k-1)
    icc[arm]=float((msb-msw)/(msb+(n0-1)*msw))
out=dict(verification=ver,summary=summ,pairs=pairs,gates=gates,breakdowns=bd,init_prevalence=init_prev,icc_cre=icc)
json.dump(out,open(f'{BASE}/results/summary_full.json','w'),indent=1)
# figure
import matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
labels=['Greedy-P','v2 frozen','Hybrid frozen','Thompson RSI']
vals=[summ[a]['hit_rate']*100 for a in arms]
axes[0].bar(labels,vals,color=['#888','#2a7','#2a7','#c63']); axes[0].set_ylabel('Hit rate % (delta>=0.30) @200')
axes[0].set_title('Stage 10 Siraj external test (86 CREs)')
for i,v in enumerate(vals): axes[0].text(i,v+0.2,f'{v:.2f}%',ha='center')
axes[0].set_ylim(0,max(vals)*1.18); axes[0].tick_params(axis='x',rotation=18)
pp=[('v2-GreedyP','v2_frozen_vs_greedyP'),('Hybrid-GreedyP','hybrid_frozen_vs_greedyP'),
    ('Thompson-GreedyP','thompson_original_vs_greedyP'),('Thompson-v2','thompson_original_vs_v2_frozen')]
y=np.arange(len(pp))
for i,(lab,key) in enumerate(pp):
    d=pairs[key]; axes[1].errorbar(d['diff_pp'],i,xerr=[[d['diff_pp']-d['cluster_ci_pp'][0]],[d['cluster_ci_pp'][1]-d['diff_pp']]],fmt='o',capsize=4)
axes[1].axvline(0,color='k',lw=1); axes[1].set_yticks(y); axes[1].set_yticklabels([p[0] for p in pp])
axes[1].set_xlabel('Paired diff pp (CRE-cluster bootstrap 95% CI)'); axes[1].set_title('Kill-test contrasts')
plt.tight_layout(); plt.savefig(f'{BASE}/results/stage10_figure.png',dpi=200)
print('figure saved')
