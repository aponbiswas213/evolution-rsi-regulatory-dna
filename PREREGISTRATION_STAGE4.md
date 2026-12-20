# Stage 4 Preregistration — Gosai Human Cell-Type Transfer

**Written:** 2026-12-20, before any Stage 4 campaign was run. Only marginal
label distributions, sequence/locus structure, and file integrity were
inspected to design this stage (documented below); no arm outcomes were seen.
Apon chose "Gosai human transfer next" on 2026-12-20, after the Stages 1–3
manuscript package. The 22-question explain-back checkpoint remains open;
Apon chose to run Stage 4 without delaying for it. Nothing will be published
or submitted; the manuscript will not be silently edited (any amendment is
proposed in the Stage 4 report for Apon's decision).

## 1. Question
Stages 1–3 (yeast) found: guided search beats random ~2–3.2× and transfers
across media with no prevalence-normalised penalty, but bounded RSI of the
evolutionary search policy never beat greedy active learning at equal budget,
and looser validation adoption (Stage 3, 23/40) hurt via winner's curse.
**Does human cell-type transfer change that story?** Specifically: a policy
and surrogate prior developed in one human cell type (HepG2), frozen, then
tested in two other cell types (K562, SK-N-SH) on sequences never seen in
development — does RSI beat greedy and fixed evolution there?

## 2. Data and verification
Gosai et al., *Nature* 2024, "Machine-guided design of cell-type-targeting
cis-regulatory elements", DOI 10.1038/s41586-024-08070-z. Data: Zenodo
record 10698013 (https://zenodo.org/records/10698013; the record now
redirects to version record 10698014). File used, only this one:
`DATA-Table_S2__MPRA_dataset.txt` (280.2 MB, record MD5
`a1b36bb5e270b6414e74f2a83ea47e5d`).

Download note (2026-12-20): direct Zenodo download/API returned HTTP 403
("unusual traffic from your network"). The identical file was obtained from
the Tewhey lab public bucket linked in the authors' boda2 README
(`gs://tewhey-public-data/CODA_resources/Table_S2__MPRA_dataset.txt`, via
https://storage.googleapis.com/tewhey-public-data/CODA_resources/Table_S2__MPRA_dataset.txt).
**MD5 of the downloaded file matches the Zenodo record exactly**
(`a1b36bb5e270b6414e74f2a83ea47e5d`, 280,155,334 bytes), so provenance is
verified despite the mirror route. Stored locally at
`data/gosai/Table_S2__MPRA_dataset.txt`; not redistributed.

Licence: **not displayed in the fetched Zenodo record text** (checked
2026-12-20, as in Stage 0 inventory). The article is CC BY 4.0; dataset
licence remains unconfirmed and is flagged, not hidden. Use here is
non-commercial research with citation; no redistribution.

Table audit (marginals/structure only, before any campaign):
- 798,064 rows; 798,064 unique sequences; 1 canonical exact/reverse-complement
  duplicate pair. (Paper text cites 776,474 sequences for Malinois training;
  the public table has 798,064 oligo records — definitions differ by
  processing, as flagged in `DATA_INVENTORY.md`. We use table rows after the
  guards in §4 and report exact pool counts.)
- Sequence length mostly 200 nt (763,684), rest 190–199 nt; all ACGT.
- Labels: log2FC activity per cell type, no missing values.
  HepG2 mean 0.476, SD 1.067, median 0.201; K562 mean 0.512, SD 1.198;
  SK-N-SH mean 0.427, SD 1.188. No integer quantisation (continuous labels;
  fraction exact-integer ≈ 0), no hard ceiling like DREAM yeast — the
  Stage 1 saturation trap does not apply, but a narrow band is still used
  for comparability and precision demand.
- Label standard errors: median HepG2 0.152, K562 0.191, SK-N-SH 0.214
  (log2FC units). Measurement noise is comparable to band width (§3) —
  disclosed; continuous secondary metric reported alongside.
- Cross-cell label correlation (all rows): Spearman HepG2–K562 0.682,
  HepG2–SK-N-SH 0.735, K562–SK-N-SH 0.612. Transfer is plausible but far
  from identity — a real test, not a formality.
- Paired structure: most rows are reference/alternate allele pairs at the
  same locus (375,737 unique ID loci; 347,334 loci with exactly 2 rows,
  differing by ~1 bp). Same sequence is measured in all three cell types.
  **This is the central leakage risk and drives §4.**
- `data_project`: GTEx 445,580 / UKBB 338,398 / CRE 14,086 rows. All are
  genomic-context oligos in this table (IDs carry chr:position); no
  model-designed synthetic sequences are knowingly included. CRE rows are
  kept (they are measured rows like the rest) and their pool distribution
  will be reported.

## 3. Development cell type, objective, and band
**Development cell type: HepG2** (hepatocyte). Justification, from the
audit above: lowest median label SE (0.152 vs 0.191/0.214), smallest label
SD, and strong correlation to both transfer cells — the cleanest
development context, so a transfer failure cannot be blamed on noisy
development labels. Transfer cells: **K562** (erythroid) and **SK-N-SH**
(neuroblastoma), tested separately.

**Objective:** narrow-band target-seeking, analogous to Stages 1b–3.
Band defined **from the HepG2 (development) distribution only**, by the
same rule as yeast: ~82nd percentile, ~1.5% prevalence.
**Band: HepG2 log2FC in [1.10, 1.20], centre 1.15.** In the full table
this is HepG2 percentiles 81.9–83.5, prevalence **1.59%** (yeast band:
1.57% at ~82nd percentile). Width 0.10 log2FC is narrow relative to label
SD (1.07) and comparable to median SE (0.15) — precision is genuinely
demanded; guided hit rates of a few percent are expected, far from
saturation. (K562/SK-N-SH marginal prevalences of the same absolute band,
1.44%/1.63% in the full table, were computed after fixing the band, for
reporting expectations only; they did not move the band. The same absolute
band in all cells makes transfer interpretable, as in Stage 2.)
Pool-level band prevalence per cell will be reported from the actual pools.

**Primary metric: in-band hit rate at 10,000 queries in each transfer
campaign (K562 and SK-N-SH separately), real revealed labels only, plus
prevalence-normalised lift (hit rate ÷ that pool's band prevalence).**
Secondary: mean |label − 1.15|, queries to 50/100 in-band, in-band rate at
500/2,000, within-HepG2 frozen-eval rate, raw transfer drop
(within − transfer) and lift ratio, surrogate Spearman on the test pool
per cell (prior-only and post-campaign, predictions vs real), duplicate
queries, proposals generated/distinct/adopted and adopted-policy weights.

**Success criterion (fixed now):** RSI mean transfer in-band hit rate
exceeds **both** greedy and fixed-evolution means **in each transfer cell
type**, with paired per-seed RSI−evolution mean difference > 0 in each.
Anything else — including winning in only one cell type — is reported as
null/partial on this criterion, exactly as observed. Beating random is
not the bar.

## 4. Pools and leakage guards (exact)
Each sequence belongs to **exactly one pool**, whatever cell type labels
that pool later reveals. This is stricter than a paired design: a sequence
queried in HepG2 development can never be queried in K562/SK-N-SH transfer,
so no candidate's development-cell label is ever known at transfer time.
Pools (target sizes; whole clusters assigned, so sizes are approximate):
- `hepg2_dev` 60,000 — HepG2 labels; development campaigns (Phase D).
- `hepg2_val` 20,000 — HepG2 labels; RSI proposal validation ONLY.
- `hepg2_eval` 60,000 — HepG2 labels; frozen-policy within-cell eval (W).
- `k562_campaign` 60,000 — K562 labels; transfer campaigns (T-K562).
- `sknsh_campaign` 60,000 — SK-N-SH labels; transfer campaigns (T-SKNSH).
- `test` 20,000 — all three labels; final surrogate Spearman reporting ONLY,
  touched once per arm/seed for reporting, never for selection/adoption.

Assignment and guards:
1. **Locus-overlap clusters:** rows grouped by chromosome; loci (ID
   chr:position) merged into one cluster when consecutive positions are
   <200 bp apart (200 nt windows would overlap). 308,714 clusters, mean
   2.59 rows, max 248. Whole clusters are shuffled (seed 20261220) and
   assigned to pools, so ref/alt pairs and overlapping tiles can never
   straddle pools.
2. **Canonical dedup:** exact/reverse-complement duplicate sequences cannot
   appear in two pools (the 1 known pair is kept in one pool only; counted).
3. **Segment-collider guard (as Stages 1–3, adapted to 200 nt):** any
   non-dev pool sequence sharing an exact position-matched third
   ([0:67], [67:134], [134:]) with a `hepg2_dev` sequence is removed and
   counted. This catches near-duplicates/homologous repeats that locus
   clustering misses. Residual homology below this threshold is a stated
   limitation (human genomic sequence, repeats).
4. **No K562/SK-N-SH label is used in development or RSI adoption.** RSI
   adapts only during Phase D; proposals validate only on `hepg2_val`.
   Policy and Phase-D revealed HepG2 labels (the surrogate prior) are then
   **frozen** for W, T-K562, T-SKNSH. Target-cell labels are revealed only
   by querying inside that transfer campaign itself (equal for all arms,
   as in Stages 2–3), and `test` labels only for final Spearman reporting.
5. Hidden-label oracle; every query logged (arm, seed, phase, pool index,
   revealed real label, source operator, policy version). Surrogate
   outputs are predictions, never measurements. Unmeasured/invented
   sequences get no fitness; evolution remains pool-constrained
   (Stages 1–3 limitation, unchanged).
6. Identical seed set (200 random sequences, counted in budget), batch 500,
   budgets 500/2,000 checkpoints, **10,000 primary**, 10 matched seeds
   (1000–1009) — as Stages 1–3. Pool size 60,000 with ~1.5% prevalence
   gives ~900 in-band sequences per campaign pool, so the pool itself
   cannot saturate at 10,000 queries.

## 5. Arms, phases, surrogate
Guided arms (greedy, evolution, RSI), per seed:
- **Phase D (development, `hepg2_dev`, HepG2, 10,000 queries):** RSI may
  update its policy at 2,000-query boundaries (§6); evolution fixed;
  greedy no policy.
- **Phase W (within-cell frozen eval, `hepg2_eval`, HepG2, 10,000):**
  frozen policy; surrogate trains on Phase-D prior (10,000 HepG2 labels)
  + labels revealed so far in W.
- **Phase T-K562 (`k562_campaign`, K562, 10,000)** and
  **Phase T-SKNSH (`sknsh_campaign`, SK-N-SH, 10,000):** same frozen
  policy; surrogate trains on Phase-D HepG2 prior + target-cell labels
  revealed so far in that phase. Prior procedure identical across guided
  arms (each arm's own Phase-D revealed set).
Random arm: W, T-K562, T-SKNSH, no prior (baseline/prevalence reference).
Phase order W → T-K562 → T-SKNSH is fixed; phases use disjoint pools, so
order cannot leak labels between them (prior is Phase-D only, never
another phase's revealed labels).

**Surrogate: Stage 3 upgraded model, adapted to 200 nt.** Features:
5-mer + 6-mer counts + position-binned 5-mers (8 bins over the sequence),
frequency-scaled, ridge λ-ensemble {0.03, 0.1, 0.3}, prediction = ensemble
mean. No new surrogate search this stage — one change at a time (human
cell-type transfer), and Stage 3 showed sharper surrogates strengthen
greedy most, which is part of what is being re-tested. Ensemble-SD
uncertainty was uninformative in Stage 3 and is not used.

## 6. RSI proposer and adoption rule (Stage 2 strict rule restored)
Proposer identical to Stages 2–3: operator-mixture policy
(inherit/greedy/explore/diverse; default weights .55/.20/.15/.10,
w_inherit 0.5, noise 0.30, top_parents 50; each weight ≥0.02),
per-operator EMA credit (in-band rate, target error), 8 distinct candidate
policies per round (credit-softmax ×3, single-operator boosts ×2,
Dirichlet jitter ×2, parameter jitter ×1), duplicates regenerated/dropped
and distinct count logged. Rounds trigger at the first batch boundary at
or after each 2,000-query segment (2,200/4,200/6,200/8,200 Phase-D queries
given the 200-sequence seed set and batch 500, as in Stages 1–3;
4 rounds/seed, 40 total).

**Adoption: the Stage 2 strict rule, deliberately restored.** Each
candidate and the current policy run equal-budget validation campaigns on
`hepg2_val` (**2,000 queries × 3 seeds**, seeds 9000–9002, in-band hit
rate). Adopt the best candidate **only if its mean beats the current mean
by more than the between-seed SD of the current policy**; otherwise
rollback. Justification: Stage 3 loosened this (4,000×4, paired-SE rule),
adoption rose 3/40 → 23/40, and transfer RSI got *worse* — winner's-curse
overfitting to validation noise (mean margin +0.072 pp ≈ mean SE
0.065 pp). Stage 4 tests human transfer under the stricter, better-
performing rule rather than re-testing a known failure mode. Validation
label access is extra HepG2 measurement spent on policy selection,
disclosed, not counted in campaign budgets, using no target-cell labels.
Fixed evolution uses the default mixture throughout.

## 7. Reporting commitments
`STAGE4_REPORT.md` with: data verification (route, MD5, licence flag,
counts), pool manifest (sizes, removals, band prevalence per pool/cell),
surrogate Spearman per cell (prior-only and post-campaign, transfer
reporting only), per-arm mean±SD for D/W/T-K562/T-SKNSH, prevalence-
normalised lift, paired RSI−greedy and RSI−evolution per transfer cell,
proposals generated/distinct/adopted, criterion verdict, whether human
transfer changes the manuscript story, a **proposed manuscript amendment
section** (the manuscript itself is not edited without Apon's decision),
failure cases, limitations, figure, explain-back additions, next decision.
Smoke run first (2 seeds, 4,000 budget, smaller pools) to exercise all
paths including the RSI validation round at 2,000 queries; smoke results
are not evidence.
Nulls reported as-is. No novelty, "ideal model", or wet-lab claim.
Nothing published/submitted/posted.

## Amendment (implementation only, 2026-12-20, before any guided result)
The first full-run attempt was stopped for compute reasons only (shared
CPU cap ~1.5 cores, memory thrashing at 4 workers; only random-arm tasks
had completed, no guided outcome seen). Two implementation changes, no
design change: (1) 2 parallel workers instead of 4; (2) ridge CG solver
relative-residual tolerance 1e-8 instead of Stage 3's 1e-12 — same model,
features, and lambdas; on a 15,000-sequence HepG2 training check this
changed held-out predictions by <0.0007 log2FC (band width 0.10) with
~1.55x fewer CG iterations. Smoke run used the original tolerance; smoke
is not evidence either way.
