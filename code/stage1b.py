#!/usr/bin/env python3
"""
Stage 1b: narrow expression-band target-seeking (see PREREGISTRATION_STAGE1B.md).

Same data, pools, hidden-label oracle, surrogate class, budgets and seeds as
Stage 1. ONLY the objective changes: land real expression in [13.25, 13.75]
instead of maximising it (maximising saturated at the ceiling 17 in Stage 1).
Surrogate outputs are PREDICTIONS, never measurements. Unmeasured sequences
get no invented fitness; evolution is pool-constrained (measured sequences
selected by predicted closeness to target + similarity to in-band parents).
RSI proposals are validated on in-band hit rate (non-saturating), not
best-found. Stage 1 code/results are untouched.
"""
import argparse, csv, json, os, time
from dataclasses import asdict

import numpy as np
from scipy.stats import spearmanr

import stage1 as s1   # reuse pools, encoding, surrogate, Policy, constants

TARGET = 13.5
BAND_LO, BAND_HI = 13.25, 13.75
OUT = s1.OUT

def in_band(y):
    return (y >= BAND_LO) & (y <= BAND_HI)

def run_campaign(pool_seqs, pool_X, pool_y_hidden, arm, seed, budget,
                 policy=None, log_rows=None, allow_rsi=False,
                 val=None, policy_log=None):
    rng = np.random.default_rng(seed)
    n = len(pool_seqs)
    policy = policy or s1.Policy()
    queried, revealed, sources = [], [], []
    queried_set = set()

    def query(idx_list, source_list):
        for idx, src in zip(idx_list, source_list):
            if len(queried) >= budget:
                break
            queried.append(int(idx)); queried_set.add(int(idx))
            revealed.append(float(pool_y_hidden[idx])); sources.append(src)
            if log_rows is not None:
                log_rows.append([arm, seed, len(queried), int(idx),
                                 float(pool_y_hidden[idx]), src, policy.version])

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
        surr = s1.Surrogate().fit(pool_X[q_idx], q_y)
        pred = surr.predict(pool_X)              # predictions, not measurements
        closeness = -np.abs(pred - TARGET)       # higher = predicted nearer target
        closeness[list(queried_set)] = -np.inf

        if arm == "greedy":
            cand = np.argpartition(-closeness, batch)[:batch]
            cand = cand[np.argsort(-closeness[cand])]
            query(cand, ["greedy"] * len(cand))
        else:  # evolution / rsi: parents = revealed labels closest to target
            parents = q_idx[np.argsort(np.abs(q_y - TARGET))[:policy.top_parents]]
            centroid = np.asarray(pool_X[parents].mean(axis=0)).ravel()
            inherit = (pool_X @ centroid) / norms
            finite = closeness[np.isfinite(closeness)]
            score = s1.zscore(np.where(np.isfinite(closeness), closeness, finite.min())) \
                    + policy.w_inherit * s1.zscore(inherit)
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

        if allow_rsi and val is not None and len(queried) >= next_segment \
                and len(queried) < budget:
            proposal = propose_policy(policy, revealed, sources)
            decision = validate_policy(policy, proposal, val)
            if policy_log is not None:
                policy_log.append({"arm_seed": seed, "at_queries": len(queried),
                                   "current": asdict(policy),
                                   "proposal": asdict(proposal), **decision})
            if decision["adopted"]:
                policy = proposal
            next_segment += s1.SEGMENT

    q_y = np.array(revealed)
    hits = in_band(q_y)
    cum_hits = np.cumsum(hits)
    metrics = {"arm": arm, "seed": seed, "budget": budget,
               "inband_hit_rate": float(hits.mean()),
               "inband_hits": int(hits.sum()),
               "mean_abs_target_error": float(np.abs(q_y - TARGET).mean()),
               "min_abs_target_error": float(np.abs(q_y - TARGET).min()),
               "mean_queried": float(q_y.mean()),
               "best_found": float(q_y.max()),
               "duplicate_queries": int(len(queried) - len(set(queried))),
               "final_policy": asdict(policy)}
    for k in (50, 100):
        hit = np.where(cum_hits >= k)[0]
        metrics[f"queries_to_{k}_inband"] = int(hit[0] + 1) if len(hit) else None
    for cp in s1.CHECKPOINTS:
        if cp <= budget:
            metrics[f"inband_rate_at_{cp}"] = float(hits[:cp].mean())
            metrics[f"mean_abs_err_at_{cp}"] = float(np.abs(q_y[:cp] - TARGET).mean())
    return metrics, np.array(queried), q_y, cum_hits

def propose_policy(policy, revealed, sources):
    """Shift toward whichever choice-source landed in-band / nearer target
    recently (preregistration §4)."""
    y = np.array(revealed); src = np.array(sources)
    recent = slice(max(0, len(y) - s1.SEGMENT), len(y))
    yr, sr = y[recent], src[recent]
    def stats(s):
        m = sr == s
        if not m.any():
            return None
        return float(in_band(yr[m]).mean()), float(np.abs(yr[m] - TARGET).mean())
    ex, ep = stats("explore"), stats("inherit_exploit")
    new = s1.Policy(version=policy.version + 1, w_inherit=policy.w_inherit,
                    explore_frac=policy.explore_frac, noise=policy.noise,
                    top_parents=policy.top_parents)
    if ex is not None and ep is not None:
        # explore wins if higher in-band rate, tie-broken by lower error
        if ex[0] > ep[0] or (ex[0] == ep[0] and ex[1] < ep[1]):
            new.explore_frac = min(0.40, policy.explore_frac + 0.10)
            new.noise = min(1.0, policy.noise + 0.15)
            new.w_inherit = max(0.0, policy.w_inherit - 0.15)
        else:
            new.explore_frac = max(0.02, policy.explore_frac - 0.05)
            new.w_inherit = min(1.5, policy.w_inherit + 0.20)
            new.top_parents = max(10, policy.top_parents - 10)
    return new

def validate_policy(current, proposal, val):
    """Equal-budget validation on policy-validation pool, scored by in-band
    hit rate (non-saturating). Adopt only if beats current by > SD."""
    seqs, X, y = val
    scores = {"current": [], "proposal": []}
    for name, pol in [("current", current), ("proposal", proposal)]:
        for vs in range(s1.VAL_SEEDS):
            m, *_ = run_campaign(seqs, X, y, "evolution", seed=9000 + vs,
                                 budget=s1.VAL_BUDGET,
                                 policy=s1.Policy(**asdict(pol)))
            scores[name].append(m["inband_hit_rate"])
    cur, prop = np.array(scores["current"]), np.array(scores["proposal"])
    sd = float(cur.std(ddof=1)) if len(cur) > 1 else 0.0
    adopted = bool(prop.mean() - cur.mean() > sd)
    return {"validation_current_inband_rate": scores["current"],
            "validation_proposal_inband_rate": scores["proposal"],
            "validation_sd": sd, "adopted": adopted}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--budget", type=int, default=10000)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    pools, audit = s1.prepare_pools(smoke=args.smoke)   # identical splits to Stage 1
    tag = "stage1b_smoke" if args.smoke else "stage1b_full"
    camp_seqs, camp_y, _ = pools["campaign"]
    val_seqs, val_y, _ = pools["validation"]
    test_seqs, test_y, _ = pools["test"]
    print("band prevalence campaign", float(in_band(camp_y).mean()),
          "validation", float(in_band(val_y).mean()),
          "test", float(in_band(test_y).mean()), flush=True)
    camp_X = s1.encode_kmers(camp_seqs); val_X = s1.encode_kmers(val_seqs)
    test_X = s1.encode_kmers(test_seqs)

    arms = ["random", "greedy", "evolution", "rsi"]
    all_metrics, curves, policy_log = [], {}, []
    with open(os.path.join(OUT, f"query_log_{tag}.csv"), "w", newline="") as lf:
        writer = csv.writer(lf)
        writer.writerow(["arm", "seed", "query_index", "pool_index",
                         "revealed_real_label", "source", "policy_version"])
        for arm in arms:
            for seed in range(args.seeds):
                rows = []
                m, q_idx, q_y, cum = run_campaign(
                    camp_seqs, camp_X, camp_y, arm, seed=1000 + seed,
                    budget=args.budget, log_rows=rows,
                    allow_rsi=(arm == "rsi"),
                    val=(val_seqs, val_X, val_y) if arm == "rsi" else None,
                    policy_log=policy_log if arm == "rsi" else None)
                writer.writerows(rows)
                surr = s1.Surrogate().fit(camp_X[q_idx], q_y)
                m["test_spearman_prediction_vs_real"] = float(
                    spearmanr(surr.predict(test_X), test_y).statistic)
                all_metrics.append(m); curves[f"{arm}_{seed}"] = cum
                print(arm, seed, "inband_rate", round(m["inband_hit_rate"], 4),
                      "mae", round(m["mean_abs_target_error"], 3),
                      "elapsed", round(time.time() - t0), flush=True)
    np.savez(os.path.join(OUT, f"inband_curves_{tag}.npz"), **curves)
    with open(os.path.join(OUT, f"metrics_{tag}.json"), "w") as f:
        json.dump(all_metrics, f, indent=2)
    with open(os.path.join(OUT, f"policy_log_{tag}.json"), "w") as f:
        json.dump(policy_log, f, indent=2)
    print("DONE", tag, "seconds", round(time.time() - t0))

if __name__ == "__main__":
    main()
