# Preregistration — RSI v4 Context-Conditioned Genome Across Regimes

**Written:** 2026-12-20, before any RSI-v4 meta-training or test campaign.
Design: `DESIGN_RSI_V4.md`. A plumbing smoke (tiny pop/gens, 1 regime,
2 seeds, budget 1000) may run to verify code/timing; no design change from
smoke results except bug fixes, disclosed. Nothing published.

## 1. Question and success gates

Can a context-conditioned acquisition genome (state → parameters),
meta-evolved across varied inner regimes on complex-medium data, beat
greedy **and** the RSI-v2 fixed champion genome under equal budget/prior/
surrogate across sealed regimes (defined medium + Gosai human transfer)?

**Primary metric:** in-band hit rate at full budget per regime/seed;
paired differences matched by regime+seed. Primary pooled estimand:
mean paired difference across all regime×seed cells (each cell equal
weight; Gosai cells included).

**Gates (all reported, pass/fail as-is):**
- G-A: pooled v4 − greedy > 0 **and** v4 − v2-fixed > 0 (paired means).
- G-B practical margin: pooled v4 − greedy ≥ +0.30 pp and v4 − v2 ≥
  +0.20 pp. (ChatGPT +1 pp lower-CI gate and DeepSeek >2 pp bar also
  reported against; expected to be hard — stated now, not moved later.)
- G-C majority: v4 mean > greedy mean in ≥5 of 8 regimes and > v2 mean
  in ≥5 of 8.
- G-D no catastrophe: in greedy-favourable regime T1, v4 − greedy ≥
  −0.30 pp.
- G-E conditioning attribution: v4 > shuffled-state and v4 > zero-state
  pooled paired means. If G-A passes but G-E fails, the win is **not**
  attributed to conditioning.
Anything else is a null/partial, reported as such.

## 2. Data, leakage guards, fairness ledger

- Meta-train: Vaishnav complex meta pool only (prepared.npz from v2;
  cross-fitted mu/sigma, Z128 sketch, real labels as inner oracle).
  All meta labels are prior data available to every guided arm via the
  shared surrogate; greedy/Greedy-P/UCB/v2/v4 get identical mu/sigma.
- Sealed test yeast: defined_campaign pool (99,162), labels revealed only
  by querying inside each test campaign. Weak-surrogate regime degrades
  mu identically for all arms (shrink+noise, seeded per regime).
- Sealed test human: Gosai k562_campaign / sknsh_campaign pools,
  locus-disjoint from HepG2 dev (Stage 4 construction). Prior surrogate:
  hashed-feature ridge trained on HepG2 dev labels only (col HepG2),
  sigma from HepG2 val residuals; identical for all arms. K562/SK-N-SH
  labels revealed only by querying. Band [1.10, 1.20], target 1.15.
- State features: revealed labels + prior predictions + campaign
  constants only (DESIGN §2). No hidden prevalence, no test labels.
- Duplicates forbidden; query ledger saved per arm/regime/seed;
  independent verification recomputes headline rates from ledger+labels.
- Compute/meta-training cost disclosed; no test-budget validation tax
  (policy frozen at deployment).

## 3. Genome and meta-evolution (frozen)

Conditioned parameters, sparse state mask, transforms: DESIGN §3.
Base init = v2 champion (target_offset converted to band-width fraction).
Population 20 (incl. zero-W champion, hand genome zero-W, greedy-equiv
zero-W, random), generations 8, 6 paired inner configs/generation
(regime sampling DESIGN §4, seeds fixed in code), fitness =
mean(rate − greedy_rate) − SE − 0.0005·||W||². Elites 4, tournament 3,
uniform crossover, Gaussian mutation σ=15% of range, bounds clipped.
Nested: fresh A2 8 configs → top-5 → disjoint B 16 configs, champion =
best B LCB (rate−greedy). Deploy champion regardless of B vs fixed
(diagnostic reported).

## 4. Sealed test matrix (feasible subset, declared now)

Yeast defined, seeds 1000–1007 (8), batch 500 (250 if budget ≤2500),
init seed set 200:
- T1 greedy-favourable: full pool, band [13.25,13.75], budget 10000, strong surrogate.
- T2 sparse pool: 12,000 subsample (seeded per campaign seed, same across arms), standard band, budget 2500.
- T3 weak surrogate: full pool, mu shrunk 0.55 toward mean + noise sd 1.2 (seeded, same all arms), standard band, budget 10000.
- T4 wide band: [13.0,14.0], budget 10000.
- T5 narrow band: [13.375,13.625], budget 10000.
- T6 low budget: standard band, budget 2500, full pool.
Human Gosai, seeds 1000–1004 (5), budget 5000, batch 500:
- T7 K562 transfer, band [1.10,1.20].
- T8 SK-N-SH transfer, band [1.10,1.20].
Arms (8): greedy, greedy_p, ucb, v2_fixed, v4, v4_shuffled, v4_zero,
static_library members for oracle bound (champion/hand/greedy-equiv/
explore-heavy/inherit-heavy static genomes; oracle = per-regime max mean,
reporting only). In-campaign surrogate update identical mechanism all
guided arms (affine recalibration + residual ridge; genome arms use
champion calib_strength/resid_lam, baselines 0.7/1.0 as in v2 — disclosed
v2 convention; greedy closeness uses updated mu).

Reduced-version rule: if smoke timing extrapolates > ~2.5 h wall, reduce
yeast seeds to 1000–1005 and Gosai budget to 5000 (already), declared in
report. Regimes/arms/gates never reduced silently.

## 5. Reporting

RSI_V4_REPORT.md: per-regime mean±SD all arms, paired diffs with 95% CIs
(bootstrap over regime×seed cells for pooled; per-regime paired t-style
CI), gates verdict, learned state→parameter behaviour (coefficients +
parameter trajectories by regime), ablations, factorial attribution,
terminology honesty, manuscript implication, next ranked steps, figure.
Independent verification script recomputes headline numbers from ledger.
Nulls as-is. Nothing published/submitted.
