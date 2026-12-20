# Stage 6 Report — Saturation-Mutagenesis Arena

**Date:** 2026-12-20 · Preregistered before pilot; pilot gates passed;
full sealed run 23 test elements × 6 seeds × 200 queries × 8 arms
(1,104 campaigns, 220,800 ledger rows). Nothing published.

## Simple conclusion first

**In an arena where generated mutants truly have real labels, RSI
finally beats Greedy-P — but the v2 genome's local-search terms beat
RSI.** Hit rate (Value ≥0.30 log2, activating mutants, Kircher 2019
saturation MPRA):

| Arm | Hit rate % mean±SD | Mean Value | Best |
|---|---|---|---|
| **v2_genome (pool)** | **8.19±7.96** | −0.018 | 1.05 |
| generation_best_fixed [0,.5,.3,.1,.1] | 7.75±7.63 | −0.009 | 1.02 |
| **RSI Thompson (5 operators)** | **7.42±7.27** | −0.008 | 0.97 |
| generation_fixed | 7.07±6.72 | −0.012 | 0.97 |
| Greedy-P | 6.70±6.61 | −0.012 | 0.94 |
| greedy | 6.70±6.61 | −0.012 | 0.94 |
| random_mutation | 4.94±4.41 | −0.058 | 1.04 |
| random_pool | 4.82±4.17 | −0.060 | 1.02 |

Paired (138 campaigns, bootstrap CI):
- **G1 RSI − Greedy-P +0.721 pp, CI [+0.464,+0.982], 14/23 elements: PASS**
  (first RSI > Greedy-P result in the project; +1 pp practical bar not met)
- G2 RSI − v2_genome **−0.761 pp, CI [−1.159,−0.341]: FAIL**
- G3 RSI − best_fixed **−0.330 pp, CI [−0.627,−0.029]: FAIL**
- Context: v2 − Greedy-P +1.482 pp CI [1.000,1.993]; best_fixed −
  Greedy-P +1.051 pp. Local exploitation is the real signal.

## Entry-gate pilot (validation 6 elements, 3 seeds)
Yield **99.63%** generated proposals measured (gate ≥1%: PASS, vs
Stage 5's 0.13%). Greedy-P 6.78% > random_pool 5.61% (P2 PASS).
Duplicates 0, credit = generated mutant's own label (P3 PASS).
Best fixed mix from 8-grid: **[0, 0.5, 0.3, 0.1, 0.1]** (8.56% pilot) —
zero surrogate-top generation; hotspot + position-exploit dominate.
Memorization audit: 63.6% of generated mutants within 10 bp of an
initial revealed mutant — neighbourhood-by-design, disclosed; credit
is the mutant's own measured label, not retrieval.

## Why RSI lost to v2/best-fixed
Operator hit rates (RSI campaigns): O3 position-exploit 13.6%,
O2 hotspot 10.3%, O1 surrogate-top 5.2%, O5 random 4.1%, O4 window
3.6%. But Thompson allocation spent mean 73/180 queries on O1 vs
41 O2 / 33 O3 — incumbent protection (prior strength 20, O1-heavy
initial mix) adapted too slowly at budget 200; bandit learning tax.
v2 genome gets the same local signal without allocation tax:
inheritance (near revealed hits) + novelty + redundancy terms applied
to every pool pick. Generation itself is not the advantage — local
structure exploitation is, and pool form captures it best here.
Surrogate (leave-element-out ridge, sigma ~0.36) cannot predict
element-specific hotspots; revealed labels reveal them.

## Data / verification
Kircher et al. 2019 Nat Commun, DOI 10.1038/s41467-019-11526-w;
processed table MPRA-MNIST Zenodo 17453603 CC-BY-4.0, MD5 verified
eacbb118660a3bd39575d88b1a03f7a7. SNVs only; ~99.8% of all single
substitutions measured per element; parent assembled from Ref column
(coordinates unused, offset mismatch disclosed in design). Prior
excludes same base element (replicates/flips/timepoints). Specificity
multi-cell unavailable in this dataset — objective is activation, not
specificity (Stage 5 specificity result stands separately).
Independent ledger recomputation: budgets exact, duplicates 0, max
hit diff 0, generation yield 99.65% full run.

## Terminology / manuscript implication
Operator-bandit acquisition adaptation beats Greedy-P in saturation
arena, loses to meta-learned v2 genome and best fixed local mix.
Not powerful RSI (G2/G3/practical bar failed). Manuscript story gains
its first positive rung: arena matters — where local structure exists
and labels are real for generated mutants, adaptive/local policies
beat global greedy-P by ~0.7–1.5 pp; allocation-bandit RSI is the
wrong mechanism, inheritance-weighted acquisition is better.

## Next ranked
1. v2-genome + operator hybrid: inheritance terms inside generation
   operators; remove bandit tax (deterministic local allocation).
2. Budget scaling: does Thompson catch up at 500–1000 queries?
   (allocation tax amortises; preregister.)
3. Double-mutant generation from revealed single hits — no labels in
   Kircher; needs dataset with measured doubles or wet-lab, do not
   invent fitness.
4. Explain-back checkpoint before submission claims.
