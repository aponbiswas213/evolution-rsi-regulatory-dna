import numpy as np, json, os
from scipy.stats import kendalltau
src=open(os.path.expanduser("~/workspace/projects/evolution-rsi/emg_flip/code/analyse.py")).read().split("# summaries")[0]
exec(src)
eq=['recal2','pooled_recal2','forearm_recal2','wrist_recal2','znorm_frozen','nc_recal2']
dev=list(range(1,9)); test=list(range(9,17))
devbest=max(eq,key=lambda st:np.mean([acc[(p,s,st)] for p in dev for s in (2,3)]))
eps=[(p,s) for s in (2,3) for p in test]
oracle=float(np.mean([max(acc[(p,s,st)] for st in eq) for p,s in eps]))
frozen=float(np.mean([acc[(p,s,devbest)] for p,s in eps]))
from collections import Counter
wins=Counter(eq[int(np.argmax([acc[(p,s,st)] for st in eq]))] for p in range(1,17) for s in (2,3))
ts=[kendalltau([acc[(p,2,st)] for st in eq],[acc[(p,3,st)] for st in eq]).statistic for p in range(1,17)]
out=dict(equal_budget_strategies=eq,dev_best=devbest,oracle=oracle,frozen_best=frozen,
 oracle_gap_pp=(oracle-frozen)*100,winner_counts=dict(wins),winner_share_max=max(wins.values())/32,
 tau_s2_s3_mean=float(np.mean(ts)),tau_s2_s3_median=float(np.median(ts)),
 sessions=3,calibration_rounds_before_future_day=10,
 table={st:{f"S{s}":float(np.mean([acc[(p,s,st)] for p in range(1,17)])) for s in (2,3)} for st in eq})
os.makedirs(os.path.expanduser("~/workspace/projects/evolution-rsi/csh_emg/results"),exist_ok=True)
json.dump(out,open(os.path.expanduser("~/workspace/projects/evolution-rsi/csh_emg/results/g0_summary.json"),"w"),indent=1)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(13,4))
for st in eq: ax[0].plot([2,3],[out['table'][st][f'S{s}']*100 for s in (2,3)],marker='o',label=st)
ax[0].set_xlabel('session'); ax[0].set_ylabel('accuracy %'); ax[0].set_title('Equal-budget (recal2) strategies'); ax[0].legend(fontsize=6)
ax[1].bar(['oracle gap pp'],[out['oracle_gap_pp']]); ax[1].axhline(3,color='r',ls='--',label='3pp gate'); ax[1].legend(); ax[1].set_title('G0 headroom')
ax[2].bar(list(wins),list(wins.values())); ax[2].set_ylabel('user-days won /32'); ax[2].set_title('Winner concentration'); plt.setp(ax[2].xaxis.get_majorticklabels(),rotation=30,ha='right',fontsize=7)
plt.tight_layout(); plt.savefig(os.path.expanduser("~/workspace/projects/evolution-rsi/csh_emg/results/csh_figure.png"),dpi=160)
print(json.dumps(out,indent=1))
