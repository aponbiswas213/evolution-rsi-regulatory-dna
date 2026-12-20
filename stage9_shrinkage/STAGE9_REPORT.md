# Stage 9 Report — Shrinkage Tuning (LOEO-CV) + Thompson Consolidation

**Date:** 2026-12-20 · Preregistered (PREREGISTRATION_STAGE9.md) before any
Stage 9 run, with one disclosed pre-run amendment (freeze allocation =
Thompson win-probability, after smoke showed θ-normalised allocation is
near-uniform). Tuning/selection on 6 validation elements only; sealed test
23 elements × 6 seeds × 6 arms = 828 campaigns, 771,552 ledger rows.
Nothing published.

**Adaptive-reuse disclosure:** the 23 test elements were already the
Stage 7/8 test set and Stage 9's design was motivated by Stage 8 test
results, so these are pre-registered re-test numbers on a reused test set,
not pristine confirmatory evidence.

## Simple conclusion first

**Shrinkage repaired most of the Stage 8 tuning damage but did not create
a gain: λ*=0.125 selected by LOEO-CV (+0.30 pp, CI includes 0), shrunk
genome 8.42% vs original 8.45% @200 on sealed test (−0.029 pp, tie).
Consolidation partially repaired fast Thompson (+0.122 pp @500 vs fast)
but still did not beat original Thompson (−0.033 @500, −0.131 @1000).
The original v2 genome remains the strongest arm. Recommendation: stop
genome tuning on this 6-element validation set.**

Sealed-test hit rate % (Value≥0.30); @200 all 23 elements,
@500/@1000 scaling subset (15 elements, universe ≥1000):

| Arm | @200 | @500 | @1000 | incr 201–500 | incr 501–1000 |
|---|---|---|---|---|---|
| **v2_original** | **8.45±8.49** | **7.28** | **6.04** | 6.39 | 4.81 |
| v2_shrunk (λ=0.125) | 8.42±8.47 | 7.17 | 6.01 | 6.27 | 4.86 |
| thompson_consolidate | 7.32±7.17 | 6.40 | 5.60 | 5.90 | 4.80 |
| thompson_fast | 7.32±7.17 | 6.28 | 5.57 | 5.70 | 4.86 |
| thompson_original | 7.21±7.16 | 6.44 | 5.73 | 6.12 | 5.03 |
| Greedy-P | 6.63±6.63 | 6.10 | 5.57 | 5.87 | 5.04 |

(Deterministic replication check: Greedy-P, v2_original, thompson_fast and
thompson_original absolutes reproduce Stage 8 exactly, same inits/configs.)

Paired diffs (bootstrap CI) and gates:
- **G0 LOEO selection: point PASS, weak.** λ*=0.125, LOEO gain
  +0.299 pp CI [−0.104,+0.688] over λ=0 (72 held-element campaigns/λ).
- **G1 shrunk − original @200 −0.029 pp CI [−0.264,+0.217], 11/23
  elements: FAIL** (statistical tie; Stage 8 full tuning was −0.178, so
  shrinkage recovered ~0.15 pp of the damage but added nothing).
  @500 scaling −0.111 [−0.280,+0.051], @1000 −0.031 [−0.090,+0.028].
- **G2 shrunk − Greedy-P +1.790 pp CI [+1.188,+2.449]: PASS incl. +1 pp
  bar** — but original is better still (+1.819), so shrinkage/tuning
  contributed nothing over the original genome.
- **G3 consolidate − fast @1000 scaling +0.029 pp CI [−0.043,+0.103]:
  point PASS, CI includes 0 — weak.** The real repair is mid-campaign:
  @500 +0.122 [−0.000,+0.249], incremental 201–500 +0.204
  [−0.004,+0.415]; incremental 501–1000 −0.064 (frozen allocation stops
  learning while others keep improving).
- **G4 consolidate − original Thompson @500 −0.033 CI [−0.204,+0.129]:
  FAIL; @1000 −0.131 [−0.227,−0.043], significantly worse.**
- **G5 +1 pp vs Greedy-P: FAIL** (+0.688 @200, +0.033 @1000 scaling);
  parity vs v2_original not reached (−0.876 @500, −0.443 @1000 scaling).

## Shrinkage / LOEO-CV and overfitting audit
Proper LOEO: each fold re-ran Stage 8 meta-evolution (196 genomes
evaluated/fold) + top-5 fresh-seed champion selection on 5 validation
elements, then evaluated the shrinkage path (weights linear, radii
geometric) on the held element only, seeds 300–311. LOEO mean hit rate
@200 by λ: 0→10.15%, **0.125→10.45%**, 0.25→9.99%, 0.375→10.25%,
0.5→9.89%, 0.625→9.74%, 0.75→9.71%, 1.0→9.19%. Full tuning (λ=1) loses
−0.97 pp out-of-element — clean confirmation of Stage 8 element
overfitting; the curve peaks at small λ but non-monotonically and the
λ*=0.125 gain CI includes 0. Per-element: gains at λ=0.125 in 4/6 held
elements (GP1BA +0.50, UC88 +0.38, LDLR.2 +0.50, PKLR-48h +0.58 pp),
flat ZRSh-13h2, negative TERT-GAa (−0.17); large-λ losses driven by
TERT-GAa (−3.54 pp at λ=1) and PKLR-48h (−3.25). Fold champions were far
from original (normalised distance 0.45–0.90) and mutually inconsistent
(e.g. w_nov 0.53–0.97, r_red at/near lower bound in 4/6) — no stable
tuned direction exists on 5–6 elements.
Final shrunk genome = λ*=0.125 toward Stage 8 champion: sharp .387,
w_inh .464, r_inh 13.8, w_nov .416, r_nov 52.2, w_red .434, r_red 8.60
(normalised distance from original 0.079 vs tuned 0.527).
Audit gaps: shrunk fresh-validation path value 10.31% (λ=0.125 on all 6
validation elements, fresh seeds; original 9.69%, full tuned 10.97%) →
LOEO gain +0.30 pp → sealed test −0.03 pp vs original. Each honesty
layer shrank the apparent gain; the last layer erased it.
**Verdict: λ selection showed no reliable gain (CI includes 0, sealed
G1 fail). Stop genome tuning on this validation set** — credible tuning
needs more validation elements (new saturation dataset), not more seeds,
λ grids, or shrinkage variants on the same 6 elements.

## Thompson consolidation
Fast-early (fast_combo2) then freeze incumbent Thompson win-probability
allocation at query 200; verified ledger prefix ≤200 identical to fast in
all 138 campaigns. Mean frozen allocation [O1 .205, O2 .246, O3 .248,
O4 .158, O5 .142] — still 30% on weak O4+O5, because at query 200 the
fast posterior is genuinely diffuse. Mechanism worked as designed
mid-campaign (O4+O5 share 201–500: consolidate 30.0% vs fast 33.6%;
incremental hit rate 5.90% vs 5.70%) but freezing also forfeits late
learning (501–1000 incremental 4.80% vs original Thompson 5.03%, whose
O1 share keeps falling 40.7%→35.3%→33.4% as O2 grows). Validation audit
agreed beforehand: consolidate @500 6.950% vs fast 6.954% vs original
7.063% on validation fresh seeds. Speed/consolidation tradeoff is real
but the optimum on this arena is simply the original slower Thompson;
neither reaches v2 parity at any checkpoint.

## Interpretation / terminology
Shrunk genome = meta-learned acquisition, not RSI; Thompson arms =
operator-bandit RSI mechanism, still not "powerful RSI" by preregistered
definition (never beats v2_original, +1 pp vs Greedy-P not met).
Stage 9 closes two Stage 8 threads with measured answers: (1) shrinkage
+ element-level CV prevents tuning damage but cannot extract a gain that
isn't there — validation-element count is the binding constraint;
(2) freezing allocation repairs fast Thompson's mid-campaign waste but
loses to continued slow learning late. Manuscript implication: add as
robustness/negative results — genome transfer > re-tuning even with
shrinkage+LOEO; bandit speed/consolidation/slow-learning ordering
measured at three checkpoints.

## Verification / notes
Independent ledger recomputation: 828 campaigns, duplicates 0, budgets
exact min(1000,universe), max checkpoint hit-rate diff 0.0, generation
yield 99.74%, initial revealed sets identical across arms in 100% of
element×seed×order cells, consolidate≡fast prefix (27,600 rows)
identical. λ*/shrunk genome frozen to results/lambda_selection.json and
results/frozen_configs.json before test. LOEO run was interrupted twice
by process kills and resumed deterministically from per-fold fitness
caches (results/loeo_cache_*.json); completed folds/checkpoints were
reused unchanged, no results altered.

## Next ranked
1. Stop genome tuning + Thompson speed tweaks on this arena/validation
   set (Stage 8+9 evidence); original v2 genome is the arm to beat.
2. More validation elements via a new saturation dataset if tuning is
   ever to be credible; otherwise manuscript integration of Stages 6–9.
3. Explain-back before submission claims.
