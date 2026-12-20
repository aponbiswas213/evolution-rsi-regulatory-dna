# Stage 4 Report — Gosai Human Cell-Type Transfer

**Date:** 2026-12-20 · **Preregistration:** `PREREGISTRATION_STAGE4.md`
(written before the campaign; one implementation-only amendment, below) ·
**Status:** full preregistered run completed (10 seeds × 10,000
queries/phase, 5,479 s wall in the final checkpointed run);
**preregistered success criterion NOT met — partial/null, with one
genuinely new wrinkle.** Nothing published or submitted. No novelty or
"ideal model" claim. Manuscript not edited; amendment proposed separately
in `manuscript/STAGE4_AMENDMENT.md` for Apon's decision.

## Simple conclusion first
Human cell-type transfer works, and for the first time RSI nominally beat
greedy in one transfer context — but the preregistered criterion required
beating both controls in **both** transfer cell types, and it failed.

Transfer in-band hit rate @10,000 queries (band log2FC [1.10, 1.20],
mean ± SD, 10 seeds, real revealed labels):

| Arm | Within HepG2 | Transfer K562 | Transfer SK-N-SH |
|---|---|---|---|
| Random | 1.42% ± 0.16% | 1.45% ± 0.13% | 1.59% ± 0.09% |
| Greedy | **3.23% ± 0.07%** | **2.99% ± 0.08%** | 3.32% ± 0.08% |
| Evolution (fixed) | 3.13% ± 0.09% | 2.80% ± 0.07% | 3.29% ± 0.07% |
| Full RSI | 3.18% ± 0.07% | 2.80% ± 0.08% | **3.35% ± 0.06%** |

- **K562:** RSI tied fixed evolution (paired RSI−evolution **+0.004 pp**,
  SD 0.108, 5/10 seeds positive) and trailed greedy in every seed
  (RSI−greedy **−0.188 pp**, SD 0.114, 0/10 positive).
- **SK-N-SH:** RSI edged both controls (RSI−greedy **+0.024 pp**, SD
  0.059, 6/10; RSI−evolution **+0.058 pp**, SD 0.071, 8/10). These are
  small margins — of the same order as seed noise — not a decisive win.
- **Criterion (beat both controls in each transfer cell): FAILED.**
  Reported as partial/null exactly as preregistered; the SK-N-SH edge
  does not rescue it.
- Guided search beat random ~2.0–2.2× in every phase (prevalence-
  normalised lift: within HepG2 2.17–2.24, K562 1.95–2.09, SK-N-SH
  2.05–2.08). Transfer cost little: lift ratios vs within-HepG2 were
  ~0.90–0.93 (K562) and ~0.93–0.95 (SK-N-SH) for guided arms — a small
  real transfer penalty, unlike yeast where there was none, consistent
  with lower cross-cell label correlation (Spearman 0.61–0.74) than
  cross-medium.

Does human transfer change the manuscript story? **It extends it, it does
not overturn it.** The headline — bounded RSI does not reliably beat
greedy at equal budget; validation noise binds — survives in human data.
The new nuance: with the strict Stage 2 adoption rule restored, RSI was
never worse than fixed evolution in transfer (tie in K562, edge in
SK-N-SH, edge within HepG2 +0.043 pp, 8/10), whereas Stage 3's loose rule
made it worse than both. Strict rollback protects; it does not create
advantage over greedy where greedy's surrogate prior transfers well
(K562), and any advantage where it appears (SK-N-SH) is within noise.

## Data verification
Gosai et al., *Nature* 2024, DOI 10.1038/s41586-024-08070-z; Zenodo record
10698013 (now redirects to version record 10698014), file
`DATA-Table_S2__MPRA_dataset.txt`. Direct Zenodo download returned HTTP
403 ("unusual traffic"); the identical file was obtained from the Tewhey
lab public bucket linked in the authors' boda2 README
(`gs://tewhey-public-data/CODA_resources/Table_S2__MPRA_dataset.txt`).
**MD5 `a1b36bb5e270b6414e74f2a83ea47e5d` matches the Zenodo record
exactly** (280,155,334 bytes). Licence **not displayed** in the fetched
Zenodo record text — flagged; article is CC BY 4.0, dataset licence
unconfirmed, research use with citation, no redistribution.
Table: 798,064 rows, all unique sequences, mostly 200 nt, log2FC labels
for K562/HepG2/SK-N-SH, no missing labels, no integer quantisation, no
ceiling. (Paper cites 776,474 Malinois training sequences; table has
798,064 oligo records — processing definitions differ, disclosed.)
Development cell HepG2: lowest median label SE (0.152 vs K562 0.191,
SK-N-SH 0.214). Band [1.10, 1.20] from HepG2 distribution only
(percentiles 81.9–83.5, full-table prevalence 1.59%, analogous to the
yeast band's 1.57%).

## Pools and leakage handling (paired structure)
Each sequence in exactly one pool; whole locus-overlap clusters
(chromosome + ID position, merged when <200 bp apart; 308,714 clusters)
assigned together, so ref/alt pairs (~1 bp apart, the majority of rows)
and overlapping tiles never straddle pools. Pools: hepg2_dev 60,006 /
hepg2_val 19,995 / hepg2_eval 59,999 / k562_campaign 60,004 /
sknsh_campaign 60,003 / test 19,999; 518,032 rows unused. Segment-
collider guard removed 6/4/9/3/4 sequences from val/eval/K562/SK-N-SH/
test sharing an exact position-matched third with dev. Band prevalence
in the phase-relevant cell: dev HepG2 1.55%, eval HepG2 1.44%, K562
campaign 1.43%, SK-N-SH campaign 1.61% (random-arm rates 1.42/1.45/1.59%
match prevalence — sanity check passes).
No K562/SK-N-SH label was used in development or RSI adoption; policy and
Phase-D HepG2 prior frozen for W/T-K562/T-SKNSH; target labels revealed
only by querying inside that transfer campaign (equal all arms); test
pool used only for final Spearman reporting.
**Independent leakage audit** (`code/verify_stage4.py`,
`results/verification_stage4.json`): exact and canonical
reverse-complement sequence overlap between every pair of pools = **0**;
dev-third colliders remaining = **0** in every pool. Residual homology:
~1.5% of each transfer pool's unique 31-mers also occur in dev (repeats/
homology below the guard threshold) — disclosed as a limitation, not
zero.

## Setup (as preregistered)
Phases per guided arm/seed: D HepG2 development (RSI adapts) → W HepG2
frozen eval → T-K562 → T-SKNSH, 10,000 queries each, batch 500, 200-
sequence seed set, 10 matched seeds (1000–1009). Random: W/T phases, no
prior. Surrogate: Stage 3 model (5+6-mer counts + position-binned 5-mers,
λ-ensemble {0.03, 0.1, 0.3}) adapted to 200 nt. Proposer identical to
Stages 2–3 (operator mixture, credit assignment, 8 distinct candidates/
round). **Adoption: strict Stage 2 rule restored** (2,000 queries × 3
seeds on hepg2_val; adopt only if mean margin > between-seed SD of
current), because Stage 3's looser rule produced winner's-curse harm.
Smoke run passed first (validation path exercised: 1 adopted, 1 rollback
in 2 rounds; smoke is not evidence). Duplicate queries: 0. All 150
campaigns exactly 10,000 queries (verified from raw log).

Implementation amendment (disclosed in preregistration before any guided
result): 2 workers instead of 4 (memory thrashing), ridge CG tolerance
1e-8 instead of 1e-12 (same model; prediction difference <0.0007 log2FC
on a 15k-train check). A runtime restart later lost 17 in-memory tasks;
per-task checkpointing was added and the run repeated identically —
recomputed seed-1000 rates matched the pre-restart log exactly, a
determinism check. Final run 5,479 s.

## Results in detail (mean ± SD, 10 seeds)
Development D (HepG2): greedy 3.09% ± 0.11%, evolution 3.08% ± 0.11%,
RSI 3.09% ± 0.09% — indistinguishable while adapting.
Within HepG2 W: greedy 3.23%, RSI 3.18%, evolution 3.13%, random 1.42%;
paired RSI−greedy −0.057 pp (2/10), RSI−evolution +0.043 pp (8/10).
Secondary metrics agree in direction: mean |label−1.15| transfer K562
greedy 0.972 / evolution 0.963 / RSI 0.965 / random 1.124; SK-N-SH
greedy 0.884 / evolution 0.880 / RSI 0.878 / random 1.153. Queries to
100 in-band: K562 greedy 3,330, RSI 3,360, evolution 3,400, random
6,838; SK-N-SH RSI 2,951, greedy 2,940, evolution 3,068, random 6,431.
Early checkpoints show evolution/RSI ahead at 500–2,000 queries in K562
(2.68/2.28% vs greedy 2.18% at 500; 2.89/2.94% vs 2.64% at 2,000) before
greedy overtakes by 10,000 — inheritance helps early, pure closeness
ranking wins late, as in yeast. (Descriptive; primary metric is @10k.)

**Surrogate Spearman (predictions vs real, test pool, reporting only):**
prior-only (Phase-D HepG2 labels): HepG2 0.462–0.464, K562 0.347–0.348,
SK-N-SH 0.391–0.396 across guided arms. Post-campaign: HepG2 ~0.483,
K562 ~0.41, SK-N-SH ~0.46–0.47; random arm learning each cell directly
reached 0.492/0.430/0.535 — the HepG2 prior helps early guidance but
direct target-cell learning still wins at this budget, as in Stage 3.
Absolute Spearman is far below yeast (0.74) and below Malinois-class CNNs;
this linear k-mer surrogate is the absolute-performance bottleneck in
human sequence, disclosed.

**RSI proposer/validation:** 40 rounds, 320 distinct candidates,
**5 adopted** (Stage 2 strict rule: 3/40; Stage 3 loose: 23/40). Mean
best-candidate margin +0.126 pp vs mean validation SD 0.231 pp — most
rounds correctly rolled back. Five seeds ended with an adopted policy,
five with the default. Adopted weights were heterogeneous (inherit
0.45–0.79, greedy 0.07–0.25, explore 0.12–0.32, diverse usually shrank
to 0.02–0.10) — no consistent direction, consistent with margins being
mostly noise even when they pass the strict bar.

**Band sensitivity (reporting-only, exploratory; selection was optimised
for the preregistered band, criterion unchanged):** recomputing hit rates
from revealed labels under shifted/wider/narrower bands, ordering is
stable: greedy ≥ RSI ≈ evolution in K562 under every band except
[1.00, 1.10] (RSI 3.06% vs greedy 2.99%); SK-N-SH RSI ≥ greedy under the
preregistered and wider bands, tied narrower, behind shifted. No band
choice makes RSI beat greedy in both cells. Full table in
`results/verification_stage4.json`.

**Independent verification:** `code/verify_stage4.py` recomputed every
headline number from the raw query log (max abs difference vs metrics
JSON = 0.0), checked 40,650 sampled log labels against pool cache
(0 mismatches), rechecked the adoption rule on all 40 rounds (all
consistent), and audited pool overlaps (all zero). Figure:
`results/stage4_figure.png`.

## Failure cases and limitations
1. **Criterion failed.** RSI did not beat greedy in K562 (0/10 seeds);
   its SK-N-SH edge (+0.024 pp) is within seed noise. Four stages, two
   species, three transfer contexts: no reliable RSI advantage over
   greedy at equal budget.
2. Pool-constrained evolution, not literal mutation/recombination
   (unchanged). Linear k-mer surrogate, Spearman ~0.46 HepG2 — a CNN
   (Malinois-class) would raise absolute performance and, per Stage 3,
   likely strengthen greedy further; untested here.
3. Residual homology: ~1.5% shared 31-mers between dev and transfer
   pools; locus clustering + segment guard cannot remove repeat-mediated
   similarity in human genomic sequence.
4. Band width (0.10) is below median label SE (0.15–0.21); in-band hits
   partly reflect measurement noise. Continuous metrics agreed in
   direction; sensitivity analysis shows ordering is not a band artifact.
5. Transformed cell lines, episomal MPRA, retrospective only — nothing
   here shows a designed enhancer works in cells or gene therapy.
   Specificity objective (high target / low off-target) not tested;
   this was activity-band transfer, as preregistered.
6. Validation labels are extra HepG2 measurement beyond campaign budgets
   (disclosed); validation seeds fixed across rounds (correlated
   decisions, as Stage 2). Reverse development directions (K562- or
   SK-N-SH-developed) not run. Dataset licence unconfirmed (flagged).
7. Compute cost is itself a finding: ~5,479 s wall for the final run
   under a shared CPU cap, plus a lost 17-task attempt; RSI validation
   machinery adds substantial compute for no reliable gain.

## What this teaches / next decision for Apon
Strict rollback is protective (RSI ≥ fixed evolution in both transfer
cells, unlike Stage 3), but protection is not advantage: greedy remains
the bar RSI cannot clear reliably, in yeast or human, medium or cell-type
transfer. The manuscript's negative-result story is now stronger and
broader — two species, preregistered throughout — with SK-N-SH as an
honest small contrary datapoint, not a rescue. Options:
(a) **accept the amendment** (`manuscript/STAGE4_AMENDMENT.md`) into the
manuscript package and proceed to explain-back + submission checklist;
(b) **specificity objective** (target-high/off-target-low) — the one
regime where exploration/diversity might plausibly matter and the
gene-therapy-relevant trait, untested so far;
(c) **proposer/validation rethink** (shrinkage adoption, different policy
space) before any more transfer stages.
Recommendation: (a) first while results are fresh; (b) only if Apon wants
one more scientific question, preregistered as its own stage.
Explain-back checkpoint remains open (22 previous + 4 below).

## Apon explain-back questions (22 previous still open; added)
23. Why did the same sequence measured in three cell types force
    locus-cluster pool splitting? What would ref/alt pairs leak?
24. RSI beat greedy in SK-N-SH but lost in K562 — why is the criterion
    still failed, and why is +0.024 pp not yet a discovery?
25. Strict adoption adopted 5/40, loose adopted 23/40 and hurt — what
    does rollback protect against, and what can it never create?
26. Prior-only Spearman was 0.35–0.40 in transfer cells but guided
    search still doubled random — how can a weak predictor still guide?

## Files
`PREREGISTRATION_STAGE4.md`, `code/stage4.py`, `code/analyse_stage4.py`,
`code/verify_stage4.py`, `results/summary_stage4_full.json`,
`results/verification_stage4.json`, `results/stage4_figure.png`,
`results/metrics_stage4_full.json`, `results/policy_log_stage4_full.json`,
`results/query_log_stage4_full.csv`,
`results/inband_curves_stage4_full.npz`,
`results/stage4_split_manifest.json`,
`results/stage4_full_checkpoints/` (per-task checkpoints),
`manuscript/STAGE4_AMENDMENT.md` (proposed, not applied).
Data: `data/gosai/Table_S2__MPRA_dataset.txt` (MD5-verified, not
redistributed), `data/gosai/pools_stage4.npz`.
