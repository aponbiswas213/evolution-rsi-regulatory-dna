#!/usr/bin/env python3
"""Stage 4 analysis: summary JSON + figure from metrics/policy logs."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "results")
ARMS = ["random", "greedy", "evolution", "rsi"]
PHASES = ["dev_hepg2", "within_hepg2", "transfer_k562", "transfer_sknsh"]
POOL_OF_PHASE = {"dev_hepg2": "hepg2_dev", "within_hepg2": "hepg2_eval",
                 "transfer_k562": "k562_campaign",
                 "transfer_sknsh": "sknsh_campaign"}
CELL_OF_PHASE = {"dev_hepg2": "HepG2", "within_hepg2": "HepG2",
                 "transfer_k562": "K562", "transfer_sknsh": "SKNSH"}

def mean_sd(v):
    v = np.array([x for x in v if x is not None], dtype=float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
            "n": int(len(v)), "values": [float(x) for x in v]}

def main(tag="stage4_full"):
    metrics = json.load(open(os.path.join(OUT, f"metrics_{tag}.json")))
    policy = json.load(open(os.path.join(OUT, f"policy_log_{tag}.json")))
    manifest = json.load(open(os.path.join(
        OUT, "stage4_split_manifest.json" if tag.endswith("full")
        else "stage4_split_manifest_smoke.json")))
    by = {(m["arm"], m["seed"], m["phase"]): m for m in metrics}
    seeds = sorted({m["seed"] for m in metrics})
    summary = {"tag": tag, "seeds": seeds, "arms": {}, "paired": {},
               "manifest_pools": manifest["pools"],
               "duplicate_queries_total": int(sum(
                   m["duplicate_queries"] for m in metrics))}
    for arm in ARMS:
        summary["arms"][arm] = {}
        for phase in PHASES:
            ms = [by[(arm, s, phase)] for s in seeds if (arm, s, phase) in by]
            if not ms:
                continue
            prev = manifest["pools"][POOL_OF_PHASE[phase]]["band_prevalence"][
                CELL_OF_PHASE[phase]]
            entry = {
                "inband_hit_rate": mean_sd([m["inband_hit_rate"] for m in ms]),
                "pool_band_prevalence": prev,
                "prevalence_normalised_lift": mean_sd(
                    [m["inband_hit_rate"] / prev for m in ms]),
                "mean_abs_target_error": mean_sd(
                    [m["mean_abs_target_error"] for m in ms]),
                "queries_to_50_inband": mean_sd(
                    [m["queries_to_50_inband"] for m in ms]),
                "queries_to_100_inband": mean_sd(
                    [m["queries_to_100_inband"] for m in ms]),
                "inband_rate_at_500": mean_sd(
                    [m.get("inband_rate_at_500") for m in ms]),
                "inband_rate_at_2000": mean_sd(
                    [m.get("inband_rate_at_2000") for m in ms]),
            }
            cell = CELL_OF_PHASE[phase]
            key = f"post_campaign_test_spearman_{cell}"
            if any(key in m for m in ms):
                entry[key] = mean_sd([m.get(key) for m in ms])
            summary["arms"][arm][phase] = entry
        # prior-only spearman (stored on dev metrics)
        ms = [by[(arm, s, "dev_hepg2")] for s in seeds
              if (arm, s, "dev_hepg2") in by]
        for cell in ["K562", "HepG2", "SKNSH"]:
            key = f"prior_only_test_spearman_{cell}"
            if ms and key in ms[0]:
                summary["arms"][arm][key] = mean_sd([m[key] for m in ms])
    for phase in PHASES[1:]:
        summary["paired"][phase] = {}
        for other in ["greedy", "evolution", "random"]:
            diffs = [by[("rsi", s, phase)]["inband_hit_rate"]
                     - by[(other, s, phase)]["inband_hit_rate"]
                     for s in seeds
                     if ("rsi", s, phase) in by and (other, s, phase) in by]
            summary["paired"][phase][f"rsi_minus_{other}"] = {
                **mean_sd(diffs),
                "n_positive": int(sum(d > 0 for d in diffs))}
        # transfer drop / lift ratio vs within (guided arms)
        if phase != "within_hepg2":
            summary["paired"][phase]["transfer_drop_pp"] = {}
            summary["paired"][phase]["lift_ratio_vs_within"] = {}
            for arm in ARMS:
                drops, ratios = [], []
                for s in seeds:
                    if (arm, s, phase) in by and (arm, s, "within_hepg2") in by:
                        drops.append(by[(arm, s, "within_hepg2")]["inband_hit_rate"]
                                     - by[(arm, s, phase)]["inband_hit_rate"])
                        lw = summary["arms"][arm]["within_hepg2"][
                            "prevalence_normalised_lift"]["values"]
                        lt = summary["arms"][arm][phase][
                            "prevalence_normalised_lift"]["values"]
                        ratios = [a / b for a, b in zip(lt, lw)]
                summary["paired"][phase]["transfer_drop_pp"][arm] = mean_sd(drops)
                summary["paired"][phase]["lift_ratio_vs_within"][arm] = mean_sd(ratios)
    adopted = [e for e in policy if e["adopted_index"] is not None]
    summary["rsi_proposals"] = {
        "rounds": len(policy),
        "distinct_candidates_total": int(sum(
            e["n_distinct_candidates"] for e in policy)),
        "adopted_rounds": len(adopted),
        "mean_best_margin_pp": float(np.mean(
            [e["validation_best_margin"] for e in policy]) * 100) if policy else None,
        "mean_validation_sd_pp": float(np.mean(
            [e["validation_sd"] for e in policy]) * 100) if policy else None,
        "adopted_weights": [e["candidates"][e["adopted_index"]]["weights"]
                            for e in adopted],
        "final_rsi_policies": [
            by[("rsi", s, "dev_hepg2")]["final_policy"] for s in seeds
            if ("rsi", s, "dev_hepg2") in by],
    }
    # criterion verdict
    verdict = {}
    for phase in ["transfer_k562", "transfer_sknsh"]:
        rsi = summary["arms"]["rsi"][phase]["inband_hit_rate"]["mean"]
        verdict[phase] = {
            "rsi_beats_greedy": bool(rsi > summary["arms"]["greedy"][phase]
                                     ["inband_hit_rate"]["mean"]),
            "rsi_beats_evolution": bool(rsi > summary["arms"]["evolution"][phase]
                                        ["inband_hit_rate"]["mean"]),
            "paired_rsi_minus_evolution_positive": bool(
                summary["paired"][phase]["rsi_minus_evolution"]["mean"] > 0)}
    verdict["criterion_met"] = bool(all(
        all(v.values()) for v in verdict.values()))
    summary["criterion"] = verdict
    with open(os.path.join(OUT, f"summary_{tag}.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps({"criterion": verdict,
                      "transfer": {p: {a: round(summary["arms"][a][p]
                          ["inband_hit_rate"]["mean"] * 100, 3) for a in ARMS}
                          for p in ["within_hepg2", "transfer_k562",
                                    "transfer_sknsh"]},
                      "proposals": {k: summary["rsi_proposals"][k] for k in
                          ["rounds", "adopted_rounds",
                           "distinct_candidates_total"]}}, indent=2))
    make_figure(summary, tag)

def make_figure(summary, tag):
    curves = np.load(os.path.join(OUT, f"inband_curves_{tag}.npz"))
    seeds = summary["seeds"]
    colours = {"random": "#888888", "greedy": "#1f77b4",
               "evolution": "#2ca02c", "rsi": "#d62728"}
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), sharey=True)
    for ax, phase, title in zip(
            axes, ["within_hepg2", "transfer_k562", "transfer_sknsh"],
            ["Within HepG2 (frozen)", "Transfer K562 (frozen)",
             "Transfer SK-N-SH (frozen)"]):
        for arm in ARMS:
            rates = []
            for s in seeds:
                key = f"{arm}_{s}_{phase}"
                if key in curves:
                    cum = curves[key]
                    rates.append(cum / np.arange(1, len(cum) + 1) * 100)
            if rates:
                r = np.array(rates); x = np.arange(1, r.shape[1] + 1)
                ax.plot(x, r.mean(0), label=arm, color=colours[arm], lw=2)
                ax.fill_between(x, r.mean(0) - r.std(0, ddof=1),
                                r.mean(0) + r.std(0, ddof=1),
                                color=colours[arm], alpha=0.15)
        prev = summary["arms"]["random"][phase]["pool_band_prevalence"] * 100
        ax.axhline(prev, color="k", ls=":", lw=1,
                   label=f"pool prevalence {prev:.2f}%")
        ax.set_title(title); ax.set_xlabel("queries")
        ax.set_xlim(200, 10000); ax.set_ylim(0, 5); ax.grid(alpha=0.3)
    axes[0].set_ylabel("cumulative in-band hit rate (%)")
    axes[0].legend(fontsize=8)
    fig.suptitle("Stage 4 Gosai human cell-type transfer — in-band "
                 "[1.10, 1.20] log2FC, mean ± SD, 10 seeds")
    fig.tight_layout()
    path = os.path.join(OUT, "stage4_figure.png")
    fig.savefig(path, dpi=150)
    print("figure", path)

if __name__ == "__main__":
    main()
