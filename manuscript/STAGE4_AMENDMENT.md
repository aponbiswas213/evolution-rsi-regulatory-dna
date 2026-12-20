# Stage 4 Amendment to MANUSCRIPT.md — APPLIED 2026-12-20 at Apon's acceptance

**Status:** applied 2026-12-20 after Apon accepted. Deviation disclosed:
lift-ratio range written as ~0.89–0.95 (verified guided-arm means
0.887–0.946) instead of proposed ~0.90–0.95; title optional suffix not
added. RSI v2/v3 not included (pending separate decision, in checklist). Source: `../STAGE4_REPORT.md`,
`../results/summary_stage4_full.json`,
`../results/verification_stage4.json` (all numbers verified against raw
query log). Nothing submitted or published.

## Does Stage 4 change the story?
No — it extends and strengthens it. The title claim ("does not beat greedy
active learning under equal measurement budget on real MPRA data") now
holds across yeast and human data, medium and cell-type transfer, with one
small contrary datapoint (SK-N-SH, +0.024 pp) that must be reported, not
hidden. Limitation 3 in the current draft ("human enhancer/cell-type
transfer was not tested") becomes false and must be removed/replaced.

## Exact proposed changes

### 1. Title — unchanged
Still accurate. Optionally add "in yeast and human MPRA data" — Apon's
choice; not required for accuracy.

### 2. Abstract — insert after the Vaishnav sentence, before "In every stage"
> "…and HepG2-to-K562/SK-N-SH cell-type transfer on 798,064 Gosai human
> cis-regulatory element measurements (locus-cluster-disjoint pools, so
> reference/alternate allele pairs never straddle development and
> transfer)."

And replace "In every stage, guided search substantially beat random
search (for example, transfer in-band hit rate 6.81% ± 0.14% for greedy vs
2.12% ± 0.15% for random at 10,000 queries, mean ± SD over 10 seeds), and
policies transferred across media with no prevalence-normalised penalty."
with:
> "In every stage, guided search substantially beat random search
> (yeast transfer in-band hit rate 6.81% ± 0.14% for greedy vs 2.12% ±
> 0.15% for random; human transfer 2.99–3.35% guided vs 1.45–1.59% random
> at 10,000 queries, mean ± SD over 10 seeds). Policies transferred
> across media with no prevalence-normalised penalty and across human
> cell types with a small penalty (lift ratio ~0.90–0.95)."

And append after the winner's-curse sentence:
> "Restoring strict validation adoption for human transfer, RSI tied
> fixed evolution in K562 (2.80% vs 2.80%; greedy 2.99%, RSI trailing in
> all 10 seeds) and nominally edged both controls in SK-N-SH (3.35% vs
> greedy 3.32%, evolution 3.29%), a margin within seed noise; the
> preregistered criterion — beat both controls in both transfer cell
> types — was not met."

### 3. Introduction — one sentence
Where candidate gap/transfer is motivated, add cell-type transfer as the
human test: development in HepG2, frozen transfer to K562 and SK-N-SH,
same absolute activity band, locus-disjoint pools.

### 4. Methods — Datasets: add Gosai paragraph
Gosai et al. *Nature* 2024, DOI 10.1038/s41586-024-08070-z, Zenodo
10698013, `DATA-Table_S2__MPRA_dataset.txt`, MD5
a1b36bb5e270b6414e74f2a83ea47e5d (obtained via Tewhey lab public bucket
after Zenodo 403; MD5 matches record). 798,064 rows, ~200 nt, log2FC in
K562/HepG2/SK-N-SH; paper's 776,474 training-sequence count differs by
processing definition. Licence not displayed on record — flagged, no
redistribution. HepG2 development (lowest median label SE 0.152); band
[1.10, 1.20] log2FC from HepG2 distribution only (81.9–83.5th percentile,
1.59% prevalence).

### 5. Methods — campaign design / RSI loop: add Stage 4 specifics
Locus-overlap cluster splitting (chr + position, <200 bp merged; ref/alt
pairs co-clustered), segment-collider guard, zero exact/RC pool overlap
verified, ~1.5% residual shared 31-mers disclosed. Phases D/W/T-K562/
T-SKNSH, frozen policy + HepG2 prior, no target-cell labels in
development/adoption. Strict Stage 2 adoption restored, with the Stage 3
winner's-curse justification. Solver tolerance implementation note
(CG 1e-8, prediction difference <0.0007 log2FC) in Methods or supplement.

### 6. Results — new subsection after Stage 3
"### Stage 4: human cell-type transfer — strict rollback protects, greedy
still not beaten" with the transfer table (within HepG2 / K562 / SK-N-SH
× 4 arms, mean ± SD), paired differences (K562 RSI−greedy −0.188 pp 0/10,
RSI−evolution +0.004 pp 5/10; SK-N-SH +0.024 pp 6/10, +0.058 pp 8/10),
lift 1.95–2.24, lift ratios 0.90–0.95, prior-only Spearman HepG2 0.46 /
K562 0.35 / SK-N-SH 0.40, proposals 5/40 adopted of 320 distinct,
early-checkpoint inheritance advantage in K562 reversing by 10k,
band-sensitivity reporting-only note, criterion verdict FAILED
(partial/null). Figure: `results/stage4_figure.png` as new Figure 4 or
supplementary.

### 7. Discussion — add paragraph
Strict vs loose adoption across Stages 2–4 (3/40 and 5/40 adopted,
RSI ≥ evolution; 23/40 adopted, RSI < both): rollback as protection, not
advantage. SK-N-SH edge as within-noise contrary datapoint; K562 0/10 vs
greedy as the cleaner signal. Human absolute performance limited by
linear surrogate (Spearman ~0.46 vs Malinois-class CNNs); Stage 3 logic
predicts a stronger surrogate would strengthen greedy most — stated as
hypothesis, not tested.

### 8. Limitations — replace item 3, amend others
- Replace "Single species… human transfer was not tested" with:
  "Two species, episomal reporters, transformed human cell lines;
  specificity (target-high/off-target-low) objective not tested."
- Add residual homology (~1.5% shared 31-mers), band width below label
  SE, reverse development directions not run, Gosai licence unconfirmed.

### 9. Conclusions — broaden one clause
"…did not beat greedy active learning for regulatory DNA target-seeking,
in one medium or across media, **or across human cell types**, with weak
or strong proposers, strict or loose validation, or after a substantial
surrogate upgrade."

### 10. Data/code availability, references, tables, checklist
Add Gosai data/code entries, Gosai et al. 2024 reference (verify full
author list), Stage 4 table rows in `TABLES.md`, figure legend, and
checklist items: verify Gosai licence, explain-back questions 23–26,
confirm amendment wording personally before applying.

## What must NOT change
Title claim, negative-result framing, AI-assistance disclosure,
authorship placeholders, "not submitted" status. The SK-N-SH nominal edge
must not be promoted to a success claim anywhere.
