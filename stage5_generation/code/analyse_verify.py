#!/usr/bin/env python3
"""Independent verification from ledger + summary stats + figure."""
import json, os
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/evolution-rsi/stage5_generation')
res = json.load(open(f'{ROOT}/results/results_full.json'))
rows = []
with open(f'{ROOT}/results/ledger_full.tsv') as f:
    hdr = f.readline()
    for line in f:
        p = line.rstrip('\n').split('\t')
        rows.append(p)
# verify counts/hits/duplicates per arm-seed from ledger
from collections import defaultdict
agg = defaultdict(lambda: [0,0,0,0,0]); seqs = defaultdict(set); dup = 0
for arm, seed, kind, seq, k, h, sk, hit in rows:
    a = agg[(arm,int(seed))]; a[0] += 1; a[1] += int(hit)
    if kind.startswith('gen'): a[2] += 1
    if kind == 'gen_match': a[3] += 1; a[4] += int(hit)
    if seq in seqs[(arm,int(seed))]: dup += 1
    seqs[(arm,int(seed))].add(seq)
    if kind != 'gen_miss':  # verify hit definition from labels
        y = [float(k), float(h), float(sk)]
        assert int(hit) == int(y[1]>=1.0 and y[0]<0.5 and y[2]<0.5), (arm,seed,y,hit)
maxdiff = 0
for r in res:
    a = agg[(r['arm'], r['seed'])]
    maxdiff = max(maxdiff, abs(a[0]-r['queries']), abs(a[1]-r['hits']),
                  abs(a[2]-r['gen_queries']), abs(a[3]-r['gen_matches']),
                  abs(a[4]-r['gen_hits']))
arms = sorted(set(r['arm'] for r in res))
summary = {}
for arm in arms:
    rs = [r for r in res if r['arm']==arm]
    rates = np.array([r['hit_rate'] for r in rs])*100
    summary[arm] = dict(mean=float(rates.mean()), sd=float(rates.std(ddof=1)),
        hits=[r['hits'] for r in rs], gen_q=int(sum(r['gen_queries'] for r in rs)),
        gen_match=int(sum(r['gen_matches'] for r in rs)),
        gen_hits=int(sum(r['gen_hits'] for r in rs)),
        adopt=int(sum(x['adopted'] for r in rs for x in r['adaptations'])),
        final_gen_frac=[r['final_policy'].get('gen_frac') for r in rs])
def paired(a,b):
    ra = {r['seed']:r['hit_rate'] for r in res if r['arm']==a}
    rb = {r['seed']:r['hit_rate'] for r in res if r['arm']==b}
    d = np.array([ra[s]-rb[s] for s in sorted(ra)])*100
    rng = np.random.default_rng(0)
    boot = [rng.choice(d, len(d), replace=True).mean() for _ in range(10000)]
    return dict(mean_pp=float(d.mean()), ci=[float(np.percentile(boot,2.5)),
                float(np.percentile(boot,97.5))], seeds_pos=int((d>0).sum()), n=len(d))
pairs = {f'{a}-{b}': paired(a,b) for a,b in
         [('rsi_v5','greedy'),('rsi_v5','greedyP'),('rsi_v5','gen_fixed'),
          ('rsi_v5','pool_evo'),('rsi_pool','pool_evo'),('greedyP','greedy'),
          ('gen_fixed','greedy')]}
out = dict(summary=summary, paired=pairs, verification=dict(
    ledger_rows=len(rows), duplicates=dup, max_diff_vs_results=int(maxdiff),
    campaigns=len(res)))
json.dump(out, open(f'{ROOT}/results/summary_full.json','w'), indent=1)
print(json.dumps(out, indent=1))
# figure
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
order = ['random','greedy','greedyP','pool_evo','gen_fixed','rsi_v5','rsi_pool']
fig, ax = plt.subplots(figsize=(8,4.2))
means = [summary[a]['mean'] for a in order]; sds=[summary[a]['sd'] for a in order]
ax.bar(order, means, yerr=sds, capsize=4, color=['grey','steelblue','darkblue','teal','orange','crimson','purple'])
ax.axhline(0.84, ls='--', color='grey', label='pool prevalence 0.84%')
ax.set_ylabel('specificity hit rate @5,000 (%)'); ax.legend()
ax.set_title('Stage 5 generation+specificity arena (8 seeds, mean±SD)')
plt.tight_layout(); plt.savefig(f'{ROOT}/results/stage5_figure.png', dpi=150)
print('figure saved')
