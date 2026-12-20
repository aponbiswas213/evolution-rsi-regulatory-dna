# Stage 12 Report — Online redesign: sign-constrained scalar adaptation + propensity-logged exploration (development only)

**Date:** 2026-12-20 · Preregistered (`PREREGISTRATION_STAGE12.md`, one
pre-full-run smoke amendment adding tau2) · Development units only:
118 units, 34 clusters, seeds 0–2, budget 200, 2,832 campaigns,
566,400 ledger rows. Sealed tests untouched. Nothing published.
**No confirmatory/RSI claim can come from this stage.**

## Simple conclusion first

**The redesign fixes the catastrophe but creates no gain.** Stage 11
online adaptation was −3.12 pp; sign constraints alone cut that to
−0.20 pp, and scalar-only adaptation on propensity-logged exploration
points ties frozen genome+Thompson (−0.002 to −0.16 pp, CIs include
0). Nested grouped CV candidate selection: **−0.059 pp CI
[−0.34,+0.25] — freeze gate FAIL** (point not >0). Meta-learned
state→config rule: −0.14 pp, also fail. **No online candidate is
frozen.** Frozen genome+Thompson remains the candidate awaiting fresh
data. Online self-modification has now failed in every tested form:
unconstrained (−3.12), sign-constrained queried (−0.20),
exploration-fitted full theta (−0.39 to −0.50), scalar-only
(~0 tie), meta-rule (−0.14).

## Arms (cluster-weighted hit rate % @200; pp vs frozen, cluster bootstrap)

| Arm | Cluster-wtd | Unit-wtd | pp vs frozen [CI] | Adoptions/campaign |
|---|---|---|---|---|
| frozen_thompson | 19.65 | 20.99 | — | 0 |
| scalar_red_eps10 | 19.65 | 21.09 | −0.002 [−0.36,+0.36] | 4.9 |
| scalar_temp_eps05 | 19.64 | 21.08 | −0.011 [−0.32,+0.30] | 2.6 |
| sign_explore_tau50 | 19.60 | 21.08 | −0.048 [−0.44,+0.28] | 6.7 |
| scalar_temp_eps10 | 19.49 | 20.94 | −0.164 [−0.44,+0.08] | 3.9 |
| sign_queried | 19.45 | 21.01 | −0.201 [−0.79,+0.32] | 5.7 |
| sign_explore_tau2 | 19.26 | 20.78 | −0.390 [−0.89,+0.08] | 7.4 |
| sign_explore_tau10 | 19.15 | 20.68 | −0.501 [−1.04,−0.09] | 6.8 |

Frozen arm reproduces Stage 11 best cell exactly (20.99 unit-wtd).
Exploration cost is charged: eps=0.10 arms spend ~18/180 post-init
queries uniformly at random with logged propensity eps/|avail|
(98,146 exploration rows incl. init, propensities verified present).

## Diagnosis

- **Sign constraint is the active repair.** Queried-fit with
  w_inh,w_nov,w_red ≥ 0: final theta [1.01, 0.61, 0.37, 0.33] vs
  Stage 11 unconstrained [0.96, −0.40, 0.26, 0.72]. Preventing the
  inheritance sign flip removes ~93% of the harm (−3.12 → −0.20 pp).
- **Exploration-only fitting overshoots inheritance instead:**
  unbiased points say inheritance is even better than frozen
  (w_inh 0.47 → 0.63 at tau10, → 1.15 at tau2), but acting on it
  over-concentrates search and loses −0.39 to −0.50 pp. Prediction
  on unbiased points still ≠ acquisition utility: the score term's
  associational value doesn't price depletion/redundancy dynamics.
  Stronger shrinkage (tau50, w_inh→0.50) approaches frozen from below.
- **Scalar-only is safe and useless:** temperature settles ~1.27,
  redundancy weight 0.41→0.37; both tie frozen cluster-weighted
  (unit-weighted +0.10 pp is cluster-composition noise, CI spans 0).
  Whatever small gain adaptation makes is spent paying the
  exploration tax (eps05 ≈ eps10 > full-theta arms ordering).
- **Meta-rule doesn't help:** init-hit-rate tercile → config rule
  learned inner-fold, outer −0.14 pp CI [−0.52,+0.24]; chosen rules
  unstable across folds. Campaign state at init carries too little
  signal / configs too close to distinguish.
- Nested CV inner selection chose scalar_red/scalar_temp_eps05 in
  all folds; outer −0.059 pp. The least-harmful online variants are
  statistically indistinguishable from frozen — selecting one would
  repeat Stage 11's least-harmful trap. **Not frozen.**

## Gates

- Freeze gate (nested point >0 and CI lower >−0.30): **FAIL**
  (−0.059, lower −0.34).
- Promising bar (+0.30 pp): FAIL for every arm.
- Meta-rule gate: FAIL (−0.14 < best single −0.002).
- Sign-flip audit: zero by construction in sign arms; verified
  final thetas all ≥0.

## Verification
Ledger recomputation exact: 2,832 campaigns, budgets 200 exact,
duplicates 0, max hit-rate diff 0.0, init identical across arms,
exploration propensities logged. Code `code/stage12.py`,
`code/analyse_verify.py`; summary `results/summary_full.json`;
figure `results/stage12_figure.png`.

## Next ranked
1. Stop online-adaptation iteration on dev units — four redesign
   families now tie-or-lose; further variants are selection noise.
   Frozen genome+Thompson awaits fresh many-element data.
2. Manuscript: add Stages 11–12 attribution/redesign-null to
   amendment; terminology unchanged, no online-RSI win anywhere.
3. Fresh-dataset watch (GSE328309 sanity design) for frozen candidate.
4. Explain-back before submission claims.
