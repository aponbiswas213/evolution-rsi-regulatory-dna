# Stage 6 Design — Saturation-Mutagenesis Arena

Date: 2026-12-20. Input: Stage 5 report (exact-match yield 0.13% failed
≥1% entry gate; Greedy-P strongest baseline; gated ladder agreed by
ChatGPT + DeepSeek critiques).

## Dataset
Kircher et al. 2019, Nat Commun 10:3583, DOI 10.1038/s41467-019-11526-w.
Saturation mutagenesis MPRA of 20 disease-associated promoters/enhancers,
>30,000 single substitutions/deletions. Processed table via MPRA-MNIST
Zenodo record 17453603 (CC-BY-4.0), file Kircher_GRCh38_ALL.tsv,
MD5 eacbb118660a3bd39575d88b1a03f7a7 verified against MPRA-MNIST info.py.
44,647 rows; 29 element×cell units; SNVs only used (deletions excluded).
Coverage audit (pre-design): ~99.8% of all possible single substitutions
(3×span) per element are measured — generated single mutants therefore
have real labels, solving Stage 5's exact-match problem by construction.
Parent sequence assembled from Ref column (contiguous positions, 0 gaps
except TCF7L2 1 gap); genomic coordinates not used (coordinate/assembly
offset mismatch found and disclosed; Ref assembly is self-contained).
Specificity multi-cell: not available (each element mostly one cell;
TERT replicates across lines noted as reporting-only). Objective instead:
activating mutants, Value (log2 effect vs WT) ≥ 0.30. Pooled prevalence
4.8%, median element 3.0%.

## Arena
Campaign = one element×cell unit, budget 200 queries. Prior = all SNVs
from other base elements (replicates/flips/timepoints of same base
excluded: LDLR, SORT1, PKLR, TERT, ZRSh groups). Initial 20 random
measured mutants revealed, matched across arms per seed; then 18 batches
of 10. Surrogate refit each batch on prior + revealed (revealed ×20
weight): ridge on ref/alt one-hot, ±7bp 3-mer delta counts, GC window,
relative position. Sigma = prior residual SD. All arms share surrogate,
prior, initial set, budget. Pool arms rank measured mutants; generation
arms propose (position, alt) single mutants of the parent — unmeasured
proposals (~0.2%) waste the query, no invented fitness.

## Arms
random_pool (control), greedy (max predicted Value), Greedy-P
(max P(Value≥0.30)), v2_genome (pool; Stage-6 adaptation of RSI v2
champion weights: sigma_scale 0.40 sharpening, inheritance 0.47,
novelty 0.38, redundancy 0.41 sequential batch penalty),
generation_fixed (operator mix 0.60/0.20/0.10/0.05/0.05),
generation_best_fixed (mix selected on validation elements only),
rsi_thompson (Thompson bandit over 5 operators, incumbent protection),
random_mutation (generation control).
Operators: O1 surrogate-top generation, O2 hotspot ±15bp of revealed
hits, O3 other alts at top revealed positions, O4 unexplored-window
surrogate-top, O5 random single mutant.

## Validation / test split
Validation (pilot + best-mix selection), stratified by hit prevalence
(indices 2,7,12,17,22,27 of prevalence-sorted 29): ZRSh-13h2, GP1BA,
UC88, LDLR.2, TERT-GAa, PKLR-48h. Test: remaining 23 units, sealed
until pilot gates pass. Seeds: pilot 3, full 6.
