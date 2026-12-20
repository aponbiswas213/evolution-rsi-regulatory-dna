# Preregistration Stage 12 — Online redesign (development only)

Date 2026-12-20, before running. Per Stage 11 diagnosis: online theta
adaptation on selection-biased queried data flips inheritance sign
(-3.12 pp). Redesigns tested here, development units only (Siraj
validation 28 CREs x4 units + Kircher validation 6 elements = 118
units, 34 clusters, seeds 0-2, budget 200, hit delta>=0.30).
Sealed tests untouched. No sealed/confirmatory/RSI claim possible.

## Arms (all genome score + Thompson selector unless stated)
1. frozen_thompson: Stage 11 best cell, baseline to beat.
2. scalar_temp_eps{0.05,0.10}: adapt only scalar temperature T in
   [0.5,2.0] multiplying frozen theta; fit on propensity-logged
   uniform exploration points only (init + epsilon picks), profile
   logistic loglik with intercept, shrinkage toward T=1 (prior sd 0.5
   in log T), update each batch, adoption only if exploration
   loglik improves (off-policy-style gate on unbiased points).
3. scalar_red_eps0.10: adapt only redundancy weight w_red in [0,1]
   (sign-constrained), others frozen, same exploration fitting.
4. sign_full_eps0.10: adapt all theta on exploration points only,
   projected sign constraints w_inh,w_nov,w_red >= 0, w_p in
   [0.2,3], shrinkage tau=10 toward frozen theta.
5. sign_full_queried: same sign constraints but fit on all queried
   points (ablation: does sign constraint alone fix Stage 11 harm
   without propensity logging?).
6. meta_rule: config (among arms 2-4 variants) selected per campaign
   by init-hit-rate state via rule learned on inner folds only
   (nested grouped CV); evaluated outer-fold only.

Exploration picks: uniform over available measured candidates,
propensity = eps/|avail| logged in ledger; init propensity logged.
Exploration cost is charged to budget (same 200).

## Gates
- Primary: nested grouped CV (5 folds over 34 clusters; inner folds
  select best candidate config by cluster-weighted hit rate) outer
  estimate candidate - frozen_thompson > 0 point AND CI lower > -0.30
  pp to freeze candidate for future fresh-data test; >+0.30 pp point
  for "promising" label. Otherwise no freeze.
- Secondary: per-arm paired cluster-bootstrap pp vs frozen_thompson;
  theta trajectories (sign flips must be zero by construction in
  sign arms); exploration-cost accounting.
- Meta-rule gate: outer-fold meta_rule > best single config outer
  estimate to claim meta-learning helps (dev only).

## Verification
Ledger recomputation exact, duplicates 0, budgets 200, init identical
across arms, propensities present for exploration rows.

Amendment pre-full-run (smoke only, 1 unit): added sign_explore_eps10_tau2 (weaker shrinkage) after smoke showed tau>=10 exploration fits barely move theta.
