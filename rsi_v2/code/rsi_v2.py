#!/usr/bin/env python3
"""
RSI v2: policy genome meta-learned by evolution over inner campaigns.
See ../DESIGN_RSI_V2.md and ../PREREGISTRATION_RSI_V2.md.
Predictions are PREDICTIONS. Only oracle-revealed labels are fitness.
Defined labels: only via test-campaign oracle + final reporting.
"""
import os, sys, json, time, argparse, hashlib
import numpy as np
from scipy.special import ndtr
from scipy.stats import spearmanr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_pools, _codes, in_band, TARGET, BAND_LO, BAND_HI, V2

RES = os.path.join(V2, "results"); os.makedirs(RES, exist_ok=True)
D_BLOCK = 512            # hashed dims per block, 3 blocks -> 1536
D128_BLOCK = 43          # residual/sketch hashed dims per block -> 129
LAMBDAS = (0.01, 0.03, 0.1, 0.3)

# ---------------------------------------------------------------- encoding
def _hash_tables(d, seed):
    rng = np.random.default_rng(seed)
    tabs = []
    for size in (1024, 4096, 8192):
        tabs.append((rng.integers(0, d, size),
                     rng.choice([-1., 1.], size).astype(np.float32)))
    return tabs

def hashed_encode(seqs, d, seed=0):
    """Signed hashing of 5mer/6mer/pos-binned-5mer counts -> (n, 3d) float32."""
    tabs = _hash_tables(d, seed)
    out = np.zeros((len(seqs), 3 * d), dtype=np.float32)
    CH = 5000
    for s0 in range(0, len(seqs), CH):
        chunk = seqs[s0:s0 + CH]; a = _codes(chunk); n, L = a.shape
        for bi, (k, bins) in enumerate([(5, 1), (6, 1), (5, 8)]):
            W = L - k + 1
            idx = np.zeros((n, W), dtype=np.int32); valid = np.ones((n, W), bool)
            for j in range(k):
                seg = a[:, j:j + W]; valid &= seg < 4
                idx = idx * 4 + np.where(seg < 4, seg, 0)
            if bins > 1:
                idx = idx + (np.arange(W) * bins // W)[None, :] * (4 ** k)
            buck, sign = tabs[bi]
            flat = (np.arange(n)[:, None] * d + buck[idx]).ravel()
            vals = (sign[idx] / W).ravel(); m = valid.ravel()
            out[s0:s0 + n, bi * d:(bi + 1) * d] = np.bincount(
                flat[m], weights=vals[m], minlength=n * d).reshape(n, d)
    return out

def znorm(Z):
    n = np.sqrt((Z.astype(np.float64) ** 2).sum(1, keepdims=True)) + 1e-9
    return (Z / n).astype(np.float32)

# ---------------------------------------------------------------- prepare
def prepare():
    cache = os.path.join(RES, "prepared.npz")
    if os.path.exists(cache):
        print("prepared cache exists", flush=True); return
    t0 = time.time(); pools = load_pools()
    meta_seqs = pools['complex_dev'][0] + pools['complex_val'][0] + pools['complex_eval'][0]
    meta_y = np.concatenate([pools[k][1] for k in
                             ('complex_dev', 'complex_val', 'complex_eval')])
    def_seqs, def_y = pools['defined_campaign']
    test_seqs, test_y = pools['defined_test']
    n_meta = len(meta_y); D = 3 * D_BLOCK
    fold = np.arange(n_meta) % 5
    # pass 1: fold Grams (streaming chunks)
    Grams = np.zeros((5, D, D), dtype=np.float64)
    bs = np.zeros((5, D)); mus = np.zeros(5); cnts = np.zeros(5)
    Z128_meta = np.zeros((n_meta, 3 * D128_BLOCK), dtype=np.float16)
    for s0 in range(0, n_meta, 10000):
        seqs = meta_seqs[s0:s0 + 10000]; y = meta_y[s0:s0 + 10000]
        Z = hashed_encode(seqs, D_BLOCK, seed=0)
        Z128_meta[s0:s0 + len(seqs)] = hashed_encode(seqs, D128_BLOCK, seed=1)
        f = fold[s0:s0 + len(seqs)]
        for k in range(5):
            m = f == k
            if m.sum():
                Grams[k] += Z[m].T @ Z[m]; bs[k] += Z[m].T @ y[m]
                mus[k] += y[m].sum(); cnts[k] += m.sum()
        print(f"pass1 meta {s0+len(seqs)}/{n_meta} {time.time()-t0:.0f}s", flush=True)
    mu_all = meta_y.mean()
    # fold models per lambda: train on other folds. Centre: use train-fold mean.
    # b_k stored as Z^T y (uncentred); solve with intercept via centring approx:
    # w solves (G + lam I) w = Z^T (y - mu_train); Z^T mu = mu * colsum.
    # colsum per fold needed: recompute cheaply? store during pass1 would be
    # better; approximate colsum from Grams? Instead solve uncentred with
    # intercept absorbed: hashed features have ~zero-mean signs, intercept
    # handled by adding mu_train after. Disclosed approximation, same for all arms.
    models = {}   # lam -> (5, D) weights, (5,) intercepts
    Gtot, btot = Grams.sum(0), bs.sum(0)
    for lam in LAMBDAS:
        W = np.zeros((5, D)); inter = np.zeros(5)
        for k in range(5):
            Gtr, btr = Gtot - Grams[k], btot - bs[k]
            mu_tr = (mus.sum() - mus[k]) / (cnts.sum() - cnts[k])
            # centre b: Z^T(y-mu) = btr - mu*colsum_tr ; colsum approx via
            # mean feature vector * n: estimate colsum_tr from btr of ones?
            # We instead fit w on uncentred y with strong-ish lam and set
            # intercept 0; predictions then include mean level through w.
            W[k] = np.linalg.solve(Gtr + lam * np.eye(D), btr)
            inter[k] = 0.0
        models[lam] = (W, inter)
        print(f"fold models lam={lam} {time.time()-t0:.0f}s", flush=True)
    del Grams
    # pass 2: predictions meta (cross-fitted per lambda), defined, test
    def predict_all(seqs, W):
        preds = np.zeros((len(seqs), 5), dtype=np.float32)
        Z128 = np.zeros((len(seqs), 3 * D128_BLOCK), dtype=np.float32)
        for s0 in range(0, len(seqs), 10000):
            chunk = seqs[s0:s0 + 10000]
            Z = hashed_encode(chunk, D_BLOCK, seed=0)
            preds[s0:s0 + len(chunk)] = Z @ W.T
            Z128[s0:s0 + len(chunk)] = hashed_encode(chunk, D128_BLOCK, seed=1)
            print(f"  predict {s0+len(chunk)}/{len(seqs)} {time.time()-t0:.0f}s", flush=True)
        return preds, Z128
    best = None
    meta_preds_by_lam = {}
    for lam in LAMBDAS:
        W, _ = models[lam]
        # cross-fitted: each seq predicted by model excluding its fold
        # need per-seq fold predictions: encode once per lam is wasteful;
        # do single pass below instead (first lam pass stores Z? no).
        meta_preds_by_lam[lam] = None
    # single pass computing all-lambda fold predictions for meta
    Wstack = {lam: models[lam][0] for lam in LAMBDAS}
    meta_pred_folds = {lam: np.zeros((n_meta, 5), dtype=np.float32) for lam in LAMBDAS}
    for s0 in range(0, n_meta, 10000):
        chunk = meta_seqs[s0:s0 + 10000]
        Z = hashed_encode(chunk, D_BLOCK, seed=0)
        for lam in LAMBDAS:
            meta_pred_folds[lam][s0:s0 + len(chunk)] = Z @ Wstack[lam].T
        print(f"pass2 meta {s0+len(chunk)}/{n_meta} {time.time()-t0:.0f}s", flush=True)
    for lam in LAMBDAS:
        cf = meta_pred_folds[lam][np.arange(n_meta), fold]
        sp = spearmanr(cf, meta_y).statistic
        print(f"lam {lam} cross-fitted spearman {sp:.4f} mae {np.abs(cf-meta_y).mean():.3f}")
        if best is None or sp > best[0]:
            best = (sp, lam)
    lam_best = best[1]; print("chosen lambda", lam_best, "spearman", best[0])
    P = meta_pred_folds[lam_best]
    mu_cf_raw = P[np.arange(n_meta), fold].astype(float)
    # global affine recalibration on cross-fitted meta (given to all arms):
    # fixes intercept/scale of uncentred ridge solve.
    A = np.vstack([mu_cf_raw, np.ones_like(mu_cf_raw)]).T
    cal_a, cal_b = np.linalg.lstsq(A, meta_y, rcond=None)[0]
    mu_cf = cal_a * mu_cf_raw + cal_b
    sigma_raw_meta = P.std(1).astype(float) * abs(cal_a)
    print(f"global recalibration a={cal_a:.4f} b={cal_b:.4f} mu_cf mean {mu_cf.mean():.3f} vs y {meta_y.mean():.3f}")
    # calibration sigma(x)=sqrt(s0^2+(k*sigma_raw)^2) by Gaussian NLL grid
    resid = meta_y - mu_cf; best_cal = None
    for s0 in np.linspace(0.5, 3.5, 31):
        for kk in np.linspace(0, 30, 31):
            var = s0 ** 2 + (kk * sigma_raw_meta) ** 2
            nll = 0.5 * np.mean(np.log(var) + resid ** 2 / var)
            if best_cal is None or nll < best_cal[0]:
                best_cal = (nll, float(s0), float(kk))
    _, cal_s0, cal_k = best_cal
    diag = {
        "lambda_chosen": lam_best, "crossfitted_spearman": float(best[0]),
        "crossfitted_mae": float(np.abs(resid).mean()),
        "resid_sd": float(resid.std()),
        "sigma_raw_mean": float(sigma_raw_meta.mean()),
        "sigma_raw_vs_abserr_spearman": float(spearmanr(sigma_raw_meta, np.abs(resid)).statistic),
        "cal_s0": cal_s0, "cal_k": cal_k, "global_cal_a": float(cal_a),
        "global_cal_b": float(cal_b),
        "meta_band_prevalence": float(in_band(meta_y).mean()),
        "oracle_upper_meta_10k": float(min(1.0, in_band(meta_y).sum() / 10000)),
    }
    print("DIAG", json.dumps(diag, indent=1), flush=True)
    W = Wstack[lam_best]
    def_preds, Z128_def = predict_all(def_seqs, W)
    test_preds, _ = predict_all(test_seqs, W)
    np.savez_compressed(
        cache, meta_y=meta_y, mu_cf=mu_cf, sigma_raw_meta=sigma_raw_meta,
        Z128_meta=Z128_meta, def_y=def_y, mu_def=cal_a*def_preds.mean(1)+cal_b,
        sigma_raw_def=def_preds.std(1)*abs(cal_a), Z128_def=Z128_def,
        test_y=test_y, mu_test=cal_a*test_preds.mean(1)+cal_b,
        sigma_raw_test=test_preds.std(1)*abs(cal_a),
        diag_json=np.array(json.dumps(diag)))
    print("prepared saved", round(time.time() - t0), "s", flush=True)

def load_prepared():
    z = np.load(os.path.join(RES, "prepared.npz"))
    d = {k: z[k] for k in z.files}
    d['diag'] = json.loads(str(d.pop('diag_json')))
    for prefix in ('meta', 'def', 'test'):
        if f'sigma_model_{prefix}' in d:
            d[f'sigma_{prefix}'] = d[f'sigma_model_{prefix}']
        else:
            d[f'sigma_{prefix}'] = np.sqrt(d['diag']['cal_s0'] ** 2 +
                                           (d['diag']['cal_k'] * d[f'sigma_raw_{prefix}']) ** 2)
    return d

# ---------------------------------------------------------------- genome
GENOME_SPEC = {  # name: (lo, hi, hand_default)
    'sigma_scale': (0.4, 2.5, 1.0), 'sigma_decay': (0.0, 3.0, 0.5),
    'unc_bonus': (0.0, 0.6, 0.15), 'unc_decay': (0.0, 4.0, 1.0),
    'a_inh': (0.0, 1.0, 0.2), 'a_nov': (0.0, 0.6, 0.05),
    'a_red': (0.0, 2.5, 0.5), 'explore_frac': (0.0, 0.35, 0.08),
    'thompson': (0.0, 1.5, 0.3), 'calib_strength': (0.0, 1.0, 0.7),
    'resid_lam': (0.03, 30.0, 1.0), 'target_offset': (-0.6, 0.6, 0.0),
}
GNAMES = list(GENOME_SPEC)
def genome_vec(g): return np.array([g[k] for k in GNAMES], dtype=float)
def vec_genome(v):
    return {k: float(np.clip(v[i], *GENOME_SPEC[k][:2])) for i, k in enumerate(GNAMES)}
def hand_genome(): return {k: GENOME_SPEC[k][2] for k in GNAMES}
def greedy_genome():
    g = hand_genome()
    g.update(sigma_scale=1.0, sigma_decay=0, unc_bonus=0, a_inh=0, a_nov=0,
             a_red=0, explore_frac=0, thompson=0, target_offset=0)
    return g
def ucb_genome():
    g = greedy_genome(); g['unc_bonus'] = 0.25; return g

# ---------------------------------------------------------------- campaign
class Pool:
    """Candidate pool with prior predictions (labelled predictions) + oracle y."""
    def __init__(self, mu, sigma, Z128, y):
        self.mu, self.sigma, self.y = mu.astype(float), sigma.astype(float), y.astype(float)
        self.Zn = znorm(Z128.astype(np.float32))
        self.z_sigma = (self.sigma - self.sigma.mean()) / (self.sigma.std() + 1e-9)
        self.n = len(y)

STRATEGIES = {}
def _strategies():
    if STRATEGIES: return STRATEGIES
    gp = greedy_genome()
    th = greedy_genome(); th['thompson'] = 1.0
    uc = greedy_genome(); uc['unc_bonus'] = 0.35
    pe = hand_genome(); pe.update(a_inh=0.5, a_red=1.0, explore_frac=0.1, thompson=0.3)
    rd = hand_genome(); rd.update(a_nov=0.6, sigma_scale=2.5, unc_bonus=0.6,
                                  explore_frac=0.35, a_red=1.5)
    STRATEGIES.update({'greedy_p': gp, 'thompson': th, 'ucb': uc,
                       'poolevo': pe, 'randomdiv': rd})
    return STRATEGIES

def run_campaign(pool, budget, seed, genome=None, arm='genome',
                 op_weights=(0.55, 0.20, 0.15, 0.10), adapt_v1=None,
                 bandit_priors=None, log=False):
    """Hidden-label campaign. Arms: random/greedy/greedy_p/ucb/genome/
    evolution/rsi_v1/rsi_v3_bandit/factorial_hybrid."""
    rng = np.random.default_rng(seed)
    g = genome or hand_genome()
    queried, revealed, sources = [], [], []
    qset = np.zeros(pool.n, bool)
    op_stats = {op: [0, 0] for op in ('inherit', 'greedy', 'explore', 'diverse')}
    cs = dict(n=0, smu=0., sy=0., smumu=0., smuy=0.)
    d128 = pool.Zn.shape[1]
    Gram_r = np.zeros((d128, d128)); b_r = np.zeros(d128)
    weights = np.array(op_weights, dtype=float)
    adapt_log = []
    strat_names = list(_strategies())
    if bandit_priors:
        alpha = np.array([bandit_priors[s][0] for s in strat_names], dtype=float)
        beta = np.array([bandit_priors[s][1] for s in strat_names], dtype=float)
    else:
        alpha = np.ones(len(strat_names)) * 2; beta = np.ones(len(strat_names)) * 20
    alpha0, beta0 = alpha.copy(), beta.copy()
    bandit_log = []

    def calib_ab():
        if cs['n'] < 50: return 1.0, 0.0
        n, smu, sy = cs['n'], cs['smu'], cs['sy']
        denom = n * cs['smumu'] - smu ** 2
        if denom <= 1e-9: return 1.0, 0.0
        a_ols = (n * cs['smuy'] - smu * sy) / denom
        b_ols = (sy - a_ols * smu) / n
        s = g['calib_strength'] if arm in ('genome', 'factorial_hybrid') else 0.7
        return 1 + s * (a_ols - 1), s * b_ols

    def reveal(idx, src):
        idx = np.asarray(idx, dtype=int); y = pool.y[idx]
        queried.extend(idx.tolist()); revealed.extend(y.tolist())
        sources.extend([src] * len(idx)); qset[idx] = True
        if src in op_stats:
            op_stats[src][0] += len(idx); op_stats[src][1] += int(in_band(y).sum())
        mu_q = pool.mu[idx]
        cs['n'] += len(idx); cs['smu'] += mu_q.sum(); cs['sy'] += y.sum()
        cs['smumu'] += (mu_q ** 2).sum(); cs['smuy'] += (mu_q * y).sum()
        a, b = calib_ab(); resid = y - (a * mu_q + b); Zq = pool.Zn[idx]
        Gram_r[:] += Zq.T @ Zq; b_r[:] += Zq.T @ resid
        return y

    init = rng.choice(pool.n, size=min(200, budget), replace=False)
    reveal(init, 'seed')
    next_adapt = 2000
    while len(queried) < budget:
        batch = min(500, budget - len(queried)); t = len(queried) / budget
        if arm == 'random':
            cand = rng.choice(np.where(~qset)[0], size=batch, replace=False)
            reveal(cand, 'random'); continue
        a, b = calib_ab()
        lam_r = g['resid_lam'] if arm in ('genome', 'factorial_hybrid') else 1.0
        try: delta = np.linalg.solve(Gram_r + lam_r * np.eye(d128), b_r)
        except np.linalg.LinAlgError: delta = np.zeros(d128)
        mu_upd = a * pool.mu + b + pool.Zn @ delta
        q_idx = np.array(queried); q_y = np.array(revealed)
        parents = q_idx[np.argsort(np.abs(q_y - TARGET))[:50]]
        pc = pool.Zn[parents].mean(0); pc /= (np.linalg.norm(pc) + 1e-9)
        parent_sim = pool.Zn @ pc
        qc = pool.Zn[q_idx].mean(0); qc /= (np.linalg.norm(qc) + 1e-9)
        queried_sim = pool.Zn @ qc
        selected = qset.copy()

        def pick_genome(gg, k, pure_greedy=False):
            if k <= 0: return np.array([], dtype=int)
            s_t = gg['sigma_scale'] * np.exp(-gg['sigma_decay'] * t)
            mu_s = mu_upd.copy()
            if gg['thompson'] > 0:
                mu_s = mu_s + gg['thompson'] * np.exp(-gg['unc_decay'] * t) * \
                    pool.sigma * rng.standard_normal(pool.n)
            sig_t = np.maximum(pool.sigma * s_t, 1e-6)
            pb = ndtr((BAND_HI - (mu_s - gg['target_offset'])) / sig_t) - \
                 ndtr((BAND_LO - (mu_s - gg['target_offset'])) / sig_t)
            if pure_greedy:
                score = -np.abs(mu_upd - TARGET)
            else:
                score = np.log(np.maximum(pb, 1e-12)) + \
                    gg['unc_bonus'] * np.exp(-gg['unc_decay'] * t) * pool.z_sigma + \
                    gg['a_inh'] * _z(parent_sim) - gg['a_nov'] * _z(queried_sim)
            score[selected] = -np.inf
            picks = []
            if gg['explore_frac'] > 0 and not pure_greedy:
                n_ex = int(round(gg['explore_frac'] * np.exp(-gg['unc_decay'] * t) * k))
                if n_ex > 0:
                    near = np.abs(mu_upd - TARGET) < 2.5 * pool.sigma
                    escore = pool.z_sigma - gg['a_nov'] * _z(queried_sim)
                    escore[selected | ~near] = -np.inf
                    ex = np.argpartition(-escore, n_ex)[:n_ex]
                    picks.extend(ex.tolist()); score[ex] = -np.inf
            n_main = k - len(picks)
            if gg['a_red'] > 0 and n_main > 0 and not pure_greedy:
                short = np.argpartition(-score, min(2500, pool.n - 1))[:2500]
                short = short[np.isfinite(score[short])]
                sscore = score[short].copy(); alive = np.ones(len(short), bool)
                picked_local = []
                while len(picked_local) < n_main and alive.any():
                    take = min(50, n_main - len(picked_local))
                    cand_local = np.where(alive)[0]
                    top = cand_local[np.argpartition(-sscore[cand_local],
                                      min(take, len(cand_local) - 1))[:take]]
                    picked_local.extend(top.tolist()); alive[top] = False
                    if alive.any():
                        cent = pool.Zn[short[top]].mean(0)
                        cent /= (np.linalg.norm(cent) + 1e-9)
                        sscore = sscore - gg['a_red'] * np.maximum(pool.Zn[short] @ cent, 0) / 10.0
                picks.extend(short[picked_local].tolist())
            elif n_main > 0:
                picks.extend(np.argpartition(-score, n_main)[:n_main].tolist())
            out = np.array(picks[:k], dtype=int); selected[out] = True
            return out

        def pick_evolution(k, wts):
            closeness = -np.abs(mu_upd - TARGET); cz = _z(closeness)
            scores = {'inherit': cz + 0.5 * _z(parent_sim), 'greedy': closeness,
                      'explore': cz + 0.5 * _z(parent_sim) + 0.3 * rng.standard_normal(pool.n),
                      'diverse': cz - _z(queried_sim)}
            out_all = []
            for op, kk in zip(('inherit', 'greedy', 'explore', 'diverse'),
                              _allocate(wts, k)):
                if kk <= 0: continue
                sc = scores[op].copy(); sc[selected] = -np.inf
                cand = np.argpartition(-sc, kk)[:kk]
                selected[cand] = True; out_all.append((cand, op))
            return out_all

        if arm == 'greedy':
            reveal(pick_genome(greedy_genome(), batch, pure_greedy=True), 'greedy')
        elif arm == 'greedy_p':
            reveal(pick_genome(greedy_genome(), batch), 'greedy_p')
        elif arm == 'ucb':
            reveal(pick_genome(ucb_genome(), batch), 'ucb')
        elif arm == 'genome':
            reveal(pick_genome(g, batch), 'genome')
        elif arm == 'factorial_hybrid':
            reveal(pick_genome(g, batch // 2), 'genome')
            for cand, op in pick_evolution(batch - batch // 2, weights):
                reveal(cand, op)
        elif arm == 'rsi_v3_bandit':
            strats = _strategies(); done = len(queried)
            if done < 1000:
                alloc = np.zeros(len(strat_names), dtype=int); alloc[0] = batch
                phase = 'init'
            elif done >= budget - 1500 and budget >= 10000:
                best = int(np.argmax(alpha / (alpha + beta)))
                alloc = np.zeros(len(strat_names), dtype=int); alloc[best] = batch
                phase = 'confirm'
            else:
                theta = rng.beta(alpha, beta)
                w = np.exp((theta - theta.max()) / 0.01); w = w / w.sum()
                w = 0.7 * w + 0.3 * np.eye(len(w))[0]  # incumbent protection
                alloc = _allocate(w, batch); phase = 'adaptive'
            bandit_log.append({'at': done, 'phase': phase, 'alloc': alloc.tolist(),
                               'posterior_mean': (alpha / (alpha + beta)).tolist()})
            for si, k in enumerate(alloc):
                if k <= 0: continue
                y = reveal(pick_genome(strats[strat_names[si]], int(k)),
                           strat_names[si])
                hits = int(in_band(y).sum())
                alpha[si] = alpha0[si] + 0.995 * (alpha[si] - alpha0[si]) + hits
                beta[si] = beta0[si] + 0.995 * (beta[si] - beta0[si]) + (len(y) - hits)
        else:  # evolution / rsi_v1
            for cand, op in pick_evolution(batch, weights):
                reveal(cand, op)
            if arm == 'rsi_v1' and adapt_v1 is not None and \
                    len(queried) >= next_adapt and len(queried) < budget:
                new_w, info = adapt_v1(len(queried) // 2000, op_stats, weights.copy())
                adapt_log.append(info); weights = np.array(new_w, dtype=float)
                next_adapt += 2000
    q_y = np.array(revealed); hits = in_band(q_y); cum = np.cumsum(hits)
    m = {'inband_hit_rate': float(hits.mean()), 'hits': int(hits.sum()),
         'mean_abs_err': float(np.abs(q_y - TARGET).mean()),
         'duplicate_queries': int(len(queried) - len(set(queried)))}
    for cp in (500, 2000, 10000):
        if cp <= budget: m[f'inband_at_{cp}'] = float(hits[:cp].mean())
    hit100 = np.where(cum >= 100)[0]
    m['queries_to_100'] = int(hit100[0] + 1) if len(hit100) else None
    if log:
        m['_queried'] = queried; m['_revealed'] = revealed; m['_sources'] = sources
        m['_adapt_log'] = adapt_log; m['_op_stats'] = op_stats
        m['_bandit_log'] = bandit_log
    return m

def _z(x):
    return (x - x.mean()) / (x.std() + 1e-9)

def _allocate(weights, batch):
    raw = np.asarray(weights) * batch
    counts = np.floor(raw).astype(int)
    for i in np.argsort(-(raw - counts))[:batch - counts.sum()]:
        counts[i] += 1
    return counts

# ---------------------------------------------------------------- meta evolution
def make_configs(data, n_configs, seed0, pool_size=25000):
    rng = np.random.default_rng(seed0)
    configs = []
    for i in range(n_configs):
        idx = rng.choice(len(data['meta_y']), size=pool_size, replace=False)
        pool = Pool(data['mu_cf'][idx], data['sigma_meta'][idx],
                    data['Z128_meta'][idx].astype(np.float32), data['meta_y'][idx])
        configs.append((pool, seed0 + 1000 + i))
    return configs

def eval_genome(genome, configs, budget=2500):
    rates = [run_campaign(pool, budget, seed, genome=genome, arm='genome')
             ['inband_hit_rate'] for pool, seed in configs]
    rates = np.array(rates)
    return rates

def meta_evolve(data, smoke=False):
    t0 = time.time()
    pop_n = 10 if smoke else 28
    gens = 3 if smoke else 14
    n_cfg = 3 if smoke else 6
    rng = np.random.default_rng(20261220)
    lo = np.array([GENOME_SPEC[k][0] for k in GNAMES])
    hi = np.array([GENOME_SPEC[k][1] for k in GNAMES])
    pop = [genome_vec(greedy_genome()), genome_vec(ucb_genome()),
           genome_vec(hand_genome())]
    while len(pop) < pop_n:
        pop.append(lo + rng.random(len(GNAMES)) * (hi - lo))
    pop = np.array(pop)
    history = []
    for gen in range(gens):
        configs = make_configs(data, n_cfg, seed0=50000 + gen * 100)
        fits, raw = [], []
        for v in pop:
            rates = eval_genome(vec_genome(v), configs)
            raw.append(rates.mean())
            fits.append(rates.mean() - 1.0 * rates.std(ddof=1) / np.sqrt(len(rates)))
        fits, raw = np.array(fits), np.array(raw)
        order = np.argsort(-fits)
        history.append({'gen': gen, 'best_lcb': float(fits[order[0]]),
                        'best_raw': float(raw[order[0]]),
                        'median_raw': float(np.median(raw)),
                        'greedy_seed_raw': float(raw[0]) if gen == 0 else None,
                        'best_genome': vec_genome(pop[order[0]])})
        print(f"gen {gen} best_raw {raw[order[0]]:.4f} median {np.median(raw):.4f} "
              f"{time.time()-t0:.0f}s", flush=True)
        elites = pop[order[:4]]
        children = [e.copy() for e in elites]
        while len(children) < pop_n:
            def tourney():
                cand = rng.choice(pop_n, size=3, replace=False)
                return pop[cand[np.argmax(fits[cand])]]
            p1, p2 = tourney(), tourney()
            child = np.where(rng.random(len(GNAMES)) < 0.5, p1, p2)
            mut = rng.random(len(GNAMES)) < 0.35
            child = child + mut * rng.standard_normal(len(GNAMES)) * 0.15 * (hi - lo)
            children.append(np.clip(child, lo, hi))
        pop = np.array(children)
    # nested validation set B
    configs_b = make_configs(data, 6 if smoke else 12, seed0=99000)
    # top-5 by last-gen fitness recomputed on fresh set-A configs for fairness
    configs_a2 = make_configs(data, n_cfg, seed0=77000)
    cand_idx = list(range(min(5, pop_n)))
    # evaluate whole final pop on A2 to pick top5 (cheap enough, logged)
    raw_a2, lcb_a2 = [], []
    for v in pop:
        rates = eval_genome(vec_genome(v), configs_a2)
        raw_a2.append(rates.mean())
        lcb_a2.append(rates.mean() - rates.std(ddof=1) / np.sqrt(len(rates)))
    raw_a2, lcb_a2 = np.array(raw_a2), np.array(lcb_a2)
    top5 = np.argsort(-lcb_a2)[:5]
    noshrink_idx = int(np.argmax(raw_a2))
    results_b = {}
    for label, v in [('greedy_equiv', genome_vec(greedy_genome()))] + \
                    [(f'top{i}', pop[j]) for i, j in enumerate(top5)] + \
                    [('noshrink', pop[noshrink_idx])]:
        rates = eval_genome(vec_genome(v), configs_b)
        results_b[label] = {'genome': vec_genome(v), 'rates': rates.tolist(),
                            'mean': float(rates.mean()),
                            'lcb': float(rates.mean() - rates.std(ddof=1) / np.sqrt(len(rates)))}
        print(f"nested B {label} mean {rates.mean():.4f} lcb {results_b[label]['lcb']:.4f}",
              flush=True)
    champ_label = max([k for k in results_b if k.startswith('top')],
                      key=lambda k: results_b[k]['lcb'])
    deployed = results_b[champ_label]['genome']
    deployed_label = champ_label
    if results_b[champ_label]['lcb'] <= results_b['greedy_equiv']['lcb']:
        deployed, deployed_label = greedy_genome(), 'greedy_equiv_rollback'
    # bandit strategy priors from inner meta campaigns (meta-learned prior)
    strat_configs = make_configs(data, 6 if smoke else 12, seed0=135000)
    bandit_priors = {}
    for sname, sgenome in _strategies().items():
        rates = eval_genome(sgenome, strat_configs)
        r = float(rates.mean())
        bandit_priors[sname] = [1 + 200 * r, 1 + 200 * (1 - r)]
        print(f"strategy prior {sname} inner rate {r:.4f}", flush=True)
    out = {'history': history, 'nested_b': results_b, 'bandit_priors': bandit_priors,
           'champion_label': champ_label, 'deployed_label': deployed_label,
           'deployed_genome': deployed,
           'noshrink_genome': results_b['noshrink']['genome'],
           'final_pop_raw_a2': raw_a2.tolist(), 'seconds': time.time() - t0}
    with open(os.path.join(RES, 'meta_evolution_smoke.json' if smoke
                           else 'meta_evolution.json'), 'w') as f:
        json.dump(out, f, indent=2)
    print("meta evolution done", deployed_label, round(time.time() - t0), "s", flush=True)
    return out

# ---------------------------------------------------------------- test arms
def test_arms(data, meta, smoke=False):
    t0 = time.time()
    pool = Pool(data['mu_def'], data['sigma_def'], data['Z128_def'], data['def_y'])
    champ = meta['deployed_genome']
    nounc = dict(champ); nounc.update(unc_bonus=0, thompson=0, explore_frac=0)
    # no-uncertainty also needs constant sigma: handled via sigma_scale tiny?
    # sigma variation enters P_band; set a flag genome key via sigma_scale and
    # pool copy with constant sigma for that arm.
    pool_const = Pool(data['mu_def'], np.full_like(data['sigma_def'],
                      np.median(data['sigma_def'])), data['Z128_def'], data['def_y'])
    seeds = [1000, 1001] if smoke else list(range(1000, 1010))
    budget = 2000 if smoke else 10000
    arms = [
        ('random', dict(arm='random'), pool),
        ('greedy', dict(arm='greedy'), pool),
        ('ucb_greedy', dict(arm='ucb'), pool),
        ('fixed_evolution', dict(arm='evolution'), pool),
        ('rsi_v1', dict(arm='rsi_v1'), pool),
        ('greedy_p', dict(arm='greedy_p'), pool),
        ('rsi_v2', dict(arm='genome', genome=champ), pool),
        ('rsi_v3_bandit', dict(arm='rsi_v3_bandit',
                               bandit_priors=meta.get('bandit_priors')), pool),
        ('factorial_hybrid', dict(arm='factorial_hybrid', genome=champ), pool),
        ('abl_no_meta', dict(arm='genome', genome=hand_genome()), pool),
        ('abl_no_uncertainty', dict(arm='genome', genome=nounc), pool_const),
        ('abl_no_shrinkage', dict(arm='genome', genome=meta['noshrink_genome']), pool),
    ]
    # RSI v1 adaptation: validate candidates on meta inner configs
    val_configs = make_configs(data, 3, seed0=123000, pool_size=25000)
    def make_adapt(rng_seed):
        rng = np.random.default_rng(rng_seed)
        def adapt(round_idx, op_stats, weights):
            cands = [weights]
            for _ in range(8):
                cands.append(rng.dirichlet(np.maximum(weights, 0.02) * 12))
            scores = []
            for w in cands:
                rates = [run_campaign(p, 2000, s, arm='evolution',
                                      op_weights=tuple(w))['inband_hit_rate']
                         for p, s in val_configs]
                scores.append(np.array(rates))
            cur, best_i = scores[0], int(np.argmax([s.mean() for s in scores[1:]])) + 1
            diffs = scores[best_i] - cur
            margin, se = diffs.mean(), diffs.std(ddof=1) / np.sqrt(len(diffs))
            adopted = margin > 0.0005 + 2 * se
            info = {'round': round_idx, 'margin_pp': float(margin * 100),
                    'se_pp': float(se * 100), 'adopted': bool(adopted),
                    'weights_before': weights.tolist(),
                    'weights_after': (cands[best_i] if adopted else weights).tolist()}
            return (cands[best_i] if adopted else weights), info
        return adapt
    all_metrics = []; ledger = {}
    for seed in seeds:
        for name, kw, p in arms:
            kw2 = dict(kw)
            if name == 'rsi_v1':
                kw2['adapt_v1'] = make_adapt(seed * 7 + 1)
            m = run_campaign(p, budget, seed, log=True, **kw2)
            queried = m.pop('_queried'); revealed = m.pop('_revealed')
            sources = m.pop('_sources'); adapt_log = m.pop('_adapt_log')
            bandit_log = m.pop('_bandit_log', [])
            ledger[f"{name}_{seed}"] = np.array(queried)
            op_stats = m.pop('_op_stats')
            # portfolio diversity: mean pairwise sketch distance among hits
            q_idx = np.array(queried); hits_idx = q_idx[in_band(np.array(revealed))]
            if len(hits_idx) > 2:
                sub = hits_idx[:200]
                Zn = pool.Zn[sub]; sim = Zn @ Zn.T
                iu = np.triu_indices(len(sub), 1)
                m['hit_portfolio_mean_cosine'] = float(sim[iu].mean())
            m.update(arm=name, seed=seed, adapt_log=adapt_log, op_stats=op_stats, bandit_log=bandit_log)
            all_metrics.append(m)
            print(name, seed, round(m['inband_hit_rate'], 4),
                  round(time.time() - t0), 's', flush=True)
    tag = 'smoke' if smoke else 'full'
    np.savez_compressed(os.path.join(RES, f'query_ledger_{tag}.npz'), **ledger)
    with open(os.path.join(RES, f'test_metrics_{tag}.json'), 'w') as f:
        json.dump(all_metrics, f, indent=2)
    print("test arms done", round(time.time() - t0), "s", flush=True)
    return all_metrics

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage', choices=['prepare', 'meta', 'test', 'all'])
    ap.add_argument('--smoke', action='store_true')
    args = ap.parse_args()
    if args.stage in ('prepare', 'all'):
        prepare()
    if args.stage in ('meta', 'all'):
        data = load_prepared(); meta_evolve(data, smoke=args.smoke)
    if args.stage in ('test', 'all'):
        data = load_prepared()
        with open(os.path.join(RES, 'meta_evolution_smoke.json' if args.smoke
                               else 'meta_evolution.json')) as f:
            meta = json.load(f)
        test_arms(data, meta, smoke=args.smoke)

if __name__ == '__main__':
    main()
