#!/usr/bin/env python3
"""
Stage 4: Gosai human cell-type transfer. See PREREGISTRATION_STAGE4.md
(written before running).

Plain-language summary for Apon
--------------------------------
Guided methods first search in HepG2 (Phase D), where RSI may update its
operator-mixture policy; proposals are validated only on a HepG2 validation
pool under the strict Stage 2 adoption rule. The policy is then FROZEN and
tested within HepG2 (Phase W) and in K562 / SK-N-SH (Phases T), on sequences
never seen in any other pool (locus-cluster-disjoint), with the Phase-D
revealed HepG2 labels as surrogate prior. No K562/SK-N-SH label is used in
development or adoption. Surrogate outputs are PREDICTIONS. Unmeasured
sequences get no invented fitness; evolution is pool-constrained.
"""
import argparse, collections, csv, hashlib, json, os, re, time
from dataclasses import asdict
import multiprocessing as mp

import numpy as np
from scipy import sparse
from scipy.stats import spearmanr

import stage1 as s1
import stage3 as s3

# --- Stage 4 objective: patch stage3 module globals used by its campaign ---
s3.TARGET = 1.15
s3.BAND_LO, s3.BAND_HI = 1.10, 1.20
TARGET, BAND_LO, BAND_HI = s3.TARGET, s3.BAND_LO, s3.BAND_HI

BASE = s1.BASE
GDATA = os.path.join(BASE, "data", "gosai")
TABLE = os.path.join(GDATA, "Table_S2__MPRA_dataset.txt")
OUT = s1.OUT
CELLS = ["K562", "HepG2", "SKNSH"]          # label column order in cache
CELL_IDX = {c: i for i, c in enumerate(CELLS)}
VAL_BUDGET = 2000                            # Stage 2 strict rule
VAL_SEEDS = 3
POOL_ORDER = ["hepg2_dev", "hepg2_val", "hepg2_eval",
              "k562_campaign", "sknsh_campaign", "test"]
POOL_CELL = {"hepg2_dev": "HepG2", "hepg2_val": "HepG2",
             "hepg2_eval": "HepG2", "k562_campaign": "K562",
             "sknsh_campaign": "SKNSH"}

def in_band(y):
    return (y >= BAND_LO) & (y <= BAND_HI)

# ---------------------------------------------------------------- pools
def parse_table():
    ids, chroms, projects, seqs, labels = [], [], [], [], []
    with open(TABLE) as f:
        header = f.readline().rstrip("\n").split("\t")
        idx = {c: i for i, c in enumerate(header)}
        for line in f:
            p = line.rstrip("\n").split("\t")
            ids.append(p[idx["IDs"]]); chroms.append(p[idx["chr"]])
            projects.append(p[idx["data_project"]])
            seqs.append(p[idx["sequence"]].upper())
            labels.append([float(p[idx["K562_log2FC"]]),
                           float(p[idx["HepG2_log2FC"]]),
                           float(p[idx["SKNSH_log2FC"]])])
    return ids, chroms, projects, seqs, np.array(labels)

def locus_clusters(ids, chroms):
    """Cluster row indices: same chromosome, ID positions <200bp apart
    (200nt windows overlap) merge. Ref/alt pairs always co-cluster."""
    pos = np.array([int(re.match(r"^[^:]+:(\d+):", i).group(1)) for i in ids])
    by_chr = collections.defaultdict(list)
    for i, c in enumerate(chroms):
        by_chr[c].append(i)
    clusters = []
    for c, rows in by_chr.items():
        rows.sort(key=lambda i: pos[i])
        cur, prev = [rows[0]], pos[rows[0]]
        for i in rows[1:]:
            if pos[i] - prev >= 200:
                clusters.append(cur); cur = []
            cur.append(i); prev = pos[i]
        clusters.append(cur)
    return clusters

def thirds(s):
    return [(0, s[:67]), (1, s[67:134]), (2, s[134:])]

def prepare_pools(smoke=False):
    cache = os.path.join(GDATA, "pools_stage4_smoke.npz" if smoke
                         else "pools_stage4.npz")
    manifest_path = os.path.join(
        OUT, "stage4_split_manifest_smoke.json" if smoke
        else "stage4_split_manifest.json")
    if os.path.exists(cache) and os.path.exists(manifest_path):
        z = np.load(cache, allow_pickle=False)
        pools = {}
        for name in POOL_ORDER:
            pools[name] = ([b.decode() for b in z[f"{name}_seqs"]],
                           z[f"{name}_y"])          # y: (n,3) K562/HepG2/SKNSH
        with open(manifest_path) as f:
            return pools, json.load(f)

    sizes = ({"hepg2_dev": 20000, "hepg2_val": 5000, "hepg2_eval": 20000,
              "k562_campaign": 20000, "sknsh_campaign": 20000, "test": 5000}
             if smoke else
             {"hepg2_dev": 60000, "hepg2_val": 20000, "hepg2_eval": 60000,
              "k562_campaign": 60000, "sknsh_campaign": 60000, "test": 20000})
    ids, chroms, projects, seqs, labels = parse_table()
    clusters = locus_clusters(ids, chroms)
    rng = np.random.default_rng(20261220)
    order = rng.permutation(len(clusters))
    assigned, pos = {}, 0
    for name in POOL_ORDER:
        rows = []
        while len(rows) < sizes[name] and pos < len(order):
            rows.extend(clusters[order[pos]]); pos += 1
        assigned[name] = rows
    unused = int(sum(len(clusters[i]) for i in order[pos:]))

    pools = {name: ([seqs[i] for i in rows], labels[rows])
             for name, rows in assigned.items()}
    proj_counts = {name: dict(collections.Counter(projects[i] for i in rows))
                   for name, rows in assigned.items()}

    # canonical exact/RC dedup across pools (dev first, later pools lose)
    seen, dup_removed = set(), {}
    for name in POOL_ORDER:
        keep = []
        for i, s in enumerate(pools[name][0]):
            h = s3.canon_hash(s)
            if h in seen:
                continue
            seen.add(h); keep.append(i)
        keep = np.array(keep, dtype=int)
        dup_removed[name] = int(len(pools[name][0]) - len(keep))
        pools[name] = ([pools[name][0][i] for i in keep], pools[name][1][keep])

    # segment-collider guard vs hepg2_dev (exact position-matched thirds)
    ref_segs = set()
    for s in pools["hepg2_dev"][0]:
        ref_segs.update(thirds(s))
    seg_removed = {}
    for name in POOL_ORDER[1:]:
        keep = [i for i, s in enumerate(pools[name][0])
                if not any(t in ref_segs for t in thirds(s))]
        keep = np.array(keep, dtype=int)
        seg_removed[name] = int(len(pools[name][0]) - len(keep))
        pools[name] = ([pools[name][0][i] for i in keep], pools[name][1][keep])

    manifest = {"seed": 20261220, "smoke": smoke, "table_rows": len(seqs),
                "n_locus_clusters": len(clusters), "unused_rows": unused,
                "canonical_dup_removed": dup_removed,
                "segment_colliders_removed": seg_removed,
                "band": [BAND_LO, BAND_HI], "pools": {}}
    save = {}
    for name, (sq, y) in pools.items():
        manifest["pools"][name] = {
            "n": len(sq), "projects": proj_counts[name],
            "sha256_of_sequences":
                hashlib.sha256("\n".join(sq).encode()).hexdigest(),
            "label_mean": {c: float(y[:, CELL_IDX[c]].mean()) for c in CELLS},
            "band_prevalence": {c: float(in_band(y[:, CELL_IDX[c]]).mean())
                                for c in CELLS}}
        save[f"{name}_seqs"] = np.array([s.encode() for s in sq])
        save[f"{name}_y"] = y
    os.makedirs(GDATA, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    np.savez(cache, **save)
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)
    return pools, manifest

# ---------------------------------------------------------------- validation
def validate_candidates_strict(current, candidates, val):
    """Stage 2 strict adoption: 2,000 queries x 3 seeds on hepg2_val;
    adopt best candidate only if mean margin > between-seed SD of current;
    else rollback. (Stage 3's looser rule caused winner's-curse harm.)"""
    val_X, val_y = val
    def score(pol):
        rates = []
        for vs in range(VAL_SEEDS):
            m, *_ = s3.run_campaign(
                val_X, val_y, "evolution", seed=9000 + vs,
                budget=VAL_BUDGET, phase="validation",
                policy=s3.Policy2(**{**asdict(pol),
                                     "weights": tuple(pol.weights)}))
            rates.append(m["inband_hit_rate"])
        return rates
    cur = score(current)
    cand_scores = [score(c) for c in candidates]
    cur_mean = float(np.mean(cur))
    sd = float(np.std(cur, ddof=1)) if len(cur) > 1 else 0.0
    cand_means = [float(np.mean(s)) for s in cand_scores]
    best = int(np.argmax(cand_means)) if cand_means else None
    margin = float(cand_means[best] - cur_mean) if best is not None else None
    adopted = best if (best is not None and margin > sd) else None
    return {"validation_current_inband_rate": cur,
            "validation_candidate_inband_rates": cand_scores,
            "validation_sd": sd, "validation_best_margin": margin,
            "adopted_index": adopted, "n_candidates": len(candidates),
            "n_distinct_candidates": len({c.key() for c in candidates})}

# RSI campaign with strict validation: wrap stage3.run_campaign by swapping
# its validator (module-level name lookup inside run_campaign).
s3.validate_candidates = lambda cur, cands, val, round_index=0: \
    validate_candidates_strict(cur, cands, val)

# Solver implementation note (see PREREGISTRATION_STAGE4.md amendment):
# same ridge model/lambdas as Stage 3, CG relative-residual tolerance 1e-8
# instead of 1e-12 (prediction difference <0.0007 log2FC on a 15k-train
# check; ~1.55x fewer iterations under this VM's CPU cap).
def _fit_tol(self, X, y):
    self.mu = float(y.mean()); yc = y - self.mu
    b = X.T @ yc; self.ws = []
    for lam in s3.LAMBDAS:
        w = np.zeros(X.shape[1]); r = b.copy(); p = r.copy(); rs = r @ r
        for _ in range(300):
            Ap = X.T @ (X @ p) + lam * p
            alpha = rs / (p @ Ap + 1e-12)
            w += alpha * p; r -= alpha * Ap; rs_new = r @ r
            if rs_new < 1e-8 * (b @ b + 1e-12):
                break
            p = r + (rs_new / rs) * p; rs = rs_new
        self.ws.append(w)
    return self
s3.Surrogate3.fit = _fit_tol

# ---------------------------------------------------------------- worker
G = {}   # globals shared via fork: X, y (per pool, phase-cell labels), test

def run_arm_seed(task):
    arm, seed, budget = task
    X, y = G["X"], G["y"]
    rows, metrics, curves, policy_log = [], [], {}, []
    prior_X = prior_y = None
    policy = s3.Policy2()
    if arm != "random":
        m, q_idx, q_y, cum, policy = s3.run_campaign(
            X["hepg2_dev"], y["hepg2_dev"], arm, seed, budget,
            phase="dev_hepg2", policy=policy, log_rows=rows,
            allow_rsi=(arm == "rsi"),
            val=(X["hepg2_val"], y["hepg2_val"]) if arm == "rsi" else None,
            policy_log=policy_log if arm == "rsi" else None)
        metrics.append(m); curves[f"{arm}_{seed}_dev"] = cum
        prior_X, prior_y = X["hepg2_dev"][q_idx], q_y
        # prior-only surrogate Spearman per cell on test pool (reporting)
        surr0 = s3.Surrogate3().fit(prior_X, prior_y)
        pred0 = surr0.predict(G["X_test"])
        for c in CELLS:
            m[f"prior_only_test_spearman_{c}"] = float(spearmanr(
                pred0, G["y_test"][:, CELL_IDX[c]]).statistic)
    for phase, pool in [("within_hepg2", "hepg2_eval"),
                        ("transfer_k562", "k562_campaign"),
                        ("transfer_sknsh", "sknsh_campaign")]:
        m, q_idx, q_y, cum, _ = s3.run_campaign(
            X[pool], y[pool], arm, seed, budget, phase=phase,
            policy=s3.Policy2(**{**asdict(policy),
                                 "weights": tuple(policy.weights)}),
            prior_X=prior_X, prior_y=prior_y, log_rows=rows)
        # post-campaign surrogate Spearman on test pool, this phase's cell
        cell = POOL_CELL[pool]
        if prior_X is not None:
            Xtr = sparse.vstack([prior_X, X[pool][q_idx]]).tocsr()
            ytr = np.concatenate([prior_y, q_y])
        else:
            Xtr, ytr = X[pool][q_idx], q_y
        surr = s3.Surrogate3().fit(Xtr, ytr)
        m[f"post_campaign_test_spearman_{cell}"] = float(spearmanr(
            surr.predict(G["X_test"]),
            G["y_test"][:, CELL_IDX[cell]]).statistic)
        metrics.append(m); curves[f"{arm}_{seed}_{phase}"] = cum
    return arm, seed, metrics, curves, policy_log, rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--budget", type=int, default=10000)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    pools, manifest = prepare_pools(smoke=args.smoke)
    print("MANIFEST", json.dumps(manifest["pools"]), flush=True)
    print("dup removed", manifest["canonical_dup_removed"],
          "segment colliders", manifest["segment_colliders_removed"],
          "unused", manifest["unused_rows"], flush=True)
    G["X"] = {name: s3.encode_features(pools[name][0])
              for name in POOL_ORDER if name != "test"}
    G["y"] = {name: pools[name][1][:, CELL_IDX[POOL_CELL[name]]]
              for name in POOL_ORDER if name != "test"}
    G["X_test"] = s3.encode_features(pools["test"][0])
    G["y_test"] = pools["test"][1]
    tag = "stage4_smoke" if args.smoke else "stage4_full"
    # smoke budget 4000 so the RSI validation path (round at 2,000) runs
    budget = 4000 if args.smoke else args.budget
    n_seeds = 2 if args.smoke else args.seeds
    tasks = [(arm, 1000 + i, budget)
             for i in range(n_seeds)
             for arm in ["random", "greedy", "evolution", "rsi"]]
    # per-task checkpointing (runtime restart on 2026-12-20 lost 17 tasks
    # held only in memory; checkpoints make the run resumable, identical
    # tasks/seeds/design)
    ckpt_dir = os.path.join(OUT, f"{tag}_checkpoints")
    os.makedirs(ckpt_dir, exist_ok=True)
    all_metrics, curves, policy_log, all_rows = [], {}, [], []
    pending = []
    for task in tasks:
        arm, seed, _ = task
        path = os.path.join(ckpt_dir, f"{arm}_{seed}.json")
        if os.path.exists(path):
            with open(path) as f:
                saved = json.load(f)
            all_metrics.extend(saved["metrics"])
            curves.update({k: np.array(v) for k, v in saved["curves"].items()})
            policy_log.extend(saved["policy_log"])
            all_rows.extend(saved["rows"])
            print("checkpoint loaded", arm, seed, flush=True)
        else:
            pending.append(task)
    ctx = mp.get_context("fork")
    with ctx.Pool(args.workers) as pool:
        for arm, seed, metrics, cv, plog, rows in pool.imap_unordered(
                run_arm_seed, pending):
            with open(os.path.join(ckpt_dir, f"{arm}_{seed}.json"), "w") as f:
                json.dump({"metrics": metrics,
                           "curves": {k: [int(x) for x in v]
                                      for k, v in cv.items()},
                           "policy_log": plog, "rows": rows}, f)
            all_metrics.extend(metrics); curves.update(cv)
            policy_log.extend(plog); all_rows.extend(rows)
            summ = {m["phase"]: round(m["inband_hit_rate"], 4)
                    for m in metrics}
            print(arm, seed, summ, "elapsed", round(time.time() - t0),
                  flush=True)
    all_metrics.sort(key=lambda m: (m["seed"], m["arm"], m["phase"]))
    policy_log.sort(key=lambda e: (e["arm_seed"], e["at_queries"]))
    with open(os.path.join(OUT, f"query_log_{tag}.csv"), "w", newline="") as lf:
        w = csv.writer(lf)
        w.writerow(["arm", "seed", "phase", "query_index", "pool_index",
                    "revealed_real_label", "source", "policy_version"])
        w.writerows(all_rows)
    np.savez(os.path.join(OUT, f"inband_curves_{tag}.npz"), **curves)
    with open(os.path.join(OUT, f"metrics_{tag}.json"), "w") as f:
        json.dump(all_metrics, f, indent=2)
    with open(os.path.join(OUT, f"policy_log_{tag}.json"), "w") as f:
        json.dump(policy_log, f, indent=2)
    print("DONE", tag, "seconds", round(time.time() - t0))

if __name__ == "__main__":
    main()
