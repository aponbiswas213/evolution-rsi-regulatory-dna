#!/usr/bin/env python3
"""
Stage 3: surrogate upgrade, re-test RSI vs greedy (Vaishnav transfer).
See PREREGISTRATION_STAGE3.md (written before running).

Plain-language summary for Apon
--------------------------------
Guided methods first search in complex medium (Phase D), where RSI may update
its operator-mixture policy using operator credit assignment; proposals are
validated only on a complex-medium validation pool. The policy is then FROZEN
and tested in defined medium (Phase T) on sequences never seen in any pool,
with the complex revealed labels as a surrogate prior. Phase W repeats the
frozen test in complex medium so transfer drop can be measured. No defined
label is used in development or adoption. Surrogate outputs are PREDICTIONS.
Unmeasured sequences get no invented fitness; evolution is pool-constrained.
"""
import argparse, csv, hashlib, json, os, time
from dataclasses import dataclass, asdict, field

import numpy as np
from scipy import sparse
from scipy.stats import spearmanr

import stage1 as s1   # encode_kmers, Surrogate, zscore, revcomp, constants

BASE = s1.BASE
VDATA = os.path.join(BASE, "data", "vaishnav")
OUT = s1.OUT
TARGET = 13.5
BAND_LO, BAND_HI = 13.25, 13.75
OPERATORS = ["inherit", "greedy", "explore", "diverse"]
VAL_BUDGET = 4000
VAL_SEEDS = 4
N_CANDIDATES = 8

def in_band(y):
    return (y >= BAND_LO) & (y <= BAND_HI)

# ---------------------------------------------------------------- surrogate
# Stage 3 upgrade: 5-mer + 6-mer counts + position-binned 5-mers (8 bins),
# ridge ensemble over lambda {0.03,0.1,0.3}; prediction = mean, uncertainty
# = ensemble SD (crude, labelled). Outputs are PREDICTIONS, not measurements.
LAMBDAS = (0.03, 0.1, 0.3)
def _codes(seqs):
    mp = {"A":0,"C":1,"G":2,"T":3}
    L = max(len(s) for s in seqs)
    a = np.full((len(seqs), L), 4, dtype=np.uint8)
    for i, s in enumerate(seqs):
        for j, ch in enumerate(s):
            a[i, j] = mp.get(ch, 4)
    return a
def _kmer_block(a, k, bins=1):
    n, L = a.shape; W = L - k + 1
    idx = np.zeros((n, W), dtype=np.int32); valid = np.ones((n, W), bool)
    for j in range(k):
        seg = a[:, j:j+W]; valid &= seg < 4
        idx = idx * 4 + np.where(seg < 4, seg, 0)
    if bins > 1:
        idx = idx + (np.arange(W) * bins // W)[None, :] * (4 ** k)
    rows = np.repeat(np.arange(n), W); m = valid.ravel()
    return sparse.csr_matrix(
        (np.full(int(m.sum()), 1.0 / W, np.float32),
         (rows[m], idx.ravel()[m])), shape=(n, bins * 4 ** k))
def encode_features(seqs):
    a = _codes(seqs)
    return sparse.hstack([_kmer_block(a, 5), _kmer_block(a, 6),
                          _kmer_block(a, 5, bins=8)]).tocsr()
class Surrogate3:
    def fit(self, X, y):
        self.mu = float(y.mean()); yc = y - self.mu
        b = X.T @ yc; self.ws = []
        for lam in LAMBDAS:
            w = np.zeros(X.shape[1]); r = b.copy(); p = r.copy(); rs = r @ r
            for _ in range(300):
                Ap = X.T @ (X @ p) + lam * p
                alpha = rs / (p @ Ap + 1e-12)
                w += alpha * p; r -= alpha * Ap; rs_new = r @ r
                if rs_new < 1e-12 * (b @ b + 1e-12):
                    break
                p = r + (rs_new / rs) * p; rs = rs_new
            self.ws.append(w)
        return self
    def predict(self, X):
        return self.mu + X @ np.mean(self.ws, axis=0)
    def predict_with_uncertainty(self, X):
        preds = np.stack([self.mu + X @ w for w in self.ws])
        return preds.mean(0), preds.std(0)

# ---------------------------------------------------------------- policy
@dataclass
class Policy2:
    version: int = 0
    weights: tuple = (0.55, 0.20, 0.15, 0.10)   # inherit/greedy/explore/diverse
    w_inherit: float = 0.5
    noise: float = 0.30
    top_parents: int = 50

    def key(self):
        return (tuple(round(w, 4) for w in self.weights),
                round(self.w_inherit, 4), round(self.noise, 4), self.top_parents)

def normalise_weights(w):
    w = np.maximum(np.asarray(w, dtype=float), 0.02)
    return tuple((w / w.sum()).tolist())

# ---------------------------------------------------------------- pools
def stride_sample(path, stride, offset, cap):
    """Every `stride`-th line starting at `offset`. File order was checked to
    look random (head label mean matches full-file marginal); stride sampling
    is disclosed in the report. Returns (seqs, labels, n_lines_total)."""
    seqs, labels, total = [], [], 0
    with open(path) as f:
        for i, line in enumerate(f):
            total = i + 1
            if i >= offset and (i - offset) % stride == 0 and len(seqs) < cap:
                parts = line.rstrip("\n").split("\t")
                if len(parts) >= 2:
                    try:
                        labels.append(float(parts[1])); seqs.append(parts[0].upper())
                    except ValueError:
                        pass
    return seqs, np.array(labels), total

def canon_hash(s):
    canon = min(s, s1.revcomp(s))
    return int.from_bytes(hashlib.blake2b(canon.encode(), digest_size=8).digest(), "little")

def dedup(seqs, labels, seen_hashes):
    keep_s, keep_y, dropped = [], [], 0
    for s, y in zip(seqs, labels):
        h = canon_hash(s)
        if h in seen_hashes:
            dropped += 1; continue
        seen_hashes.add(h); keep_s.append(s); keep_y.append(y)
    return keep_s, np.array(keep_y), dropped

def variable_region(s):
    return s[17:-13] if len(s) == 110 else s

def drop_segment_colliders(pools, ref_name, names):
    """Remove from `names` pools any sequence sharing an exact 27bp segment
    (same third of variable region) with the reference pool (Stage 1 guard)."""
    ref_segs = set()
    for s in pools[ref_name][0]:
        v = variable_region(s)
        if len(v) >= 60:
            for t, seg in enumerate([v[:27], v[27:54], v[54:]]):
                ref_segs.add((t, seg))
    removed = {}
    for name in names:
        seqs, y = pools[name]; keep = []
        for i, s in enumerate(seqs):
            v = variable_region(s); bad = False
            if len(v) >= 60:
                bad = any((t, seg) in ref_segs
                          for t, seg in enumerate([v[:27], v[27:54], v[54:]]))
            if not bad:
                keep.append(i)
        keep = np.array(keep, dtype=int)
        removed[name] = int(len(seqs) - len(keep))
        pools[name] = ([seqs[i] for i in keep], y[keep])
    return removed

def prepare_pools(smoke=False):
    cache = os.path.join(VDATA, "pools_stage2_smoke.npz" if smoke else "pools_stage2.npz")
    manifest_path = os.path.join(OUT, "stage2_split_manifest_smoke.json" if smoke
                                 else "stage2_split_manifest.json")
    if os.path.exists(cache) and os.path.exists(manifest_path):
        z = np.load(cache, allow_pickle=False)
        pools = {}
        for name in ["complex_dev", "complex_val", "complex_eval",
                     "defined_campaign", "defined_test"]:
            seqs = [b.decode() for b in z[f"{name}_seqs"]]
            pools[name] = (seqs, z[f"{name}_y"])
        with open(manifest_path) as f:
            return pools, json.load(f)
    sizes = ({"complex_dev": 20000, "complex_val": 5000, "complex_eval": 20000,
              "defined_campaign": 20000, "defined_test": 5000} if smoke else
             {"complex_dev": 100000, "complex_val": 25000, "complex_eval": 100000,
              "defined_campaign": 100000, "defined_test": 25000})
    rng = np.random.default_rng(20261220)
    # complex: need dev+val+eval unique; defined: campaign+test unique and
    # disjoint from every complex pool. Oversample ~35% for dedup/overlap.
    need_c = sizes["complex_dev"] + sizes["complex_val"] + sizes["complex_eval"]
    need_d = sizes["defined_campaign"] + sizes["defined_test"]
    # strides from known row counts (31.35M complex / 21.04M defined, .h5 n)
    stride_c = max(1, int(31_349_363 / (need_c * 1.35)))
    stride_d = max(1, int(21_037_407 / (need_d * 1.35)))
    c_seqs, c_y, c_total = stride_sample(
        os.path.join(VDATA, "complex_media_training_data_Glu.txt"),
        stride_c, int(rng.integers(0, stride_c)), int(need_c * 1.35))
    d_seqs, d_y, d_total = stride_sample(
        os.path.join(VDATA, "defined_media_training_data_SC_Ura.txt"),
        stride_d, int(rng.integers(0, stride_d)), int(need_d * 1.35))
    seen = set()
    c_seqs, c_y, c_drop = dedup(c_seqs, c_y, seen)
    d_seqs, d_y, d_drop = dedup(d_seqs, d_y, seen)   # also drops complex overlaps
    assert len(c_seqs) >= need_c, f"complex sample too small {len(c_seqs)} < {need_c}"
    assert len(d_seqs) >= need_d, f"defined sample too small {len(d_seqs)} < {need_d}"
    order_c = rng.permutation(len(c_seqs)); order_d = rng.permutation(len(d_seqs))
    pools, pos = {}, 0
    for name in ["complex_dev", "complex_val", "complex_eval"]:
        idx = order_c[pos:pos + sizes[name]]; pos += sizes[name]
        pools[name] = ([c_seqs[i] for i in idx], c_y[idx])
    pos = 0
    for name in ["defined_campaign", "defined_test"]:
        idx = order_d[pos:pos + sizes[name]]; pos += sizes[name]
        pools[name] = ([d_seqs[i] for i in idx], d_y[idx])
    removed = drop_segment_colliders(
        pools, "complex_dev",
        ["complex_val", "complex_eval", "defined_campaign", "defined_test"])
    manifest = {"seed": 20261220, "smoke": smoke,
                "complex_file_rows": c_total, "defined_file_rows": d_total,
                "stride_complex": stride_c, "stride_defined": stride_d,
                "sampled_complex": len(c_seqs), "sampled_defined": len(d_seqs),
                "dedup_or_overlap_dropped_complex": c_drop,
                "dedup_or_overlap_dropped_defined": d_drop,
                "segment_colliders_removed": removed, "pools": {}}
    save = {}
    for name, (seqs, y) in pools.items():
        manifest["pools"][name] = {
            "n": len(seqs),
            "sha256_of_sequences": hashlib.sha256("\n".join(seqs).encode()).hexdigest(),
            "label_mean": float(y.mean()), "label_median": float(np.median(y)),
            "band_prevalence": float(in_band(y).mean())}
        save[f"{name}_seqs"] = np.array([s.encode() for s in seqs])
        save[f"{name}_y"] = y
    np.savez(cache, **save)
    os.makedirs(OUT, exist_ok=True)
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)
    return pools, manifest

# ---------------------------------------------------------------- campaign
def allocate(weights, batch):
    raw = np.asarray(weights) * batch
    counts = np.floor(raw).astype(int)
    for i in np.argsort(-(raw - counts))[:batch - counts.sum()]:
        counts[i] += 1
    return counts

def run_campaign(pool_X, pool_y_hidden, arm, seed, budget, phase,
                 policy=None, prior_X=None, prior_y=None,
                 log_rows=None, allow_rsi=False, val=None, policy_log=None):
    """Hidden-label campaign. arm in random/greedy/evolution/rsi.
    prior_* = revealed source-medium labels available to the surrogate and
    parent selection (transfer vehicle); never scored, never queried here."""
    rng = np.random.default_rng(seed)
    n = pool_X.shape[0]
    policy = policy or Policy2()
    queried, revealed, sources = [], [], []
    queried_set = set()
    # operator credit: EMA of in-band rate and target error
    credit = {op: {"ema_hit": None, "ema_err": None, "n": 0, "hits": 0}
              for op in OPERATORS}
    seg_stats = {op: [0, 0, 0.0] for op in OPERATORS}   # n, hits, err sum

    def query(idx_list, source_list):
        for idx, src in zip(idx_list, source_list):
            if len(queried) >= budget:
                break
            idx = int(idx)
            queried.append(idx); queried_set.add(idx)
            y = float(pool_y_hidden[idx])
            revealed.append(y); sources.append(src)
            if src in seg_stats:
                seg_stats[src][0] += 1
                seg_stats[src][1] += int(BAND_LO <= y <= BAND_HI)
                seg_stats[src][2] += abs(y - TARGET)
            if log_rows is not None:
                log_rows.append([arm, seed, phase, len(queried), idx, y, src,
                                 policy.version])

    init = rng.choice(n, size=min(s1.SEED_N, budget), replace=False)
    query(init, ["seed"] * len(init))
    norms = np.sqrt(pool_X.multiply(pool_X).sum(axis=1)).A.ravel() + 1e-9
    next_segment = s1.SEGMENT

    while len(queried) < budget:
        batch = min(s1.BATCH, budget - len(queried))
        if arm == "random":
            cand = rng.choice(n, size=batch * 3, replace=False)
            cand = [c for c in cand if c not in queried_set][:batch]
            query(cand, ["random"] * len(cand))
            continue
        q_idx = np.array(queried); q_y = np.array(revealed)
        if prior_X is not None:
            Xtr = sparse.vstack([prior_X, pool_X[q_idx]]).tocsr()
            ytr = np.concatenate([prior_y, q_y])
        else:
            Xtr, ytr = pool_X[q_idx], q_y
        surr = Surrogate3().fit(Xtr, ytr)
        pred = surr.predict(pool_X)               # predictions, not measurements
        closeness = -np.abs(pred - TARGET)
        # parents: revealed labels (prior + current) closest to target
        if prior_X is not None:
            all_X, all_y = Xtr, ytr
        else:
            all_X, all_y = pool_X[q_idx], q_y
        parents = np.argsort(np.abs(all_y - TARGET))[:policy.top_parents]
        centroid = np.asarray(all_X[parents].mean(axis=0)).ravel()
        inherit_sim = (pool_X @ centroid) / norms
        finite = closeness[np.isfinite(closeness)]
        close_z = s1.zscore(np.where(np.isfinite(closeness), closeness, finite.min()))
        inherit_score = close_z + policy.w_inherit * s1.zscore(inherit_sim)
        # diversity: penalise similarity to already-queried centroid
        q_centroid = np.asarray(pool_X[q_idx].mean(axis=0)).ravel()
        queried_sim = (pool_X @ q_centroid) / norms
        diverse_score = close_z - 1.0 * s1.zscore(queried_sim)
        scores = {"inherit": inherit_score, "greedy": closeness,
                  "explore": inherit_score + policy.noise * rng.standard_normal(n),
                  "diverse": diverse_score}
        if arm == "greedy":
            plan = [("greedy", batch)]
        else:
            plan = list(zip(OPERATORS, allocate(policy.weights, batch)))
        selected = set(queried_set)
        for op, k in plan:
            if k <= 0:
                continue
            sc = scores[op].copy()
            sc[list(selected)] = -np.inf
            cand = np.argpartition(-sc, k)[:k]
            cand = cand[np.argsort(-sc[cand])]
            query(cand, [op] * len(cand))
            selected.update(int(c) for c in cand)

        if allow_rsi and val is not None and len(queried) >= next_segment \
                and len(queried) < budget:
            update_credit(credit, seg_stats)
            seg_stats = {op: [0, 0, 0.0] for op in OPERATORS}
            candidates = propose_candidates(policy, credit, rng)
            decision = validate_candidates(policy, candidates, val, round_index=len(queried)//s1.SEGMENT)
            if policy_log is not None:
                policy_log.append({
                    "arm_seed": seed, "phase": phase, "at_queries": len(queried),
                    "current": asdict(policy),
                    "credit": {op: dict(credit[op]) for op in OPERATORS},
                    "candidates": [asdict(c) for c in candidates],
                    **decision})
            if decision["adopted_index"] is not None:
                policy = candidates[decision["adopted_index"]]
            next_segment += s1.SEGMENT

    q_y = np.array(revealed)
    hits = in_band(q_y)
    cum_hits = np.cumsum(hits)
    metrics = {"arm": arm, "seed": seed, "phase": phase, "budget": budget,
               "inband_hit_rate": float(hits.mean()),
               "inband_hits": int(hits.sum()),
               "mean_abs_target_error": float(np.abs(q_y - TARGET).mean()),
               "mean_queried": float(q_y.mean()),
               "duplicate_queries": int(len(queried) - len(set(queried))),
               "final_policy": asdict(policy),
               "operator_credit": {op: dict(credit[op]) for op in OPERATORS}}
    for k in (50, 100):
        hit = np.where(cum_hits >= k)[0]
        metrics[f"queries_to_{k}_inband"] = int(hit[0] + 1) if len(hit) else None
    for cp in s1.CHECKPOINTS:
        if cp <= budget:
            metrics[f"inband_rate_at_{cp}"] = float(hits[:cp].mean())
    return metrics, np.array(queried), q_y, cum_hits, policy

def update_credit(credit, seg_stats):
    for op in OPERATORS:
        n, hits, err = seg_stats[op]
        if n == 0:
            continue
        hit_rate, mean_err = hits / n, err / n
        c = credit[op]
        if c["ema_hit"] is None:
            c["ema_hit"], c["ema_err"] = hit_rate, mean_err
        else:
            c["ema_hit"] = 0.5 * c["ema_hit"] + 0.5 * hit_rate
            c["ema_err"] = 0.5 * c["ema_err"] + 0.5 * mean_err
        c["n"] += n; c["hits"] += hits

def credit_scores(credit):
    out = []
    for op in OPERATORS:
        c = credit[op]
        out.append((c["ema_hit"] or 0.0) - 0.02 * (c["ema_err"] or 2.0))
    return np.array(out)

def propose_candidates(policy, credit, rng):
    """8 diverse candidates per preregistration §6."""
    w = np.asarray(policy.weights, dtype=float)
    cs = credit_scores(credit)
    cands = []
    def add(weights, w_inherit=None, noise=None, top_parents=None):
        cands.append(Policy2(
            version=policy.version + 1,
            weights=normalise_weights(weights),
            w_inherit=policy.w_inherit if w_inherit is None else float(np.clip(w_inherit, 0, 1.5)),
            noise=policy.noise if noise is None else float(np.clip(noise, 0.05, 1.0)),
            top_parents=policy.top_parents if top_parents is None else int(np.clip(top_parents, 10, 200))))
    for temp in (0.01, 0.03, 0.10):                     # (a) credit softmax
        sm = np.exp((cs - cs.max()) / temp); sm /= sm.sum()
        add(0.5 * w + 0.5 * sm)
    best, worst = int(np.argmax(cs)), int(np.argmin(cs))
    w2 = w.copy(); w2[best] += 0.20; add(w2)             # (b) boosts
    w3 = w.copy(); w3[worst] *= 0.5; add(w3)
    for _ in range(2):                                   # (c) Dirichlet jitter
        add(rng.dirichlet(np.maximum(w, 0.02) * 20))
    # (d) parameter jitter by inherit-vs-explore credit
    if cs[0] >= cs[2]:
        add(w, w_inherit=policy.w_inherit + 0.15,
            top_parents=max(10, policy.top_parents - 10))
    else:
        add(w, w_inherit=policy.w_inherit - 0.15, noise=policy.noise + 0.15)
    # deduplicate against current and each other (regenerate once if needed)
    seen, uniq = {policy.key()}, []
    for c in cands:
        if c.key() not in seen:
            seen.add(c.key()); uniq.append(c)
    tries = 0
    while len(uniq) < N_CANDIDATES and tries < 20:
        tries += 1
        c = Policy2(version=policy.version + 1,
                    weights=normalise_weights(rng.dirichlet(np.maximum(w, 0.02) * 8)),
                    w_inherit=float(np.clip(policy.w_inherit + rng.normal(0, 0.1), 0, 1.5)),
                    noise=float(np.clip(policy.noise + rng.normal(0, 0.1), 0.05, 1.0)),
                    top_parents=int(np.clip(policy.top_parents + rng.integers(-20, 21), 10, 200)))
        if c.key() not in seen:
            seen.add(c.key()); uniq.append(c)
    return uniq[:N_CANDIDATES]

def validate_candidates(current, candidates, val, round_index=0):
    """Equal-budget validation on complex_val, in-band hit rate.
    Stage 3: 4,000 queries x 4 paired seeds (rotating by round); adopt best
    candidate only if mean paired difference > 1x SE of paired differences
    and > 0.02 pp; else rollback."""
    val_X, val_y = val
    seed_base = 9000 + int(round_index) * 100
    def score(pol):
        rates = []
        for vs in range(VAL_SEEDS):
            m, *_ = run_campaign(val_X, val_y, "evolution", seed=seed_base + vs,
                                 budget=VAL_BUDGET, phase="validation",
                                 policy=Policy2(**{**asdict(pol),
                                                   "weights": tuple(pol.weights)}))
            rates.append(m["inband_hit_rate"])
        return rates
    cur = score(current)
    cand_scores = [score(c) for c in candidates]
    cur_mean = float(np.mean(cur))
    cand_means = [float(np.mean(s)) for s in cand_scores]
    best = int(np.argmax(cand_means)) if cand_means else None
    adopted, margin, se = None, None, None
    if best is not None:
        diffs = np.array(cand_scores[best]) - np.array(cur)
        margin = float(diffs.mean())
        se = float(diffs.std(ddof=1) / np.sqrt(len(diffs))) if len(diffs) > 1 else 0.0
        if margin > se and margin > 0.0002:
            adopted = best
    return {"validation_current_inband_rate": cur,
            "validation_candidate_inband_rates": cand_scores,
            "validation_sd": float(np.std(cur, ddof=1)) if len(cur) > 1 else 0.0,
            "validation_best_margin": margin, "validation_paired_se": se,
            "validation_seed_base": seed_base,
            "adopted_index": adopted,
            "n_candidates": len(candidates),
            "n_distinct_candidates": len({c.key() for c in candidates})}

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--budget", type=int, default=10000)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    pools, manifest = prepare_pools(smoke=args.smoke)
    print("MANIFEST", json.dumps(manifest["pools"]), flush=True)
    print("colliders removed", manifest["segment_colliders_removed"], flush=True)
    X = {name: encode_features(seqs) for name, (seqs, y) in pools.items()}
    y = {name: yy for name, (seqs, yy) in pools.items()}
    tag = "stage3_smoke" if args.smoke else "stage3_full"
    budget = 2000 if args.smoke else args.budget
    n_seeds = 2 if args.smoke else args.seeds

    all_metrics, curves, policy_log = [], {}, []
    with open(os.path.join(OUT, f"query_log_{tag}.csv"), "w", newline="") as lf:
        writer = csv.writer(lf)
        writer.writerow(["arm", "seed", "phase", "query_index", "pool_index",
                         "revealed_real_label", "source", "policy_version"])
        for seed_i in range(n_seeds):
            seed = 1000 + seed_i
            for arm in ["random", "greedy", "evolution", "rsi"]:
                rows = []
                prior_X = prior_y = None
                policy = Policy2()
                if arm != "random":
                    m, q_idx, q_y, cum, policy = run_campaign(
                        X["complex_dev"], y["complex_dev"], arm, seed, budget,
                        phase="dev_complex", policy=policy, log_rows=rows,
                        allow_rsi=(arm == "rsi"),
                        val=(X["complex_val"], y["complex_val"]) if arm == "rsi" else None,
                        policy_log=policy_log if arm == "rsi" else None)
                    all_metrics.append(m); curves[f"{arm}_{seed}_dev"] = cum
                    prior_X, prior_y = X["complex_dev"][q_idx], q_y
                    # prior-only surrogate transfer to defined test (reporting)
                    surr0 = Surrogate3().fit(prior_X, prior_y)
                    m["prior_only_defined_test_spearman"] = float(spearmanr(
                        surr0.predict(X["defined_test"]), y["defined_test"]).statistic)
                for phase, pool in [("within_complex", "complex_eval"),
                                    ("transfer_defined", "defined_campaign")]:
                    m, q_idx, q_y, cum, _ = run_campaign(
                        X[pool], y[pool], arm, seed, budget, phase=phase,
                        policy=Policy2(**{**asdict(policy),
                                          "weights": tuple(policy.weights)}),
                        prior_X=prior_X, prior_y=prior_y, log_rows=rows)
                    if phase == "transfer_defined":
                        if prior_X is not None:
                            Xtr = sparse.vstack([prior_X, X[pool][q_idx]]).tocsr()
                            ytr = np.concatenate([prior_y, q_y])
                        else:
                            Xtr, ytr = X[pool][q_idx], q_y
                        surr = Surrogate3().fit(Xtr, ytr)
                        m["defined_test_spearman_prediction_vs_real"] = float(
                            spearmanr(surr.predict(X["defined_test"]),
                                      y["defined_test"]).statistic)
                    all_metrics.append(m); curves[f"{arm}_{seed}_{phase}"] = cum
                    print(arm, seed, phase, "inband", round(m["inband_hit_rate"], 4),
                          "elapsed", round(time.time() - t0), flush=True)
                writer.writerows(rows)
    np.savez(os.path.join(OUT, f"inband_curves_{tag}.npz"), **curves)
    with open(os.path.join(OUT, f"metrics_{tag}.json"), "w") as f:
        json.dump(all_metrics, f, indent=2)
    with open(os.path.join(OUT, f"policy_log_{tag}.json"), "w") as f:
        json.dump(policy_log, f, indent=2)
    print("DONE", tag, "seconds", round(time.time() - t0))

if __name__ == "__main__":
    main()
