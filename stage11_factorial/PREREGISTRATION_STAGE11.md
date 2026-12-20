# Stage 11 Preregistration — Factorial Attribution + Online-from-v2 (development only)

Date: 2026-12-20. Written before any Stage 11 campaign is run.
Nothing published. **No sealed-test reuse for decisions**: the Siraj
86-CRE test set (Stage 10) and Kircher 23-element test set (Stages 6–9)
are not touched. All Stage 11 data are development units already seen in
earlier stages, disclosed: Siraj validation 28 CREs (Stage 10 pilot,
no tuning then) × 4 units (R/A × HepG2/K562) = 112 units; Kircher
validation 6 elements (Stages 8–9 tuning set). Results are therefore
development/CV evidence only — **no confirmatory or RSI claim can come
from this stage**, whatever the outcome. Confirmation requires a fresh
dataset (audit in report).

## Question
Stage 10 left attribution incomplete: frozen v2 genome beats Greedy-P
externally (+1.08 pp), Thompson operator bandit does not beat v2, hybrid
adds ~0. Which component carries the advantage — genome score terms,
online policy modification, or operator allocation (Thompson vs greedy
selection) — and can an online RSI starting from frozen v2 beat frozen
v2 itself under shrinkage adoption + grouped CV?

## Factorial design (2×2×2, identical budget)
Factors:
- **G genome**: ON = v2 score terms (sharpness s=0.40, w_inh=0.47,
  w_nov=0.38, w_red=0.41; radii 15/50/10 as frozen Stage 10);
  OFF = theta=[1,0,0,0], s=1.0 (plain P(hit), i.e. Greedy-P score).
  Score = theta · [P_s(hit), inh, nov, −red_batch] in both cases.
- **O online modification**: ON = theta adapted within campaign after
  each batch (mechanism below); OFF = theta frozen all campaign.
- **S selector**: greedy = argmax score over available measured pool;
  Thompson = original Stage 6 operator bandit (strength 20,
  mix0 [.6,.2,.1,.05,.05], hit reward, gamma=1; operators O1 global /
  O2 hotspot≤15bp / O3 top-revealed positions / O4 least-queried 50bp
  window / O5 random), picking argmax score within operator pool.
  **Deviation from Stage 10, disclosed**: both selectors rank the
  measured pool only (Stage 10 Thompson could propose unmeasured
  mutants; yield was 99.9% so effect negligible). This isolates
  selector from pool access. G0O0greedy ≡ Greedy-P; G1O0greedy ≡
  frozen v2.

Protocol identical to Stage 10: budget 200, INIT=20 shared random
measured init (same init across arms, crc32(unit|seed) RNG), batch=10,
seeds 0,1,2, hit = delta ≥ +0.30. Surrogate: 79-dim Stage 6 features,
ridge λ=10, revealed labels ×20 refit each batch. Priors: Siraj units
use all-Kircher prior (Stage 10); Kircher units use leave-base-group-out
prior (Stage 6). Campaigns: 118 units × 3 seeds × 8 cells = 2,832
factorial campaigns (+ online grid below).

## Online mechanism (candidate RSI-from-v2)
After each batch, fit penalised logistic regression of hit on recorded
selection-time component vectors [P_s, inh, nov, −red] (+intercept,
not used in ranking) over queried non-init points, Gaussian prior
centred at the arm's initial theta with precision tau (shrinkage toward
frozen policy). **Adoption gate**: fit on first half of revealed
batches, compare log-likelihood on second half vs current theta;
adopt only if held-out-half loglik improves (>0), else rollback
(theta unchanged). Adoption step: theta ← theta + eta·(theta_fit −
theta), clipped a∈[0.2,3], w∈[−0.5,1.5]. Known limitation, stated in
advance: queried points are score-selected (range restriction), so the
fit is associational, not causal.
Factorial online cells use default tau=10, eta=0.5.

## Online hyperparameter grid + nested grouped CV
Grid (G1, greedy selector only): tau ∈ {2,10,50} × eta ∈ {0.25,0.5,1.0}
= 9 configs (default is one of them; 8 extra arms × 118 × 3 = 2,832
extra campaigns; total 5,664).
Clusters = CRE/element (28 Siraj + 6 Kircher = 34). Nested grouped CV:
outer 5 folds (clusters assigned round-robin by sha256 within dataset,
stratified), inner selection = config with best cluster-weighted mean
hit rate on inner clusters; outer folds evaluate selected config vs
frozen v2 (G1O0greedy). Candidate frozen for a future kill-test =
config selected on all 34 dev clusters. Nested estimate, not the
all-dev selected estimate, is the honest development expectation.

## Gates (development evidence only)
- F1 genome main effect (paired, averaged over O,S) > 0, cluster CI.
- F2 online main effect > 0, cluster CI.
- F3 Thompson−greedy main effect, cluster CI (sign reported as-is).
- Interactions G×O, G×S, O×S reported with CIs.
- O1 nested-CV online-selected − frozen v2: point > 0 and practical
  bar ≥ +0.30 pp on outer folds; CI by cluster bootstrap over outer
  clusters. Passing O1 licenses a fresh-dataset kill-test of the frozen
  candidate — it is not itself confirmation and not an RSI claim.
Inference: paired by unit×seed; cluster bootstrap (10k) over 34
clusters; per-dataset breakdowns reported. Absolute pp primary
(Stage 10 lesson); relative secondary with prevalence context.

## Fresh-dataset audit (for future kill-test)
Search for untouched many-element saturation MPRA datasets; audit
element count, single-substitution coverage, licence/access, overlap
with Kircher/Siraj. A dataset with <20 independent elements cannot
serve as confirmatory kill-test alone (cluster count binds, Stage 10
ICC≈0.65). No labels of any fresh candidate are downloaded/inspected
for tuning in this stage.

## Verification
Ledger recomputation: budgets exact, duplicates 0, init identical
across arms, hit rates recomputed from ledger, theta trajectories
logged for online arms (adoption/rollback counts).
