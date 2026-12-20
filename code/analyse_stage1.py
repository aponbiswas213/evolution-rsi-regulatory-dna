#!/usr/bin/env python3
"""Summarise Stage 1 metrics + figure. Real labels only; predictions labelled."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(BASE, "results")
metrics = json.load(open(os.path.join(RES, "metrics_full.json")))
policy = json.load(open(os.path.join(RES, "policy_log_full.json")))
curves = np.load(os.path.join(RES, "best_curves_full.npz"))
arms = ["random", "greedy", "evolution", "rsi"]
summary = {}
for arm in arms:
    rows = [m for m in metrics if m["arm"] == arm]
    summary[arm] = {}
    for key in ["best_found", "best_at_500", "best_at_2000", "mean_queried",
                "top1pct_hit_rate", "best_curve_auc_per_query",
                "test_spearman_prediction_vs_real", "target_error"]:
        v = np.array([r[key] for r in rows], dtype=float)
        summary[arm][key] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)),
                             "per_seed": v.tolist()}
    summary[arm]["queries_to_16p5"] = [r["queries_to_16p5"] for r in rows]
summary["rsi_policy_decisions"] = {
    "proposals": len(policy),
    "adopted": int(sum(p["adopted"] for p in policy)),
    "rolled_back": int(sum(not p["adopted"] for p in policy)),
    "detail": policy}
json.dump(summary, open(os.path.join(RES, "summary_full.json"), "w"), indent=2)
for arm in arms:
    s = summary[arm]
    print(arm, "best", s["best_found"]["mean"], "+-", s["best_found"]["sd"],
          "mean_queried", round(s["mean_queried"]["mean"], 3),
          "+-", round(s["mean_queried"]["sd"], 3),
          "top1%", round(s["top1pct_hit_rate"]["mean"], 4),
          "spearman", round(s["test_spearman_prediction_vs_real"]["mean"], 3))
print("policy proposals", len(policy), "adopted",
      summary["rsi_policy_decisions"]["adopted"])

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for arm in arms:
    cs = np.array([curves[f"{arm}_{i}"] for i in range(10)])
    x = np.arange(1, cs.shape[1] + 1)
    axes[0].plot(x, cs.mean(axis=0), label=arm)
    axes[0].fill_between(x, cs.mean(axis=0) - cs.std(axis=0),
                         cs.mean(axis=0) + cs.std(axis=0), alpha=0.15)
axes[0].set_xscale("log"); axes[0].set_xlabel("queries (real measurements revealed)")
axes[0].set_ylabel("best real expression found so far")
axes[0].set_title("Best-found vs queries (mean ± SD, 10 seeds)\nlabel ceiling = 17")
axes[0].legend(); axes[0].grid(alpha=0.3)
means = [summary[a]["mean_queried"]["mean"] for a in arms]
sds = [summary[a]["mean_queried"]["sd"] for a in arms]
axes[1].bar(arms, means, yerr=sds, capsize=4)
axes[1].set_ylabel("mean real expression of queried sequences")
axes[1].set_title("Mean queried expression at 10,000 queries\n(differentiates arms despite ceiling)")
axes[1].grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(RES, "stage1_figure.png"), dpi=200)
print("figure saved")
