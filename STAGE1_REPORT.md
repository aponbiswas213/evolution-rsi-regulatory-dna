# Stage 1 Report — Retrospective Campaign on DREAM Yeast Promoters

**Date:** 2026-12-20 · **Status:** preregistered run completed; **null result on the
preregistered primary criterion**, with a clear diagnosed cause (label ceiling).
Nothing published or posted. No novelty or "ideal model" claim.

## Simple conclusion first
All four methods found the maximum possible expression (17) — even random search.
The DREAM label has a hard ceiling and top sequences are abundant (0.25% of all
6.74M sequences sit at the ceiling), so "best found" cannot separate methods.
On secondary metrics that can separate them, **greedy active learning beat
fixed-policy evolution, and RSI never adopted a single policy change** (40/40
proposals rolled back), so RSI performed identically to fixed evolution.
This is a real, useful negative result: the objective/metric design, not the
code, is what must change next.

## Data and licence
- Dataset: Random Promoter DREAM Challenge 2022, Zenodo record 7395397,
  `train_sequences.txt` only (805,369,640 bytes).
- Licence: CC BY per the OpenAIRE record for DOI 10.5281/zenodo.7395397
  (the Zenodo landing-page text fetched did not itself display the licence;
  attribution to Rafi et al. / DREAM consortium required on any reuse).
- MD5 verified: `dc3cee8766bd157a000ea501edc0a5e1` — matches the Zenodo listing.
- Stored at `data/train_sequences.txt` (not redistributed).

## Audit findings (before any campaign)
- 6,739,258 rows, no header, 2 columns (sequence, mean expression label).
- Labels: min 0, max 17 (ceiling), mean 11.147, median 11, q90 = 14, q99 = 16;
  **0.255% of sequences at the ceiling value 17** (~17,174 sequences).
- 82.0% of sequences are 110 bp = 17 bp constant prefix + 80 bp variable
  promoter + 13 bp constant suffix; the rest are length variants (indels/errors)
  kept as measured. Alphabet A/C/G/T plus occasional N (handled by restarting
  the k-mer window).
- Exact / reverse-complement duplicates: **0** (canonical-hash dedup).
- Near-duplicate guard: any validation/test sequence sharing an exact 27 bp
  segment with a campaign sequence was removed (956 sequences) — possible
  low-complexity/near-duplicate leakage prevented.
- Pools (seed 20261220, hashes in `results/split_manifest_full.json`):
  campaign 200,000 · policy-validation 49,542 · final test 49,502.

## What was built (`code/stage1.py`, beginner-readable)
- **Surrogate (trained):** ridge regression on 6-mer counts (4,096 motif-sized
  features), conjugate-gradient solver, λ = 10 fixed before running. Its output
  is a **prediction**, labelled as such everywhere; it never counts as a measurement.
- **Hidden-label oracle:** labels revealed only for queried sequences; every query
  logged (`results/query_log_full.csv`, 400,000 rows).
- **Four equal-budget arms:** random; greedy fixed-policy active learning;
  fixed-policy evolution; full RSI. Same 200-sequence seed set per seed
  (counted in budget), same surrogate class, budgets scored at 500 / 2,000 / 10,000,
  10 matched seeds, batch 500.
- **Pool-constrained evolution (assumed operationalisation, stated plainly):**
  mutated offspring would almost never exist in the measured pool, and unmeasured
  sequences must not get invented fitness. So evolution selects *measured* pool
  sequences by surrogate prediction + inheritance (6-mer similarity to the 50 best
  queried parents, weight 0.5) + 10% exploration picks. This is not literal
  sequence-level mutation/recombination — a real limitation.
- **RSI loop:** every 2,000 queries, analyse which choice-source (explore vs
  inherit-exploit) produced better revealed labels and propose a policy change
  (exploration fraction, noise, inheritance weight, parent count). Each proposal
  validated on the policy-validation pool at equal budget (2,000 queries × 3 seeds)
  vs the current policy; adopted only if it beat current by > between-seed SD,
  otherwise rolled back and logged (`results/policy_log_full.json`).
- **Borrowed:** the dataset and labels (Rafi et al. / DREAM); NumPy/SciPy only.
  No pretrained model. **Assumed:** policy parameterisation and proposal rule
  above; inheritance-as-similarity. **Trained:** surrogate only, per campaign,
  on revealed labels only.

## Smoke then full run
Smoke (20k pool, budget 2,000, 2 seeds) passed end-to-end after fixing N-base
handling; it also revealed the ceiling effect before the full run.
Full preregistered run: 10 seeds × 4 arms × 10,000 queries, 618 s compute
(RSI validation campaigns are extra compute, reported here, not hidden).

## Results (mean ± SD over 10 seeds; real labels only)
| Arm | Best found @10k | Mean queried expression | Top-1% hit rate | Test Spearman (prediction vs real) |
|---|---|---|---|---|
| Random | 17.0 ± 0.0 | 11.136 ± 0.018 | 1.49% | 0.498 |
| Greedy | 17.0 ± 0.0 | **13.794 ± 0.039** | **7.52%** | 0.408 |
| Evolution (fixed) | 17.0 ± 0.0 | 13.459 ± 0.137 | 5.85% | 0.430 |
| Full RSI | 17.0 ± 0.0 | 13.459 ± 0.137 | 5.85% | 0.430 |

- Best-found hit the ceiling in every arm and seed, typically within the first
  few hundred queries (often inside the initial 200 seed sequences). Figure:
  `results/stage1_figure.png`.
- **Preregistered success criterion: FAILED (null).** RSI did not beat the
  fixed-policy controls on best-found at 10,000 queries; all tied at the ceiling.
- **Rollback fired 40/40 times.** Every validation campaign also hit the ceiling
  (best = 17, SD = 0), so no proposal could beat the current policy by > SD.
  RSI therefore never changed policy and is numerically identical to fixed evolution.
- Secondary reading (exploratory, not the preregistered criterion): greedy >
  evolution on mean queried expression and top-1% hits; the inheritance term
  currently dilutes pure surrogate ranking in this single-context, ceiling-limited task.
- Surrogate quality: test Spearman 0.41–0.50 depending on arm's queried set
  (random's unbiased sample gives the most honest 0.498 for this simple 6-mer ridge;
  active arms query a biased high-expression subset, lowering correlation).
  Far from 99.9% — as expected for noisy expression data with a simple model.
- Duplicate queries: 0 in all arms. Target-expression error: 0 (ceiling again).

## Failure cases and limitations
1. **Ceiling-saturated primary metric** — the main failure. Best-found is the
   wrong objective when 0.25% of the pool is already maximal.
2. Validation metric saturated identically, so the rollback rule could never adopt.
3. Pool-constrained evolution ≠ literal mutation/recombination of sequences.
4. 6-mer ridge ignores motif order/spacing/orientation (grammar) and position.
5. Single context; no transfer measured (by design, Stage 1).
6. Retrospective only: nothing here shows a designed promoter works in cells.
7. Licence confirmed via OpenAIRE CC BY record, not from the Zenodo page text itself.

## What this teaches / next decision for Apon
The search machinery works and is honest; the *question* needs a non-saturating
objective. Options for Stage 1b/2 (preregister before running):
(a) **Target-seeking:** hit a narrow expression band (e.g. 12.0 ± 0.25) — much
harder than "maximise", and what biomanufacturing actually needs;
(b) **Top-k abundance:** queries needed to collect 100 sequences ≥ 16;
(c) **Transfer (Vaishnav):** policy learned in complex medium, tested in defined
medium — the original candidate gap, where ceiling ties are less likely to hide differences.
Recommendation: (a) + validation on mean/top-k metrics instead of best-found,
then (c). Apon chooses; explain-back checkpoint below still gates Stage 2.

## Apon explain-back questions (from preregistration, still open)
1. Promoter vs enhancer — how do they differ?
2. What does an MPRA measure, and what exactly is the "label" here? Why does it cap at 17?
3. Motif vs motif grammar (order, spacing, orientation)?
4. Fitness landscape — why rugged/epistatic?
5. Surrogate prediction vs real measurement — why never mix them?
6. Evolution loop vs RSI loop — what does each improve? Why did RSI change nothing here?
7. Why equal query budgets?
8. Why rollback — and why did it fire every time in this run?
9. What is transfer drop, and why wasn't it measured yet?
10. What can we not claim without wet-lab validation?
