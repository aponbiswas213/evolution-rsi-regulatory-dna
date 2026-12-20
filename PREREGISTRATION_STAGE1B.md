# Preregistration — Stage 1b: Narrow Expression-Band Target-Seeking

**Status:** Written 2026-12-20 **before** running Stage 1b, after Stage 1's honest
null (`STAGE1_REPORT.md`: best-found saturated at the label ceiling 17 in every
arm, including random; RSI rollback fired 40/40 because the validation metric
also saturated). Apon chose this direction (target a narrow expression band)
over top-k abundance and immediate Vaishnav transfer. Deviations must be
logged; anything changed after seeing outcomes is exploratory.

## 1. Question
Can the four equal-budget search arms be separated by a **non-saturating,
target-seeking objective** — landing measured expression inside a narrow
mid-high band, the tunable-promoter problem biomanufacturing actually has —
and specifically can full RSI beat both fixed-policy controls, with policy
proposals that can actually be adopted or rolled back on a non-saturating
validation metric?

A positive result supports only: *"finds in-band measured sequences more
efficiently under these tested conditions."* No claim that any designed
promoter works in cells. That requires synthesis + wet-lab measurement.

## 2. Target band — choice and justification (from label distribution only)
Suggested band was 12.0 ± 0.25. Checked against the full 6,739,258-label
distribution **before** choosing (distribution inspection only; no campaign
labels used for tuning):

- 57.5% of labels are exact integers (9.51% are exactly 12). Band
  **12.0 ± 0.25 contains 12.02% of all sequences** — random search would land
  in-band ~1,200 times per 10,000 queries. Too prevalent to demand precision;
  hit-rate differences would be compressed.
- Half-integer bands sit between the integer mass points and are genuinely
  narrow: 12.5 ± 0.25 = 1.87%, **13.5 ± 0.25 = 1.57%**, 14.5 ± 0.25 = 1.17%
  of all sequences (campaign-pool prevalence for 13.5 ± 0.25: 1.55%).
- **Chosen target: expression in [13.25, 13.75] (13.5 ± 0.25).** Mid-high
  expression (~81st–83rd percentile region: 80.99% of labels below the band,
  17.44% above), i.e. a strong-but-not-maximal tunable promoter level.
  Random expectation ≈ 157 in-band hits per 10,000 queries — enough to
  measure rates precisely, far from saturation (a perfect method could in
  principle approach 100% in-band; the simple surrogate, Spearman ≈ 0.50,
  cannot).
- Disclosed artifact: the band's rarity partly reflects label quantisation
  (integer mass points). This is stated in the report; the secondary
  continuous metric (mean absolute target error) does not depend on the
  quantisation and must move in the same direction for a convincing result.

## 3. Data, pools, oracle — reused unchanged from Stage 1
- Same downloaded DREAM yeast data (Zenodo 7395397, MD5 verified in Stage 1),
  same deterministic pools/leakage guards (`prepare_pools`, seed 20261220):
  campaign 200,000 · policy-validation 49,542 · final test 49,502.
- Same hidden-label oracle: labels revealed only by spending a query; every
  query logged. Same 200-sequence initial seed set per seed, counted in
  budget, identical across arms. Same 6-mer ridge surrogate class
  (λ = 10, fixed), retrained per batch on revealed labels only. Surrogate
  output is a **prediction**, labelled as such; never a measurement.
- Final-test pool touched once at the end for surrogate Spearman reporting.

## 4. Arms (equal budget) — what changed from Stage 1 and why
Only the **objective** changes: rank/select by closeness to target 13.5
instead of by maximal expression. Everything else is held fixed so Stage 1
vs 1b isolates the objective change.

1. **Random** — unchanged floor baseline.
2. **Greedy fixed-policy** — each batch queries unqueried sequences whose
   **predicted** expression is closest to 13.5 (rank by −|prediction − 13.5|).
3. **Evolution, fixed policy** — parents are the `top_parents` queried
   sequences with **real revealed labels closest to 13.5**; score =
   z(−|prediction − 13.5|) + `w_inherit` · z(6-mer similarity to parents);
   `explore_frac` of each batch by noisy score. Pool-constrained as in
   Stage 1 (measured sequences only; no invented fitness) — same limitation.
4. **Full RSI** — arm 3 plus outer loop at fixed segment boundaries (every
   2,000 queries): compare recent in-band hit rate / mean absolute target
   error of explore vs inherit-exploit choices; propose a policy version
   (explore_frac, noise, w_inherit, top_parents) shifted toward what worked.
   Adopt only under §6; otherwise roll back and log.

## 5. Budgets, seeds, metrics, success criterion
- **Budgets:** checkpoints 500 / 2,000 / **10,000 (primary)**. **Seeds:** 10,
  matched across arms (same seed values as Stage 1: 1000–1009). Batch 500.
  No seed dropped after seeing results; no early stopping.
- **Primary metric:** **in-band hit rate at 10,000 queries** = fraction of
  queried sequences whose real revealed label lies in [13.25, 13.75].
  Non-saturating by construction (§2).
- Secondary: mean absolute target error |label − 13.5| over queried
  sequences; queries to collect 50 and 100 in-band hits (censored at budget
  if unreached, reported as such); in-band rate at 500/2,000; best
  (minimum) absolute target error; mean queried expression; duplicate-query
  rate; final-test Spearman (prediction vs real, reporting only).
- **Success criterion (preregistered):** Full RSI beats **both** fixed-policy
  controls (greedy and fixed evolution) on primary in-band hit rate at
  10,000 queries, mean over 10 seeds, by more than the between-seed SD of
  the better control. Anything less = null/negative, reported as-is.
  (Beating random alone is not success.)

## 6. RSI keep/rollback — non-saturating validation metric
- Each proposal validated on the policy-validation pool at equal budget
  (2,000 queries × 3 seeds, seeds 9000–9002, as Stage 1) against current
  policy, scored by **validation in-band hit rate** (not best-found, which
  saturated in Stage 1).
- Adopt only if proposal mean − current mean > between-seed SD of current.
  Otherwise roll back; log every proposal, scores, decision, policy version.
- Final-test pool never used for adoption; validation scores never reported
  as final performance. Extra RSI compute reported, not hidden.

## 7. Anti-circularity rules (unchanged from Stage 1)
1. Unmeasured sequences get no invented fitness; only measured pool
   sequences can be queried/scored.
2. Predictions labelled predictions everywhere; final scoring on real
   revealed labels only.
3. No surrogate training on unqueried/validation/test labels.
4. Equal budget = same seed set, query count, surrogate class.
5. Motif/pattern observations are hypotheses until held-out tested.
6. No novelty, "ideal model", real-cell, or biomanufacturing claims.

## 8. Logging
Code (`code/stage1b.py`, new file; Stage 1 code/results untouched),
query log, policy log, per-seed metrics, in-band cumulative curves,
figure, smoke results, and all failures/nulls in `results/` with
`stage1b_` prefix.

## 9. Explain-back checkpoint (visible, not delaying this run)
Apon's Stage 1 explain-back questions remain open and still gate Stage 2
(Vaishnav transfer). Stage 1b adds: (11) Why did maximising saturate but
target-seeking not? (12) Why can a band containing 12% of the pool not
separate methods? (13) What does rollback firing 40/40 in Stage 1 actually
prove — and not prove — about RSI?
