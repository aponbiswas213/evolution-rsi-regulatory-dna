# Stage 8 Report — Genome Tuning (validation only) + Faster Thompson

**Date:** 2026-12-20 · Preregistered (PREREGISTRATION_STAGE8.md) before any
Stage 8 run. Tuning/selection on 6 validation elements only; sealed test
23 elements × 6 seeds × 6 arms = 828 campaigns, 771,552 ledger rows.
Nothing published.

## Simple conclusion first

**Both pushes failed their main gates. Tuning the genome on validation
elements overfit them: +1.28 pp over original on fresh validation seeds,
−0.18 pp on sealed test. Faster Thompson adapts visibly faster and edges
original Thompson @200 (+0.10 pp, CI includes 0), but then falls behind
by 500–1000 queries and never reaches v2 parity. The original v2 genome
remains the strongest arm.**

Sealed-test hit rate % (Value≥0.30); @200 all 23 elements,
@500/@1000 scaling subset (15 elements, universe ≥1000):

| Arm | @200 | @500 | @1000 | incr 201–500 | incr 501–1000 |
|---|---|---|---|---|---|
| **v2_original** | **8.45±8.49** | **7.28** | **6.04** | 6.39 | 4.81 |
| v2_tuned | 8.27±8.30 | 7.13 | 5.97 | 6.24 | 4.81 |
| best_fixed | 7.61±7.59 | 6.62 | 5.72 | 5.99 | 4.83 |
| thompson_fast (fast_combo2) | 7.32±7.17 | 6.28 | 5.57 | 5.70 | 4.86 |
| thompson_original | 7.21±7.16 | 6.44 | 5.73 | 6.12 | 5.03 |
| Greedy-P | 6.63±6.63 | 6.10 | 5.57 | 5.87 | 5.04 |

Paired @200 (138 units, bootstrap CI) and gates:
- **G1 tuned − original −0.178 pp CI [−0.598,+0.225], 10/23 elements: FAIL.**
- **G2 tuned − Greedy-P +1.641 pp CI [+0.993,+2.326]: PASS incl. +1 pp
  practical bar** — but original does better still (+1.819 [1.217,2.478]),
  so tuning added nothing.
- **G3 fast − original Thompson +0.101 pp CI [−0.116,+0.315], 11/23:
  point PASS, CI includes 0 — weak.** By @500 fast trails original
  −0.156 CI [−0.307,−0.009] and @1000 −0.160 [−0.253,−0.073] (scaling).
- **G4 parity-earlier: FAIL.** Fast−v2 (scaling) −1.46 @200 → −1.00 @500
  → −0.47 @1000; original−v2 −1.70 → −0.84 → −0.31. Neither reaches the
  −0.25 pp parity band at any checkpoint in Stage 8 (different inits from
  Stage 7 — crc32 seeding — so absolute gaps differ from Stage 7; within
  Stage 8, fast starts closer but converges slower).
- Context: tuned − best_fixed +0.663 [0.188,1.152] @200; fast − Greedy-P
  +0.688 [0.373,1.014] (+1 pp bar not met); fast − v2_tuned −0.953.

## Genome tuning and overfitting audit
Meta-evolution (pop 20 × 12 gens, 196 distinct genomes, fitness = hit
rate @200 on 6 validation elements × 6 tuning seeds): best tuning fitness
11.64% vs original 10.38%. Top-5 re-evaluated on fresh validation seeds;
champion (top4) fresh 10.97% vs original fresh 9.69% — apparent +1.28 pp.
Champion genome: sharp .298, w_inh .422, r_inh 7.7, w_nov .669, r_nov 71,
w_red .598, r_red 3.0 (original: .40/.47/15/.38/50/.41/10) — tighter
inheritance radius, much stronger novelty, stronger/sharper redundancy.
Sealed test reversed it: tuned 8.27% vs original 8.45%.
Audit gaps @200: tuned tuning→fresh −0.52 pp, fresh→test −2.70 pp;
original (no selection) tuning→fresh −0.69 pp, fresh→test −1.24 pp.
Validation elements are simply easier (original 9.69% fresh-val vs 8.45%
test), and the tuned advantage was element-specific: selection over
196 genomes on 6 elements fitted those elements' hotspot geometry
(r_red hit the lower bound 3.0 in 4/5 finalists). Fresh-seed selection
guarded seed noise, not element overfitting — only more validation
elements or shrinkage toward the original genome can guard that.
Note validation elements were reused from Stage 6 pilot (disclosed).

## Faster Thompson
8 preregistered variants screened on validation (tuning seeds @200):
fast_prior5 8.50%, fast_combo 8.39%, fast_combo2 8.36%, original 8.13%,
fast_value alone worst 7.64%. Fresh-seed selection among top-3 fast:
fast_combo2 8.31% (strength 2, mix0 [.34,.22,.22,.11,.11], value-shaped
reward, discount γ=.90/batch) vs original fresh 8.22%.
Mechanism check: fast Thompson does adapt faster — O1 share 20.0% in
queries 21–200 vs original 40.7%; O3 28.0% vs 19.8%. But discounting +
value reward keep it exploring weak operators late (O4+O5 = 34.8% in
501–1000 vs original 19.8%), so incremental hit rate 201–500 is worse
(5.70% vs 6.12%) and it ends below original. Faster adaptation bought
early parity-ish behaviour at the cost of consolidation. Audit: fast
screen→fresh −0.05 pp, fresh→test −1.00 pp; original screen 8.13 →
fresh 8.22 (+0.09 pp) → test 7.21 (fresh→test −1.01 pp) — Thompson selection itself
did not overfit; the config is just not better beyond @200.

## Interpretation / terminology
Original v2 genome (meta-learned in RSI v2 on a different arena) is
robust; re-tuning it on 6 elements destroys generalisation — a clean
demonstration that validation-element count, not seed count, is the
binding constraint. Thompson RSI still beats Greedy-P @200 (+0.59–0.69 pp)
but allocation learning, fast or slow, does not reach score-embedded
local structure (v2). Not powerful RSI by preregistered definition.
Manuscript implication: add as negative robustness result — genome
transfer > genome re-tuning on few elements; bandit speed/consolidation
tradeoff measured.

## Verification / notes
Independent ledger recomputation: 828 campaigns, duplicates 0, budgets
exact min(1000,universe), max checkpoint hit-rate diff 0.0, generation
yield 99.74%, initial revealed sets identical across arms in 100% of
element×seed×order cells. Champion configs frozen to
results/frozen_configs.json before test. @200 absolutes differ from
Stage 7 (v2 8.45 vs 8.16, Greedy-P 6.63 vs 6.61) due to crc32 seeding
fix disclosed in preregistration; all Stage 8 comparisons paired within
identical inits.

## Next ranked
1. Shrinkage tuning: penalise distance from original genome / tune only
   1–2 terms (r_inh, w_nov) with element-level cross-validation
   (leave-one-validation-element-out) before any sealed re-test.
2. Thompson consolidation schedule: fast early (weak prior) → freeze/
   strengthen prior after 200 queries; preregister vs original @500.
3. More validation elements (split test set is not allowed post-hoc;
   new saturation dataset) if tuning is to be credible.
4. Explain-back before submission claims.
