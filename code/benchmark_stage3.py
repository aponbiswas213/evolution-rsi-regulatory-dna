#!/usr/bin/env python3
"""Stage 3 surrogate benchmark (preregistration §3).
Train on 10,000 complex_dev (seed-0 split), evaluate Spearman on held-out
complex_dev / complex_eval / defined_test (reporting only for defined).
Models: old 6-mer lam=10, 6-mer lam=0.03, new features lam=0.1, new ensemble.
Predictions are predictions, not measurements."""
import json, os, time
import numpy as np
from scipy.stats import spearmanr
import stage1 as s1, stage2 as s2, stage3 as s3

def ridge(X, y, lam):
    mu = float(y.mean()); yc = y - mu; b = X.T @ yc
    w = np.zeros(X.shape[1]); r = b.copy(); p = r.copy(); rs = r @ r
    for _ in range(300):
        Ap = X.T @ (X @ p) + lam * p
        al = rs / (p @ Ap + 1e-12); w += al * p; r -= al * Ap; rsn = r @ r
        if rsn < 1e-12 * (b @ b + 1e-12): break
        p = r + (rsn / rs) * p; rs = rsn
    return lambda Xq: mu + Xq @ w

def main():
    pools, _ = s2.prepare_pools()
    rng = np.random.default_rng(0)
    dev = rng.permutation(len(pools["complex_dev"][1]))
    tr, va = dev[:10000], dev[10000:30000]
    ytr = pools["complex_dev"][1][tr]
    sets = {"heldout_complex_dev": ("complex_dev", va),
            "complex_eval": ("complex_eval", None),
            "defined_test_reporting_only": ("defined_test", None)}
    out = {}
    # old features
    Xold = {n: s1.encode_kmers(pools[n][0]) for n in pools}
    for name, lam in [("old_6mer_lam10_stage2", 10.0), ("old_6mer_lam0.03", 0.03)]:
        t0 = time.time(); pred = ridge(Xold["complex_dev"][tr], ytr, lam)
        out[name] = {"fit_seconds": time.time() - t0}
        for sname, (pool, idx) in sets.items():
            Xq = Xold[pool][idx] if idx is not None else Xold[pool]
            yq = pools[pool][1][idx] if idx is not None else pools[pool][1]
            out[name][sname + "_spearman"] = float(spearmanr(pred(Xq), yq).statistic)
        print(name, out[name], flush=True)
    del Xold
    Xnew = {n: s3.encode_features(pools[n][0]) for n in pools}
    t0 = time.time(); pred = ridge(Xnew["complex_dev"][tr], ytr, 0.1)
    out["new_features_lam0.1"] = {"fit_seconds": time.time() - t0}
    for sname, (pool, idx) in sets.items():
        Xq = Xnew[pool][idx] if idx is not None else Xnew[pool]
        yq = pools[pool][1][idx] if idx is not None else pools[pool][1]
        out["new_features_lam0.1"][sname + "_spearman"] = float(spearmanr(pred(Xq), yq).statistic)
    print("new_features_lam0.1", out["new_features_lam0.1"], flush=True)
    t0 = time.time(); ens = s3.Surrogate3().fit(Xnew["complex_dev"][tr], ytr)
    out["new_ensemble_stage3"] = {"fit_seconds": time.time() - t0}
    for sname, (pool, idx) in sets.items():
        Xq = Xnew[pool][idx] if idx is not None else Xnew[pool]
        yq = pools[pool][1][idx] if idx is not None else pools[pool][1]
        p, u = ens.predict_with_uncertainty(Xq)
        out["new_ensemble_stage3"][sname + "_spearman"] = float(spearmanr(p, yq).statistic)
        out["new_ensemble_stage3"][sname + "_unc_vs_abserr_spearman"] = float(
            spearmanr(u, np.abs(p - yq)).statistic)
        out["new_ensemble_stage3"][sname + "_mae"] = float(np.abs(p - yq).mean())
    print("new_ensemble_stage3", out["new_ensemble_stage3"], flush=True)
    path = os.path.join(s1.OUT, "surrogate_benchmark_stage3.json")
    with open(path, "w") as f: json.dump(out, f, indent=2)
    print("saved", path)

if __name__ == "__main__":
    main()
