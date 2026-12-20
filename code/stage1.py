#!/usr/bin/env python3
"""
Stage 1 retrospective campaign: regulatory-DNA evolution + bounded RSI.

Plain-language summary for Apon
--------------------------------
We hide the real expression labels of measured yeast promoters. Each method
may "measure" (query) a fixed number of sequences; only then is the real
label revealed to it. A surrogate model learns from revealed labels and makes
PREDICTIONS (never measurements) about unqueried sequences to guide search.
Four methods get exactly the same budget and starting seed set:
  random / greedy / fixed-policy evolution / full RSI.
RSI may change its own search-policy parameters, but a new version is kept
only if it beats the current version on a separate policy-validation pool at
equal budget; otherwise it is rolled back. Final scoring uses real labels.

Pool-constrained evolution: offspring sequences invented by mutation would
almost never exist in the measured pool, and unmeasured sequences must not
receive invented fitness. So evolution here selects measured pool sequences
using surrogate prediction + inheritance (6-mer similarity to the best
queried parents) + exploration noise. This limitation is stated in the report.
"""
import argparse, csv, hashlib, json, os, time
from dataclasses import dataclass, asdict

import numpy as np
from scipy import sparse
from scipy.stats import spearmanr

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "train_sequences.txt")
OUT = os.path.join(BASE, "results")
K = 6                      # 6-mer features: motif-sized patterns
NFEAT = 4 ** K             # 4096 possible 6-mers
BATCH = 500
SEED_N = 200               # initial revealed sequences, counted in budget
LAMBDA = 10.0              # ridge regularisation, fixed before running
CHECKPOINTS = [500, 2000, 10000]
SEGMENT = 2000             # RSI proposal boundaries (queries)
VAL_BUDGET = 2000
VAL_SEEDS = 3

# ---------------------------------------------------------------- features
def encode_kmers(seqs):
    """Sparse 6-mer count matrix. Rows = sequences, columns = 6-mers."""
    code = {"A": 0, "C": 1, "G": 2, "T": 3}
    rows, cols, vals = [], [], []
    for i, s in enumerate(seqs):
        counts = {}
        v = 0; run = 0
        for j, ch in enumerate(s):
            if ch not in code:      # 'N' = unknown base: restart window
                v = 0; run = 0; continue
            v = ((v << 2) | code[ch]) & (NFEAT - 1); run += 1
            if run >= K:
                counts[v] = counts.get(v, 0) + 1
        for c, n in counts.items():
            rows.append(i); cols.append(c); vals.append(n / (len(s) - K + 1))
    return sparse.csr_matrix((vals, (rows, cols)), shape=(len(seqs), NFEAT), dtype=np.float32)

class Surrogate:
    """Ridge regression on 6-mer counts, solved by conjugate gradient.
    Output is a PREDICTION of expression, never a measurement."""
    def __init__(self):
        self.w = np.zeros(NFEAT); self.mu = 0.0
    def fit(self, X, y):
        self.mu = float(y.mean()); yc = y - self.mu
        # solve (X^T X + lambda I) w = X^T yc  by conjugate gradient
        b = X.T @ yc
        w = np.zeros(NFEAT); r = b.copy(); p = r.copy(); rs = r @ r
        for _ in range(80):
            Ap = X.T @ (X @ p) + LAMBDA * p
            alpha = rs / (p @ Ap + 1e-12)
            w += alpha * p; r -= alpha * Ap
            rs_new = r @ r
            if rs_new < 1e-10 * (b @ b + 1e-12):
                break
            p = r + (rs_new / rs) * p; rs = rs_new
        self.w = w
        return self
    def predict(self, X):
        return self.mu + X @ self.w

# ---------------------------------------------------------------- policy
@dataclass
class Policy:
    version: int = 0
    w_inherit: float = 0.5     # weight on similarity to best parents
    explore_frac: float = 0.10 # fraction of batch chosen by exploration
    noise: float = 0.30        # exploration noise scale (in SD units)
    top_parents: int = 50

def zscore(a):
    sd = a.std()
    return (a - a.mean()) / sd if sd > 0 else a * 0.0

# ---------------------------------------------------------------- campaign
def run_campaign(pool_seqs, pool_X, pool_y_hidden, arm, seed, budget,
                 policy=None, log_rows=None, allow_rsi=False,
                 val=None, policy_log=None):
    """One hidden-label campaign. pool_y_hidden is the oracle: labels are
    revealed only for queried indices. Returns metrics + history."""
    rng = np.random.default_rng(seed)
    n = len(pool_seqs)
    policy = policy or Policy()
    queried = []            # indices in query order
    revealed = []           # real labels, revealed by querying
    queried_set = set()
    sources = []            # how each queried seq was chosen

    def query(idx_list, source_list):
        for idx, src in zip(idx_list, source_list):
            if len(queried) >= budget:
                break
            queried.append(int(idx)); queried_set.add(int(idx))
            revealed.append(float(pool_y_hidden[idx])); sources.append(src)
            if log_rows is not None:
                log_rows.append([arm, seed, len(queried), int(idx),
                                 float(pool_y_hidden[idx]), src, policy.version])

    # identical starting seed set for every arm with this seed
    init = rng.choice(n, size=min(SEED_N, budget), replace=False)
    query(init, ["seed"] * len(init))

    norms = np.sqrt(pool_X.multiply(pool_X).sum(axis=1)).A.ravel() + 1e-9
    next_segment = SEGMENT

    while len(queried) < budget:
        batch = min(BATCH, budget - len(queried))
        if arm == "random":
            cand = rng.choice(n, size=batch * 3, replace=False)
            cand = [c for c in cand if c not in queried_set][:batch]
            query(cand, ["random"] * len(cand))
            continue

        q_idx = np.array(queried); q_y = np.array(revealed)
        surr = Surrogate().fit(pool_X[q_idx], q_y)
        pred = surr.predict(pool_X)          # predictions for all pool seqs
        pred[list(queried_set)] = -np.inf

        if arm == "greedy":
            cand = np.argpartition(-pred, batch)[:batch]
            cand = cand[np.argsort(-pred[cand])]
            query(cand, ["greedy"] * len(cand))
        else:  # evolution / rsi
            top = q_idx[np.argsort(-q_y)[:policy.top_parents]]
            centroid = np.asarray(pool_X[top].mean(axis=0)).ravel()
            inherit = (pool_X @ centroid) / norms
            score = zscore(np.where(np.isfinite(pred), pred, np.nanmin(pred[np.isfinite(pred)]))) \
                    + policy.w_inherit * zscore(inherit)
            score[list(queried_set)] = -np.inf
            n_explore = int(round(policy.explore_frac * batch))
            n_exploit = batch - n_explore
            exploit = np.argpartition(-score, n_exploit)[:n_exploit]
            noisy = score + policy.noise * rng.standard_normal(n)
            noisy[list(queried_set)] = -np.inf
            noisy[exploit] = -np.inf
            explore = np.argpartition(-noisy, max(n_explore, 1))[:n_explore] if n_explore else []
            query(list(exploit), ["inherit_exploit"] * len(exploit))
            if n_explore:
                query(list(explore), ["explore"] * len(explore))

        # ---- RSI outer loop at fixed segment boundaries
        if allow_rsi and val is not None and len(queried) >= next_segment \
                and len(queried) < budget:
            proposal = propose_policy(policy, queried, revealed, sources)
            decision = validate_policy(policy, proposal, val)
            if policy_log is not None:
                policy_log.append({"arm_seed": seed, "at_queries": len(queried),
                                   "current": asdict(policy),
                                   "proposal": asdict(proposal), **decision})
            if decision["adopted"]:
                policy = proposal
            next_segment += SEGMENT

    q_y = np.array(revealed)
    best_curve = np.maximum.accumulate(q_y)
    metrics = {"arm": arm, "seed": seed, "budget": budget,
               "best_found": float(q_y.max()),
               "mean_queried": float(q_y.mean()),
               "duplicate_queries": int(len(queried) - len(set(queried))),
               "final_policy": asdict(policy)}
    metrics["best_curve_auc_per_query"] = float(best_curve.mean())
    hit = np.where(q_y >= 16.5)[0]
    metrics["queries_to_16p5"] = int(hit[0] + 1) if len(hit) else None
    for cp in CHECKPOINTS:
        if cp <= budget:
            metrics[f"best_at_{cp}"] = float(best_curve[cp - 1])
    return metrics, np.array(queried), q_y, best_curve

def propose_policy(policy, queried, revealed, sources):
    """Analyse campaign history: which choice-source produced the best
    revealed labels recently? Shift policy toward what worked."""
    y = np.array(revealed); src = np.array(sources)
    recent = slice(max(0, len(y) - SEGMENT), len(y))
    yr, sr = y[recent], src[recent]
    def mean_of(s):
        return float(yr[sr == s].mean()) if (sr == s).any() else None
    m_explore, m_exploit = mean_of("explore"), mean_of("inherit_exploit")
    new = Policy(version=policy.version + 1, w_inherit=policy.w_inherit,
                 explore_frac=policy.explore_frac, noise=policy.noise,
                 top_parents=policy.top_parents)
    if m_explore is not None and m_exploit is not None:
        if m_explore > m_exploit:      # exploration paid off -> explore more
            new.explore_frac = min(0.40, policy.explore_frac + 0.10)
            new.noise = min(1.0, policy.noise + 0.15)
            new.w_inherit = max(0.0, policy.w_inherit - 0.15)
        else:                          # inheritance paid off -> exploit more
            new.explore_frac = max(0.02, policy.explore_frac - 0.05)
            new.w_inherit = min(1.5, policy.w_inherit + 0.20)
            new.top_parents = max(10, policy.top_parents - 10)
    return new

def validate_policy(current, proposal, val):
    """Equal-budget validation on the policy-validation pool (prereg §6).
    Adopt only if proposal beats current by > between-seed SD."""
    seqs, X, y = val
    scores = {"current": [], "proposal": []}
    for name, pol in [("current", current), ("proposal", proposal)]:
        for vs in range(VAL_SEEDS):
            m, *_ = run_campaign(seqs, X, y, "evolution", seed=9000 + vs,
                                 budget=VAL_BUDGET, policy=Policy(**asdict(pol)))
            scores[name].append(m["best_found"])
    cur, prop = np.array(scores["current"]), np.array(scores["proposal"])
    sd = float(cur.std(ddof=1)) if len(cur) > 1 else 0.0
    adopted = bool(prop.mean() - cur.mean() > sd)
    return {"validation_current_best": scores["current"],
            "validation_proposal_best": scores["proposal"],
            "validation_sd": sd, "adopted": adopted}

# ---------------------------------------------------------------- data prep
def revcomp(s):
    return s.translate(str.maketrans("ACGT", "TGCA"))[::-1]

def prepare_pools(smoke=False):
    """Parse, audit, deduplicate, split. Memory-light: first pass stores only
    labels + a 64-bit hash of each canonical (sequence / reverse-complement)
    form; second pass reads only the selected pool sequences."""
    cache = os.path.join(BASE, "data", "parsed_cache.npz")
    if os.path.exists(cache):
        z = np.load(cache); labels, hashes, lengths = z["labels"], z["hashes"], z["lengths"]
        audit_extra = json.loads(str(z["audit"]))
    else:
        labels, hashes, lengths = [], [], []
        alphabet = set()
        with open(DATA) as f:
            for i, line in enumerate(f):
                s, y = line.rstrip("\n").split("\t")
                s = s.upper()
                if i < 20000: alphabet.update(s)
                canon = min(s, revcomp(s))
                h = int.from_bytes(hashlib.blake2b(canon.encode(), digest_size=8).digest(), "little")
                labels.append(float(y)); hashes.append(h); lengths.append(len(s))
        labels = np.array(labels); hashes = np.array(hashes, dtype=np.uint64)
        lengths = np.array(lengths)
        audit_extra = {"alphabet_sample": sorted(alphabet),
                       "length_110_fraction": float((lengths == 110).mean()),
                       "constant_prefix_17": "TGCATTTTTTTCACATC",
                       "constant_suffix_13": "GGTTACGGCTGTT",
                       "note": "110-length rows = 17bp constant prefix + 80bp variable + 13bp constant suffix; other lengths are indel/error variants kept as measured"}
        np.savez(cache, labels=labels, hashes=hashes, lengths=lengths,
                 audit=json.dumps(audit_extra))
    audit = {"raw_rows": int(len(labels)), "no_header": True,
             "label_min": float(labels.min()), "label_max": float(labels.max()),
             "label_mean": float(labels.mean()), "label_median": float(np.median(labels)),
             "label_q90": float(np.quantile(labels, .9)),
             "label_q99": float(np.quantile(labels, .99)),
             "fraction_at_ceiling_17": float((labels >= 17).mean()), **audit_extra}
    # exact + reverse-complement dedup via canonical hash (keep first)
    _, first_idx = np.unique(hashes, return_index=True)
    keep = np.sort(first_idx)
    audit["after_exact_rc_dedup"] = int(len(keep))
    audit["exact_or_rc_duplicates_removed"] = int(len(labels) - len(keep))
    rng = np.random.default_rng(20261220)
    rng.shuffle(keep)
    sizes = {"campaign": 20000, "validation": 5000, "test": 5000} if smoke else \
            {"campaign": 200000, "validation": 50000, "test": 50000}
    wanted, pos = {}, 0
    for name, size in sizes.items():
        idx = keep[pos:pos + size]; pos += size
        wanted[name] = idx
    wanted_set = {int(i): name for name, idx in wanted.items() for i in idx}
    seq_by_idx = {}
    with open(DATA) as f:
        for i, line in enumerate(f):
            if i in wanted_set:
                seq_by_idx[i] = line.rstrip("\n").split("\t")[0].upper()
    pools = {}
    for name, idx in wanted.items():
        pools[name] = ([seq_by_idx[int(i)] for i in idx], labels[idx], idx)
    audit["near_dup_cross_pool_segment_collisions"] = count_near_dup(pools)
    pools, removed = drop_cross_pool_colliders(pools)
    audit["near_dup_colliders_removed_from_val_test"] = removed
    return pools, audit

def drop_cross_pool_colliders(pools):
    """Remove any validation/test sequence sharing an exact 27bp segment
    with a campaign sequence (possible near-duplicate leakage)."""
    camp_segs = set()
    for s in pools["campaign"][0]:
        v = variable_region(s)
        if len(v) >= 60:
            for t, seg in enumerate([v[:27], v[27:54], v[54:]]):
                camp_segs.add((t, seg))
    removed = 0
    for name in ["validation", "test"]:
        seqs, y, idx = pools[name]; keep = []
        for i, s in enumerate(seqs):
            v = variable_region(s); bad = False
            if len(v) >= 60:
                bad = any((t, seg) in camp_segs
                          for t, seg in enumerate([v[:27], v[27:54], v[54:]]))
            if bad: removed += 1
            else: keep.append(i)
        keep = np.array(keep)
        pools[name] = ([seqs[i] for i in keep], y[keep], idx[keep])
    return pools, removed

def variable_region(s):
    return s[17:-13] if len(s) == 110 else s

def count_near_dup(pools):
    """Hamming<=2 on the 80bp variable region implies one of 3 segments
    matches exactly (pigeonhole). Count cross-pool segment collisions;
    random 80-mers make true near-duplicates astronomically unlikely, and
    any collision found would be inspected before splitting."""
    seg_owner, collisions = {}, 0
    for name, (seqs, _, _) in pools.items():
        for s in seqs:
            v = variable_region(s)
            if len(v) < 60: continue
            thirds = [v[:27], v[27:54], v[54:]]
            for t, seg in enumerate(thirds):
                owner = seg_owner.setdefault((t, seg), name)
                if owner != name:
                    collisions += 1
    return collisions

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--budget", type=int, default=10000)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    pools, audit = prepare_pools(smoke=args.smoke)
    print("AUDIT", json.dumps(audit), flush=True)
    tag = "smoke" if args.smoke else "full"
    # split manifest with hashes
    manifest = {"seed": 20261220, "audit": audit, "pools": {}}
    for name, (seqs, y, idx) in pools.items():
        h = hashlib.sha256("\n".join(seqs).encode()).hexdigest()
        manifest["pools"][name] = {"n": len(seqs), "sha256_of_sequences": h,
                                   "label_mean": float(y.mean()),
                                   "label_max": float(y.max())}
        np.save(os.path.join(OUT, f"split_{name}_indices_{tag}.npy"), idx)
    with open(os.path.join(OUT, f"split_manifest_{tag}.json"), "w") as f:
        json.dump(manifest, f, indent=2)

    camp_seqs, camp_y, _ = pools["campaign"]
    val_seqs, val_y, _ = pools["validation"]
    test_seqs, test_y, _ = pools["test"]
    camp_X = encode_kmers(camp_seqs); val_X = encode_kmers(val_seqs)
    test_X = encode_kmers(test_seqs)
    top1_threshold = np.quantile(camp_y, 0.99)   # scoring only, never shown to arms
    target = np.quantile(camp_y, 0.90)

    arms = ["random", "greedy", "evolution", "rsi"]
    all_metrics, curves, policy_log = [], {}, []
    log_path = os.path.join(OUT, f"query_log_{tag}.csv")
    with open(log_path, "w", newline="") as lf:
        writer = csv.writer(lf)
        writer.writerow(["arm", "seed", "query_index", "pool_index",
                         "revealed_real_label", "source", "policy_version"])
        for arm in arms:
            for seed in range(args.seeds):
                rows = []
                m, q_idx, q_y, curve = run_campaign(
                    camp_seqs, camp_X, camp_y, arm, seed=1000 + seed,
                    budget=args.budget, log_rows=rows,
                    allow_rsi=(arm == "rsi"),
                    val=(val_seqs, val_X, val_y) if arm == "rsi" else None,
                    policy_log=policy_log if arm == "rsi" else None)
                writer.writerows(rows)
                m["top1pct_hit_rate"] = float((q_y >= top1_threshold).mean())
                m["target_error"] = float(np.min(np.abs(q_y - target)))
                # final surrogate quality on untouched test pool (reporting only)
                surr = Surrogate().fit(camp_X[q_idx], q_y)
                pred_test = surr.predict(test_X)
                m["test_spearman_prediction_vs_real"] = float(
                    spearmanr(pred_test, test_y).statistic)
                all_metrics.append(m); curves[f"{arm}_{seed}"] = curve
                print(arm, seed, "best", round(m["best_found"], 3),
                      "elapsed", round(time.time() - t0), flush=True)
    np.savez(os.path.join(OUT, f"best_curves_{tag}.npz"), **curves)
    with open(os.path.join(OUT, f"metrics_{tag}.json"), "w") as f:
        json.dump(all_metrics, f, indent=2)
    with open(os.path.join(OUT, f"policy_log_{tag}.json"), "w") as f:
        json.dump(policy_log, f, indent=2)
    print("DONE", tag, "seconds", round(time.time() - t0))

if __name__ == "__main__":
    main()
