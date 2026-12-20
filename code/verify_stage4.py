#!/usr/bin/env python3
"""Independent Stage 4 verification (addendum perfection pass).

Recomputes headline numbers from the RAW query log + pool cache (not from
metrics/summary JSON), audits pool leakage at sequence level, and runs a
reporting-only band-sensitivity check. Writes results/verification_stage4.json.
Exploratory sensitivity does not change the preregistered criterion.
"""
import collections, csv, hashlib, json, os
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "results")
GDATA = os.path.join(BASE, "data", "gosai")
BAND = (1.10, 1.20)
ARMS = ["random", "greedy", "evolution", "rsi"]
PHASES = ["dev_hepg2", "within_hepg2", "transfer_k562", "transfer_sknsh"]
POOL_ORDER = ["hepg2_dev", "hepg2_val", "hepg2_eval",
              "k562_campaign", "sknsh_campaign", "test"]
CELL_IDX = {"K562": 0, "HepG2": 1, "SKNSH": 2}
POOL_CELL = {"hepg2_dev": "HepG2", "hepg2_val": "HepG2",
             "hepg2_eval": "HepG2", "k562_campaign": "K562",
             "sknsh_campaign": "SKNSH", "test": "HepG2"}

def canon(s):
    comp = str.maketrans("ACGT", "TGCA")
    return min(s, s.translate(comp)[::-1])

def main():
    report = {}
    # ---- pool leakage audit from cache
    z = np.load(os.path.join(GDATA, "pools_stage4.npz"), allow_pickle=False)
    pools = {n: ([b.decode() for b in z[f"{n}_seqs"]], z[f"{n}_y"])
             for n in POOL_ORDER}
    exact = {n: set(s) for n, (s, y) in pools.items()}
    canons = {n: {canon(s) for s in sq} for n, (sq, y) in pools.items()}
    overlaps = {}
    for i, a in enumerate(POOL_ORDER):
        for b in POOL_ORDER[i + 1:]:
            overlaps[f"{a}__{b}"] = {
                "exact_overlap": len(exact[a] & exact[b]),
                "canonical_rc_overlap": len(canons[a] & canons[b])}
    report["pool_overlaps"] = overlaps
    # position-matched thirds, dev vs others (guard should make this 0)
    def thirds(s):
        return {(0, s[:67]), (1, s[67:134]), (2, s[134:])}
    dev_thirds = set()
    for s in pools["hepg2_dev"][0]:
        dev_thirds.update(thirds(s))
    report["dev_third_colliders_remaining"] = {
        n: int(sum(1 for s in pools[n][0] if thirds(s) & dev_thirds))
        for n in POOL_ORDER[1:]}
    # shared 31-mers dev vs transfer pools (homology indicator, reporting)
    def kmers(seqs, k=31):
        out = set()
        for s in seqs:
            for i in range(len(s) - k + 1):
                out.add(s[i:i + k])
        return out
    dev_k = kmers(pools["hepg2_dev"][0])
    report["shared_31mers_with_dev"] = {}
    for n in ["hepg2_eval", "k562_campaign", "sknsh_campaign", "test"]:
        k = kmers(pools[n][0])
        report["shared_31mers_with_dev"][n] = {
            "shared": len(dev_k & k), "pool_unique_31mers": len(k),
            "frac_pool_31mers_shared": len(dev_k & k) / max(len(k), 1)}
    # pool band prevalence recomputed
    report["pool_band_prevalence"] = {
        n: {c: float(np.mean((y[:, CELL_IDX[c]] >= BAND[0])
                              & (y[:, CELL_IDX[c]] <= BAND[1])))
            for c in CELL_IDX} for n, (s, y) in pools.items()}
    report["pool_sizes"] = {n: len(s) for n, (s, y) in pools.items()}

    # ---- recompute campaign metrics from raw query log
    rows = collections.defaultdict(list)   # (arm,seed,phase)->[(idx,label)]
    with open(os.path.join(OUT, "query_log_stage4_full.csv")) as f:
        for r in csv.DictReader(f):
            rows[(r["arm"], int(r["seed"]), r["phase"])].append(
                (int(r["query_index"]), int(r["pool_index"]),
                 float(r["revealed_real_label"])))
    recomputed, dup_total, budget_ok = {}, 0, True
    for key, lst in rows.items():
        lst.sort()
        idxs = [x[1] for x in lst]; labels = np.array([x[2] for x in lst])
        dup_total += len(idxs) - len(set(idxs))
        if len(lst) != 10000:
            budget_ok = False
        recomputed[key] = {
            "n": len(lst),
            "inband_rate": float(np.mean((labels >= BAND[0])
                                         & (labels <= BAND[1]))),
            "mean_abs_err": float(np.mean(np.abs(labels - 1.15)))}
    report["query_log"] = {"campaigns": len(rows),
                           "duplicate_queries_total": int(dup_total),
                           "all_budgets_10000": bool(budget_ok)}
    # compare vs metrics JSON
    metrics = json.load(open(os.path.join(OUT, "metrics_stage4_full.json")))
    max_diff = 0.0
    for m in metrics:
        r = recomputed[(m["arm"], m["seed"], m["phase"])]
        max_diff = max(max_diff,
                       abs(r["inband_rate"] - m["inband_hit_rate"]),
                       abs(r["mean_abs_err"] - m["mean_abs_target_error"]))
    report["max_abs_diff_recomputed_vs_metrics"] = float(max_diff)
    # headline means from recomputed only
    headline = {}
    for phase in PHASES:
        headline[phase] = {}
        for arm in ARMS:
            vals = [recomputed[(arm, s, phase)]["inband_rate"]
                    for s in range(1000, 1010)
                    if (arm, s, phase) in recomputed]
            if vals:
                headline[phase][arm] = {
                    "mean_pct": float(np.mean(vals) * 100),
                    "sd_pct": float(np.std(vals, ddof=1) * 100),
                    "per_seed_pct": [float(v * 100) for v in vals]}
    report["headline_from_query_log"] = headline
    for phase in ["transfer_k562", "transfer_sknsh"]:
        for other in ["greedy", "evolution"]:
            diffs = [(recomputed[("rsi", s, phase)]["inband_rate"]
                      - recomputed[(other, s, phase)]["inband_rate"]) * 100
                     for s in range(1000, 1010)]
            headline[phase][f"rsi_minus_{other}_pp"] = {
                "mean": float(np.mean(diffs)),
                "sd": float(np.std(diffs, ddof=1)),
                "n_positive": int(sum(d > 0 for d in diffs))}
    # labels in log match pool cache at pool_index?
    phase_pool = {"dev_hepg2": "hepg2_dev", "within_hepg2": "hepg2_eval",
                  "transfer_k562": "k562_campaign",
                  "transfer_sknsh": "sknsh_campaign"}
    mismatches = 0; checked = 0
    for (arm, seed, phase), lst in rows.items():
        pool = phase_pool[phase]
        y = pools[pool][1][:, CELL_IDX[POOL_CELL[pool]]]
        for _, pidx, label in lst[::37]:       # deterministic sample
            checked += 1
            if abs(float(y[pidx]) - label) > 1e-9:
                mismatches += 1
    report["log_label_vs_pool_sample"] = {"checked": checked,
                                          "mismatches": mismatches}
    # policy log audit
    policy = json.load(open(os.path.join(OUT, "policy_log_stage4_full.json")))
    report["policy_log"] = {
        "rounds": len(policy),
        "adopted": int(sum(e["adopted_index"] is not None for e in policy)),
        "distinct_candidates": int(sum(e["n_distinct_candidates"]
                                       for e in policy)),
        "adoption_rule_recheck_ok": bool(all(
            (e["adopted_index"] is not None)
            == (e["validation_best_margin"] > e["validation_sd"])
            for e in policy))}
    # ---- band sensitivity (REPORTING ONLY, exploratory)
    sens = {}
    for name, (lo, hi) in {"preregistered_[1.10,1.20]": (1.10, 1.20),
                           "shifted_down_[1.00,1.10]": (1.00, 1.10),
                           "shifted_up_[1.20,1.30]": (1.20, 1.30),
                           "wider_[1.05,1.25]": (1.05, 1.25),
                           "narrower_[1.125,1.175]": (1.125, 1.175)}.items():
        sens[name] = {}
        for phase in ["within_hepg2", "transfer_k562", "transfer_sknsh"]:
            sens[name][phase] = {}
            for arm in ARMS:
                vals = []
                for s in range(1000, 1010):
                    labels = np.array([x[2] for x in
                                       rows[(arm, s, phase)]])
                    vals.append(np.mean((labels >= lo) & (labels <= hi)))
                sens[name][phase][arm] = float(np.mean(vals) * 100)
    report["band_sensitivity_reporting_only_pct"] = sens
    with open(os.path.join(OUT, "verification_stage4.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps({k: report[k] for k in
                      ["pool_overlaps", "dev_third_colliders_remaining",
                       "query_log", "max_abs_diff_recomputed_vs_metrics",
                       "log_label_vs_pool_sample", "policy_log"]}, indent=2))
    print(json.dumps(headline, indent=2))

if __name__ == "__main__":
    main()
