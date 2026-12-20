#!/usr/bin/env python3
"""Summarise Stage 2 metrics + figure. Reads results/metrics_stage2_full.json."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "results")

def main():
    with open(os.path.join(OUT, "metrics_stage2_full.json")) as f:
        metrics = json.load(f)
    with open(os.path.join(OUT, "policy_log_stage2_full.json")) as f:
        plog = json.load(f)
    arms = ["random", "greedy", "evolution", "rsi"]
    phases = ["dev_complex", "within_complex", "transfer_defined"]
    summary = {}
    for phase in phases:
        summary[phase] = {}
        for arm in arms:
            ms = [m for m in metrics if m["arm"] == arm and m["phase"] == phase]
            if not ms:
                continue
            def agg(key):
                vals = [m[key] for m in ms if m.get(key) is not None]
                return {"mean": float(np.mean(vals)), "sd": float(np.std(vals, ddof=1)),
                        "per_seed": vals} if vals else None
            summary[phase][arm] = {
                "inband_hit_rate": agg("inband_hit_rate"),
                "mean_abs_target_error": agg("mean_abs_target_error"),
                "queries_to_100_inband": agg("queries_to_100_inband"),
                "inband_rate_at_500": agg("inband_rate_at_500"),
                "inband_rate_at_2000": agg("inband_rate_at_2000"),
                "defined_test_spearman": agg("defined_test_spearman_prediction_vs_real"),
                "prior_only_defined_test_spearman": agg("prior_only_defined_test_spearman"),
            }
    # transfer drop per arm/seed
    summary["transfer_drop"] = {}
    for arm in arms:
        drops = []
        for seed in range(1000, 1010):
            w = [m for m in metrics if m["arm"] == arm and m["seed"] == seed
                 and m["phase"] == "within_complex"]
            t = [m for m in metrics if m["arm"] == arm and m["seed"] == seed
                 and m["phase"] == "transfer_defined"]
            if w and t:
                drops.append(w[0]["inband_hit_rate"] - t[0]["inband_hit_rate"])
        if drops:
            summary["transfer_drop"][arm] = {
                "mean": float(np.mean(drops)), "sd": float(np.std(drops, ddof=1)),
                "per_seed": drops}
    # paired RSI - evolution / RSI - greedy in transfer phase
    summary["paired_transfer"] = {}
    for other in ["evolution", "greedy", "random"]:
        diffs = []
        for seed in range(1000, 1010):
            r = [m for m in metrics if m["arm"] == "rsi" and m["seed"] == seed
                 and m["phase"] == "transfer_defined"][0]
            o = [m for m in metrics if m["arm"] == other and m["seed"] == seed
                 and m["phase"] == "transfer_defined"][0]
            diffs.append(r["inband_hit_rate"] - o["inband_hit_rate"])
        summary["paired_transfer"][f"rsi_minus_{other}"] = {
            "mean": float(np.mean(diffs)), "sd": float(np.std(diffs, ddof=1)),
            "per_seed": diffs}
    adopted = [e for e in plog if e["adopted_index"] is not None]
    summary["policy"] = {
        "proposal_rounds": len(plog),
        "candidates_generated": int(sum(e["n_candidates"] for e in plog)),
        "distinct_candidates": int(sum(e["n_distinct_candidates"] for e in plog)),
        "adopted_rounds": len(adopted),
        "adopted_indices": [e["adopted_index"] for e in adopted],
    }
    with open(os.path.join(OUT, "summary_stage2_full.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))

    # figure: cumulative in-band hits (transfer) + transfer drop bars
    curves = np.load(os.path.join(OUT, "inband_curves_stage2_full.npz"))
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for arm in arms:
        cs = np.stack([curves[f"{arm}_{s}_transfer_defined"] for s in range(1000, 1010)])
        x = np.arange(1, cs.shape[1] + 1)
        axes[0].plot(x, cs.mean(0), label=arm)
        axes[0].fill_between(x, cs.mean(0) - cs.std(0, ddof=1),
                             cs.mean(0) + cs.std(0, ddof=1), alpha=0.2)
    axes[0].set_xlabel("queries in defined medium (transfer phase)")
    axes[0].set_ylabel("cumulative in-band hits (real labels)")
    axes[0].set_title("Stage 2 transfer: cumulative in-band hits, mean ± SD (10 seeds)")
    axes[0].legend()
    drops = [summary["transfer_drop"][a]["mean"] * 100 for a in arms]
    errs = [summary["transfer_drop"][a]["sd"] * 100 for a in arms]
    axes[1].bar(arms, drops, yerr=errs, capsize=4)
    axes[1].axhline(0, color="black", linewidth=0.8)
    axes[1].set_ylabel("transfer drop (percentage points)\nwithin-complex minus defined in-band rate")
    axes[1].set_title("Transfer drop by arm, mean ± SD")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "stage2_figure.png"), dpi=150)
    print("figure saved")

if __name__ == "__main__":
    main()
