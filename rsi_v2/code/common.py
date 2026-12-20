#!/usr/bin/env python3
"""RSI v2 shared core. Predictions are PREDICTIONS, never measurements.
Only oracle-revealed labels count as fitness. Defined-medium labels are
touched only inside the preregistered transfer campaigns (query oracle)
and final reporting on defined_test."""
import os, json, hashlib
import numpy as np
from scipy import sparse
from scipy.special import ndtr  # Phi

BASE = os.path.expanduser("~/workspace/projects/evolution-rsi")
V2 = os.path.join(BASE, "rsi_v2")
TARGET, BAND_LO, BAND_HI = 13.5, 13.25, 13.75

def in_band(y):
    return (y >= BAND_LO) & (y <= BAND_HI)

# ---------------- features: same family as Stage 3 (5mer+6mer+pos-binned 5mer)
def _codes(seqs):
    # seqs: list of bytes/str, equal-ish length; vectorised via np.frombuffer
    L = max(len(s) for s in seqs)
    a = np.full((len(seqs), L), 4, dtype=np.uint8)
    lut = np.full(256, 4, dtype=np.uint8)
    for ch, v in [(65,0),(67,1),(71,2),(84,3)]:  # A C G T
        lut[ch] = v
    for i, s in enumerate(seqs):
        b = s if isinstance(s, bytes) else s.encode()
        a[i, :len(b)] = lut[np.frombuffer(b, dtype=np.uint8)]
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

def encode(seqs):
    a = _codes(seqs)
    return sparse.hstack([_kmer_block(a, 5), _kmer_block(a, 6),
                          _kmer_block(a, 5, bins=8)]).tocsr()

# ---------------- ridge via conjugate gradient (as Stage 3)
def ridge_fit(X, y, lam=0.1, w0=None, iters=400):
    mu = float(y.mean()) if w0 is None else 0.0
    yc = y - mu
    b = X.T @ yc
    if w0 is not None:
        b = b - lam * w0  # penalise deviation from w0: solve (X'X+lam)w = X'y + lam*w0 -> here b already X'yc
        b = X.T @ yc + lam * w0
    w = np.zeros(X.shape[1]) if w0 is None else w0.copy()
    r = b - (X.T @ (X @ w) + lam * w); p = r.copy(); rs = r @ r
    bnorm = b @ b + 1e-12
    for _ in range(iters):
        Ap = X.T @ (X @ p) + lam * p
        alpha = rs / (p @ Ap + 1e-12)
        w += alpha * p; r -= alpha * Ap; rs_new = r @ r
        if rs_new < 1e-10 * bnorm:
            break
        p = r + (rs_new / rs) * p; rs = rs_new
    return mu, w

def p_band(mu, sigma):
    sigma = np.maximum(sigma, 1e-6)
    return ndtr((BAND_HI - mu) / sigma) - ndtr((BAND_LO - mu) / sigma)

def load_pools():
    z = np.load(os.path.join(BASE, "data/vaishnav/pools_stage2.npz"))
    pools = {}
    for name in ["complex_dev","complex_val","complex_eval",
                 "defined_campaign","defined_test"]:
        pools[name] = (list(z[f"{name}_seqs"]), z[f"{name}_y"].astype(float))
    return pools

def sha256_arr(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
