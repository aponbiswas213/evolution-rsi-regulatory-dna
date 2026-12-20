#!/usr/bin/env python3
import os, json, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import V2, in_band
RES = os.path.join(V2, "results")

def main(tag='full'):
    with open(os.path.join(RES, f'test_metrics_{tag}.json')) as f:
        metrics = json.load(f)
    arms = []
    for m in metrics:
        if m['arm'] not in arms: arms.append(m['arm'])
    summary = {}
    for arm in arms:
        ms = [m for m in metrics if m['arm'] == arm]
        ms.sort(key=lambda m: m['seed'])
        rates = np.array([m['inband_hit_rate'] for m in ms])
        summary[arm] = {
            'n_seeds': len(ms), 'inband_mean': float(rates.mean()),
            'inband_sd': float(rates.std(ddof=1)) if len(rates) > 1 else 0.0,
            'rates_by_seed': rates.tolist(),
            'mean_abs_err': float(np.mean([m['mean_abs_err'] for m in ms])),
            'queries_to_100_mean': float(np.mean(
                [m['queries_to_100'] for m in ms if m['queries_to_100']])),
            'inband_at_500': float(np.mean([m.get('inband_at_500', np.nan) for m in ms])),
            'inband_at_2000': float(np.mean([m.get('inband_at_2000', np.nan) for m in ms])),
            'hit_portfolio_mean_cosine': float(np.mean(
                [m.get('hit_portfolio_mean_cosine', np.nan) for m in ms])),
            'duplicates': int(sum(m['duplicate_queries'] for m in ms)),
        }
    for ref in ('greedy', 'ucb_greedy', 'fixed_evolution', 'rsi_v1'):
        if ref in summary and 'rsi_v2' in summary:
            d = np.array(summary['rsi_v2']['rates_by_seed']) - \
                np.array(summary[ref]['rates_by_seed'])
            summary[f'rsi_v2_minus_{ref}'] = {
                'mean_pp': float(d.mean() * 100),
                'sd_pp': float(d.std(ddof=1) * 100) if len(d) > 1 else 0.0,
                'seeds_positive': int((d > 0).sum()), 'n': len(d),
                'paired_pp_by_seed': (d * 100).tolist()}
    with open(os.path.join(RES, f'summary_{tag}.json'), 'w') as f:
        json.dump(summary, f, indent=2)
    for arm in arms:
        s = summary[arm]
        print(f"{arm:22s} {s['inband_mean']*100:.2f}% ± {s['inband_sd']*100:.2f}  "
              f"err {s['mean_abs_err']:.3f}  q100 {s['queries_to_100_mean']:.0f}")
    for k, v in summary.items():
        if k.startswith('rsi_v2_minus'):
            print(k, f"{v['mean_pp']:+.3f} pp ± {v['sd_pp']:.3f}, "
                     f"{v['seeds_positive']}/{v['n']} seeds positive")
    # figure
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, 2, figsize=(13, 5))
        labels = [a.replace('_', '\n') for a in arms]
        means = [summary[a]['inband_mean'] * 100 for a in arms]
        sds = [summary[a]['inband_sd'] * 100 for a in arms]
        colors = ['#b2182b' if a == 'rsi_v2' else '#2166ac' if a in
                  ('greedy', 'ucb_greedy') else '#7f7f7f' for a in arms]
        axes[0].bar(range(len(arms)), means, yerr=sds, capsize=3, color=colors)
        axes[0].set_xticks(range(len(arms))); axes[0].set_xticklabels(labels, fontsize=8)
        axes[0].set_ylabel('Transfer in-band hit rate @10k (%)')
        axes[0].set_title('RSI v2 vs baselines/ablations (defined medium)')
        # meta evolution history
        with open(os.path.join(RES, 'meta_evolution.json')) as f:
            meta = json.load(f)
        hist = meta['history']
        axes[1].plot([h['gen'] for h in hist], [h['best_raw'] * 100 for h in hist],
                     marker='o', label='best policy (inner campaigns)')
        axes[1].plot([h['gen'] for h in hist], [h['median_raw'] * 100 for h in hist],
                     marker='s', label='median policy')
        axes[1].set_xlabel('Policy generation'); axes[1].set_ylabel('Inner-campaign in-band (%)')
        axes[1].set_title('Policy-genome evolution on complex meta pool')
        axes[1].legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(RES, 'rsi_v2_figure.png'), dpi=150)
        print('figure saved')
    except Exception as e:
        print('figure failed', e)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'full')
