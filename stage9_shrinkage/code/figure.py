import json,os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=json.load(open(f'{BASE}/results/summary_full.json'))
sel=json.load(open(f'{BASE}/results/lambda_selection.json'))
loeo=json.load(open(f'{BASE}/results/loeo.json'))
fig,axes=plt.subplots(1,3,figsize=(15,4.6))
# A LOEO lambda curve: per-element gain vs lambda=0
ax=axes[0]; lams=[0.0,0.125,0.25,0.375,0.5,0.625,0.75,1.0]
for f in loeo['folds']:
    base=f['lambda_held_hr200']['0.0']['mean']*100
    ax.plot(lams,[f['lambda_held_hr200'][str(l)]['mean']*100-base for l in lams],
            marker='o',alpha=0.45,label=f['held'])
mean_gain=[sel['curve'][str(l)]['mean']*100-sel['curve']['0.0']['mean']*100 for l in lams]
ax.plot(lams,mean_gain,'k-o',lw=2.5,label='LOEO mean')
ax.axhline(0,color='grey',ls='--'); ax.axvline(0.125,color='red',ls=':')
ax.set_xlabel('shrinkage λ (0=original, 1=tuned)'); ax.set_ylabel('held-element gain vs λ=0 (pp)')
ax.set_title('A. LOEO λ curve (λ*=0.125, +0.30 pp, CI incl. 0)'); ax.legend(fontsize=7)
# B arms checkpoints
ax=axes[1]; arms=['greedyP','thompson_original','thompson_fast','thompson_consolidate','v2_shrunk','v2_original']
labels=['Greedy-P','Thompson\norig','Thompson\nfast','Thompson\nconsolidate','v2 shrunk\n(λ=.125)','v2 original']
x=np.arange(len(arms)); w=0.27
for i,(ck,key) in enumerate([('@200 all','hr200'),('@500 scaling','hr500'),('@1000 scaling','hr1000')]):
    ax.bar(x+(i-1)*w,[s['arms'][a][key][0] for a in arms],w,label=ck)
ax.set_xticks(x); ax.set_xticklabels(labels,fontsize=8); ax.set_ylabel('hit rate % (Value≥0.30)')
ax.set_title('B. Sealed test arms (23 el × 6 seeds)'); ax.legend(fontsize=8)
# C paired diffs forest
ax=axes[2]
rows=[('shrunk−original @200','paired_200','v2_shrunk','v2_original'),
      ('shrunk−Greedy-P @200','paired_200','v2_shrunk','greedyP'),
      ('consol−fast @500','paired_500_scaling','thompson_consolidate','thompson_fast'),
      ('consol−fast @1000','paired_1000_scaling','thompson_consolidate','thompson_fast'),
      ('consol−Thompson orig @500','paired_500_scaling','thompson_consolidate','thompson_original'),
      ('consol−Thompson orig @1000','paired_1000_scaling','thompson_consolidate','thompson_original'),
      ('consol−v2 orig @1000','paired_1000_scaling','thompson_consolidate','v2_original')]
for i,(lab,lst,a,b) in enumerate(rows):
    r=[x for x in s[lst] if x['a']==a and x['b']==b][0]
    ax.errorbar(r['diff_pp'],i,xerr=[[r['diff_pp']-r['ci'][0]],[r['ci'][1]-r['diff_pp']]],
                fmt='o',capsize=3)
    ax.text(r['ci'][1]+0.05,i,f"{r['diff_pp']:+.3f}",va='center',fontsize=8)
ax.axvline(0,color='grey',ls='--'); ax.axvline(1,color='green',ls=':')
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows],fontsize=8)
ax.invert_yaxis(); ax.set_xlabel('paired diff (pp), bootstrap 95% CI')
ax.set_title('C. Gates (green dotted = +1 pp bar)')
fig.tight_layout()
fig.savefig(f'{BASE}/results/stage9_figure.png',dpi=150)
print('saved')
