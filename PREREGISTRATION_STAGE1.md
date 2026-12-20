# Preregistration — Stage 1: Smallest First Retrospective Campaign

**Status:** Preregistered plan, written 2026-12-20 **before** any model is built or any
label is looked at. Deviations must be logged with reasons; results obtained by changing
the plan after seeing outcomes are exploratory, not confirmatory.
**Stage 0 inputs:** `NOVELTY_AUDIT.md`, `DATA_INVENTORY.md`, `CONCEPT.md`.

## 1. Question
Can a bounded recursive-self-improvement (RSI) loop — which updates its own evolutionary
search policy from campaign history and keeps a new policy version only if it beats the
previous version at equal measurement budget on held-out real labels — find
high-expression regulatory DNA sequences using **fewer real measurements** than
fixed-policy methods, in one yeast promoter context?

A positive result supports only this claim: *"finds good measured sequences with fewer
queries under these tested conditions."* It does **not** show any designed promoter
works in real cells or improves biomanufacturing. That requires synthesis + wet-lab
measurement.

## 2. Dataset and context (one only)
- **Dataset:** Random Promoter DREAM Challenge yeast data (Zenodo 7395397),
  `train_sequences.txt` (805.4 MB) — 6,739,258 random 80 bp promoters with measured
  mean expression (YFP, grape-must context). See `DATA_INVENTORY.md` §1B.
- **Why this one first:** single context, short sequences, standardised benchmark,
  manageable size. Medium transfer (Vaishnav) and human cell-type transfer (Gosai) are
  later stages, preregistered separately.
- **Pool construction (before any campaign):**
  1. Download, verify MD5 against the Zenodo listing, record file hash in the run log.
  2. Remove exact duplicates and reverse-complement duplicates; cluster near-duplicates
     (Hamming distance ≤ 2) so a cluster never straddles splits.
  3. Split clusters into three disjoint pools:
     - **Campaign pool** (labels hidden; algorithms may query): 200,000 sequences.
     - **Policy-validation pool** (labels hidden; used only for RSI keep/rollback
       decisions): 50,000 sequences.
     - **Final-test pool** (labels hidden; touched once, at the end, for reporting):
       50,000 sequences.
  4. The remaining sequences are unused in Stage 1 (reserve for later stages).
- **Hidden-label rule:** an algorithm sees sequences freely but learns a label **only**
  by spending one query from its budget. Querying the same sequence twice costs twice
  (duplicate-query rate is reported).

## 3. Methods compared (equal budget, identical starting conditions)
All methods get the same initial seed set (the same 200 randomly drawn campaign-pool
sequences with labels revealed, counted against budget) and the same total budget.

1. **Random search** — query uniformly at random. (Floor baseline.)
2. **Greedy fixed-policy active learning** — train surrogate on queried labels; each
   round query the top predicted unqueried sequences. Policy never changes.
3. **Evolution, fixed policy, no RSI** — population from best queried sequences;
   mutate/recombine with fixed operator probabilities and fixed exploration rate;
   candidates ranked by surrogate; top batch queried each generation. Policy never changes.
4. **Full RSI** — same evolutionary search as (3), plus an outer loop: after each
   campaign segment, analyse campaign history (which mutation types/positions/motif
   edits, exploration rates, acquisition choices preceded improvements) and propose a
   new policy version (operator probabilities, exploration/exploitation balance,
   acquisition rule, stopping threshold). The new version is adopted **only** under the
   rollback rule in §6; otherwise the previous version continues.

Surrogate model class, features (e.g. k-mers/motifs), and hyperparameters are fixed in
the Stage 1 code before the first run and identical across methods 2–4.

## 4. Budgets, seeds, stopping
- **Query budgets:** checkpoints at 500, 2,000, and **10,000 queries (primary budget)**.
  Every method is scored at every checkpoint; the headline comparison is at 10,000.
- **Seeds:** 10 independent seeds per method (different initial seed sets and random
  draws, matched across methods per seed). Report mean, spread (SD or IQR), and every
  seed's result — including failures/nulls. No seed may be dropped after seeing results.
- **Stopping:** a campaign stops at 10,000 queries or when the pool is exhausted,
  whichever first. No early stopping based on looking good/bad. RSI policy proposals
  occur at fixed segment boundaries (every 2,000 queries), not adaptively chosen.

## 5. Metrics (all computed from real held-out labels only)
Primary:
- **Best real expression found vs queries** (best-so-far curve; value at primary budget
  and area under the curve).
Secondary:
- **Top-k hit rate:** fraction of queried sequences in the top 1% of campaign-pool
  true expression (percentile computed from hidden labels only for scoring).
- **Target-expression error:** in a target-seeking variant, |found − target| for a
  preregistered target at the 90th percentile of pool expression.
- **Held-out Spearman:** surrogate prediction vs real label on final-test pool
  (measures surrogate quality, reported separately from search success).
- **Transfer drop:** *not measured in Stage 1* (single context). Defined now for later
  stages: performance in source context minus performance in held-out context at equal
  budget, same policy, no retuning.
- Diagnostics: population diversity, duplicate-query rate, motif enrichment in winners
  vs losers (hypothesis-generating only until tested on held-out data / motif ablation).

**Success criterion (preregistered):** Full RSI beats *both* fixed-policy controls
(2 and 3) on best-found expression at 10,000 queries, averaged over 10 seeds, with the
difference larger than the between-seed standard deviation of the better control.
Anything less is reported as a null/negative result, not spun.

## 6. RSI keep/rollback rule
- Each proposed policy version is evaluated on the **policy-validation pool** at equal
  budget (2,000 queries, 3 seeds) against the current version.
- Adopt only if it beats the current version on best-found expression by a margin
  exceeding the validation between-seed SD. Otherwise **roll back** and log the failure.
- The final-test pool is never used for adoption decisions. Policy-validation results
  are never reported as final performance.
- Every policy version, its parameters, its validation scores, and the adopt/rollback
  decision are versioned and logged. No silent policy changes.

## 7. Anti-circularity rules (non-negotiable)
1. A proposed sequence with no real measurement gets **no invented fitness**. Only
   sequences present in the measured pool can be queried and scored.
2. Surrogate/oracle predictions are labelled **predictions** everywhere — in code, logs,
   figures, and text. They guide search; they never count as measurements or final scores.
3. Final scoring uses held-out **real** labels only.
4. No method may train its surrogate on unqueried labels, validation labels, or test labels.
5. Patterns/motifs found among winners are hypotheses until they predict held-out
   sequences and survive motif ablation/scramble controls.
6. Equal budget means equal: same seed set, same query count, same surrogate class.
   Extra compute for RSI policy updates is reported, not hidden.
7. No claim of real-cell function, biomanufacturing improvement, or novelty from Stage 1.

## 8. What gets logged
Code version, data file hash, split assignments, seeds, every query (sequence, label,
method, seed, query index), every policy version + adopt/rollback decision, all metrics
per seed, and all failures (crashed runs, rolled-back policies, null comparisons).

## 9. Apon explain-back checkpoint (before Stage 1 code is run)
Per the learn-first rule, Apon explains each of these in his own words first; gaps get
taught, not skipped:
1. What is a promoter, and what is an enhancer? How do they differ?
2. What does an MPRA measure, step by step, and what exactly is the "label" here?
3. What is a motif/pattern, and what is motif *grammar* (order, spacing, orientation)?
4. What is a fitness landscape, and why can it be rugged/epistatic?
5. Surrogate prediction vs real measurement — why must they never be mixed?
6. Evolution loop vs RSI loop — what exactly does each loop improve?
7. Why must all methods get an equal query budget for the comparison to mean anything?
8. Why rollback? What goes wrong if every new policy version is kept automatically?
9. What is transfer drop, and why is Stage 1 not measuring it yet?
10. What can this project **not** claim without wet-lab validation?
