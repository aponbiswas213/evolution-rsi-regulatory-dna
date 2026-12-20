#!/usr/bin/env python3
"""Analyse RSI v4 test metrics + independently verify headline rates from
query ledger (queried_global) against pool labels. No selection here."""
import os, sys, json
import numpy as np
BASE=os.path.expanduser("~/workspace/projects/evolution-rsi")
V4=os.path.join(BASE,"rsi_v4"); RES=os.path.join(V4,"results")
sys.path.insert(0,os.path.join(BASE,"rsi_v2","code"))
from rsi_v2 import load_prepared

REGIMES=['T1_greedy_favourable','T2_sparse_pool','T3_weak_surrogate','T4_wide_band',
 'T5_narrow_band','T6_low_budget','T7_gosai_k562','T8_gosai_sknsh']
BANDS={'T1_greedy_favourable':(13.25,13.75),'T2_sparse_pool':(13.25,13.75),
 'T3_weak_surrogate':(13.25,13.75),'T4_wide_band':(13.0,14.0),
 'T5_narrow_band':(13.375,13.625),'T6_low_budget':(13.25,13.75),
 'T7_gosai_k562':(1.10,1.20),'T8_gosai_sknsh':(1.10,1.20)}

def main(tag='full'):
    with open(os.path.join(RES,f'test_metrics_{tag}.json')) as f: R=json.load(f)
    data=load_prepared(); gz=np.load(os.path.join(RES,'gosai_prepared.npz'))
    labels={}
    for reg in REGIMES:
        if reg.startswith('T7'): labels[reg]=gz['k562_y']
        elif reg.startswith('T8'): labels[reg]=gz['sknsh_y']
        elif reg=='T2_sparse_pool': labels[reg]=None  # per-seed subsample, handled below
        else: labels[reg]=data['def_y']
    # verification
    maxdiff=0.0; dup=0; n_checked=0
    for r in R:
        reg=r['regime']; lo,hi=BANDS[reg]; q=np.array(r['queried_global'])
        if reg=='T2_sparse_pool':
            y=data['def_y'][q]  # queried_global already mapped to global indices
        else:
            y=labels[reg][q]
        rate=float(((y>=lo)&(y<=hi)).mean())
        maxdiff=max(maxdiff,abs(rate-r['inband_hit_rate'])); n_checked+=1
        dup+=len(q)-len(set(q.tolist()))
        assert len(q)==r['budget'], (reg,r['arm'],r['seed'],len(q),r['budget'])
    print(f"VERIFIED {n_checked} campaigns, max |recomputed-reported| = {maxdiff:.2e}, duplicates={dup}")
    arms=sorted(set(r['arm'] for r in R))
    by={}
    for r in R: by.setdefault((r['regime'],r['arm']),{})[r['seed']]=r['inband_hit_rate']
    summary={'verification':{'campaigns':n_checked,'max_abs_diff':maxdiff,'duplicates':int(dup)},
             'per_regime':{},'paired':{},'gates':{}}
    print("\nPer-regime in-band % mean±SD")
    for reg in REGIMES:
        summary['per_regime'][reg]={}
        print(reg)
        for arm in arms:
            vals=np.array([by[(reg,arm)][s] for s in sorted(by[(reg,arm)])])*100
            summary['per_regime'][reg][arm]={'mean_pct':float(vals.mean()),'sd_pct':float(vals.std(ddof=1)) if len(vals)>1 else 0.0,'n':len(vals)}
            print(f"  {arm:16s} {vals.mean():6.3f} ± {vals.std(ddof=1) if len(vals)>1 else 0:.3f}  (n={len(vals)})")
    # static oracle bound per regime
    lib=['v2_fixed','static_hand','static_explore','static_inherit','greedy_p']
    summary['static_oracle_bound']={}
    for reg in REGIMES:
        best=max(lib,key=lambda a:summary['per_regime'][reg][a]['mean_pct'])
        summary['static_oracle_bound'][reg]={'arm':best,'mean_pct':summary['per_regime'][reg][best]['mean_pct']}
        print(f"oracle-bound {reg}: {best} {summary['static_oracle_bound'][reg]['mean_pct']:.3f}%")
    rng=np.random.default_rng(7)
    def paired(a,b,regimes=REGIMES):
        diffs=[]
        for reg in regimes:
            for s in sorted(by[(reg,a)]):
                diffs.append((by[(reg,a)][s]-by[(reg,b)][s])*100)
        diffs=np.array(diffs)
        boots=np.array([rng.choice(diffs,size=len(diffs),replace=True).mean() for _ in range(10000)])
        return {'mean_pp':float(diffs.mean()),'sd_pp':float(diffs.std(ddof=1)),
                'ci95_pp':[float(np.percentile(boots,2.5)),float(np.percentile(boots,97.5))],
                'frac_positive':float((diffs>0).mean()),'n_cells':len(diffs)}
    for b in ['greedy','greedy_p','ucb','v2_fixed','v4_shuffled','v4_zero']:
        summary['paired'][f'v4_minus_{b}']=paired('v4',b)
        p=summary['paired'][f'v4_minus_{b}']
        print(f"v4-{b}: {p['mean_pp']:+.3f}pp CI[{p['ci95_pp'][0]:+.3f},{p['ci95_pp'][1]:+.3f}] pos {p['frac_positive']:.2f} n={p['n_cells']}")
    for reg in REGIMES:
        for b in ['greedy','v2_fixed']:
            summary['paired'][f'{reg}:v4_minus_{b}']=paired('v4',b,[reg])
    g=summary['gates']
    g['G-A_beats_greedy_and_v2']=bool(summary['paired']['v4_minus_greedy']['mean_pp']>0 and summary['paired']['v4_minus_v2_fixed']['mean_pp']>0)
    g['G-B_practical_margin']=bool(summary['paired']['v4_minus_greedy']['mean_pp']>=0.30 and summary['paired']['v4_minus_v2_fixed']['mean_pp']>=0.20)
    wins_g=sum(summary['per_regime'][r]['v4']['mean_pct']>summary['per_regime'][r]['greedy']['mean_pct'] for r in REGIMES)
    wins_v2=sum(summary['per_regime'][r]['v4']['mean_pct']>summary['per_regime'][r]['v2_fixed']['mean_pct'] for r in REGIMES)
    g['G-C_majority']=bool(wins_g>=5 and wins_v2>=5); g['wins_vs_greedy_regimes']=int(wins_g); g['wins_vs_v2_regimes']=int(wins_v2)
    t1=summary['paired']['T1_greedy_favourable:v4_minus_greedy']['mean_pp']
    g['G-D_no_catastrophe_T1']=bool(t1>=-0.30); g['T1_v4_minus_greedy_pp']=float(t1)
    g['G-E_conditioning']=bool(summary['paired']['v4_minus_v4_shuffled']['mean_pp']>0 and summary['paired']['v4_minus_v4_zero']['mean_pp']>0)
    g['chatgpt_plus1pp_lowerCI']=bool(summary['paired']['v4_minus_greedy']['ci95_pp'][0]>1.0)
    g['deepseek_plus2pp']=bool(summary['paired']['v4_minus_greedy']['mean_pp']>2.0)
    print("GATES",json.dumps(g,indent=1))
    # parameter trajectories: mean params by regime (v4 arm)
    traj={}
    for reg in REGIMES:
        rows=[r for r in R if r['regime']==reg and r['arm']=='v4']
        keys=rows[0]['param_log'][0].keys() if rows and rows[0]['param_log'] else []
        traj[reg]={k:{'first_batch_mean':float(np.mean([r['param_log'][0][k] for r in rows])),
                      'last_batch_mean':float(np.mean([r['param_log'][-1][k] for r in rows])),
                      'overall_mean':float(np.mean([p[k] for r in rows for p in r['param_log']]))}
                   for k in keys}
    summary['v4_param_trajectories']=traj
    with open(os.path.join(RES,f'summary_{tag}.json'),'w') as f: json.dump(summary,f,indent=2)
    # figure
    try:
        import matplotlib; matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        show=['greedy','greedy_p','ucb','v2_fixed','v4','v4_shuffled','v4_zero']
        fig,axes=plt.subplots(2,4,figsize=(16,7),sharey=False)
        for ax,reg in zip(axes.ravel(),REGIMES):
            means=[summary['per_regime'][reg][a]['mean_pct'] for a in show]
            sds=[summary['per_regime'][reg][a]['sd_pct'] for a in show]
            cols=['#888','#aaa','#bbb','#4a7ebb','#c0392b','#e5989b','#f2c6c6']
            ax.bar(range(len(show)),means,yerr=sds,capsize=2,color=cols)
            ax.set_title(reg,fontsize=9); ax.set_xticks(range(len(show)))
            ax.set_xticklabels(show,rotation=45,ha='right',fontsize=7)
            ax.set_ylabel('in-band %')
        fig.suptitle('RSI v4 context-conditioned genome — sealed regimes (mean±SD)')
        fig.tight_layout(); fig.savefig(os.path.join(RES,'rsi_v4_figure.png'),dpi=150)
        print("figure saved")
    except Exception as e:
        print("figure failed",e)

if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'full')
