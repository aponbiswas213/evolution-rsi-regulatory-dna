# Preregistration — Stage 3: Surrogate Upgrade, Re-test RSI vs Greedy

**Date:** 2026-12-20 · **Written before the Stage 3 campaign run.**
Apon chose option (b) from `STAGE2_REPORT.md`: upgrade the surrogate, then
re-test whether evolution/RSI can beat greedy on Vaishnav transfer, before
scaling to human (Gosai) data. Stage 2 bottleneck: surrogate quality /
validation noise. Transfer in-band @10k was random 2.12%, greedy 5.91%,
fixed evolution 5.64%, RSI 5.71% (paired RSI−greedy −0.209 pp); 3/40
proposal rounds adopted.

## 1. What changes, what does not

**Changes (only these):**
1. Surrogate model (§2).
2. RSI validation size and adoption statistic (§4), to reduce validation noise.
3. Uncertainty estimate reported (§2); not used for selection, so operator
   behaviour is unchanged apart from better predictions.

**Unchanged for comparability:** Vaishnav data and the exact Stage 2 pools
(sequence-disjoint across media, same split manifest), band [13.25, 13.75],
target 13.5, phases D (complex development, RSI adapts) → W (within-complex
eval, frozen policy) → T (defined transfer, frozen policy), four arms
(random / greedy / fixed evolution / full RSI), 10 matched seeds
(1000–1009), budget 10,000 queries/phase, batch 500, seed set 200,
operator mixture and proposer from Stage 2 (8 distinct candidates/round,
operator credit EMA), hidden-label oracle, full query/policy logging.
No defined-medium label is used in development, surrogate selection, or
policy adoption. Surrogate outputs are predictions, never measurements.
Unmeasured sequences get no invented fitness; evolution remains
pool-constrained (disclosed limitation, unchanged).

## 2. Upgraded surrogate

Environment constraint, stated plainly: this VM has numpy/scipy only
(no torch/sklearn), and the surrogate is refit every 500-query batch in
~90 guided campaigns plus validation campaigns, so a CNN refit per batch is
not feasible here. The upgrade is therefore a richer, position-aware
linear model that refits in well under a second:

- **Features (13,312):** 5-mer counts (1,024) + 6-mer counts (4,096) +
  position-binned 5-mers (8 position bins × 1,024 = 8,192), frequency-scaled.
  Position bins capture motif grammar (where a pattern sits), which the
  Stage 1/1b/2 position-blind 6-mer counts cannot.
- **Model:** ridge regression by conjugate gradient, **ensemble over
  λ ∈ {0.03, 0.1, 0.3}**; prediction = ensemble mean, uncertainty =
  ensemble SD (reported/calibration-checked in the benchmark; a crude
  uncertainty, labelled as such).
- **Key Stage 2 diagnosis:** the old λ=10 on frequency-scaled features was
  heavily over-regularised. In the selection screen (below), the old
  surrogate scored held-out Spearman 0.599 where the same features at
  λ=0.03 scored 0.730 — much of the "surrogate bottleneck" was
  regularisation, not feature poverty. Both fixes are included and the
  benchmark separates them (old features/old λ, old features/new λ,
  new features/new λ).

**Selection screen (already run, disclosed):** feature/λ candidates were
compared on an internal split of `complex_dev` only (train 10,000 /
validate 20,000 disjoint, seed 0), i.e. allowed development labels.
Held-out complex Spearman: old 6-mer λ=10 **0.599**; 6-mer λ=0.03 0.730;
5-mer+pos5×8 λ=0.1 0.738; **chosen 5+6-mer+pos5×8 λ=0.1 0.738**
(0.750 at 20k train). Defined-medium test values were printed during an
early exploratory screen but were **not** the selection criterion; the
formal benchmark (§3) reports them once, after selection. No
defined-medium label influences training or adoption in the campaign.

## 3. Surrogate benchmark (before campaign, reported in Stage 3 report)

Train on 10,000 `complex_dev` sequences (seed-0 split as above), evaluate
Spearman on: held-out `complex_dev` 20,000, `complex_eval` (held-out
complex), `defined_test` (held-out defined; reporting only). Models:
(a) old 6-mer ridge λ=10 (Stage 2 surrogate), (b) 6-mer λ=0.03,
(c) new features λ=0.1 single, (d) new features λ-ensemble (the Stage 3
surrogate). Also: ensemble-SD vs |error| correlation (uncertainty sanity),
and fit/predict timing. Success expectation (not a gate): (d) ≥ (a) + 0.08
Spearman on held-out complex. If the upgrade does not materialise, the
campaign still runs and the report says so.

## 4. Validation-noise reduction

Stage 2 validation: 2,000 queries × 3 seeds, adopt if margin > between-seed
SD (mean threshold 0.110 pp vs mean best margin +0.039 pp — most real
differences were uncertifiable). Stage 3:

- Validation budget **4,000** queries × **4 seeds** per candidate/current.
- **Paired seeds:** identical validation seed set for current and every
  candidate within a round (already true in Stage 2, kept); seed set
  **rotates by round** (base = 9000 + round_index×100) to reduce the
  correlated-decision problem Stage 2 disclosed.
- **Adoption statistic:** adopt best candidate only if mean paired
  in-band-rate difference vs current **> 1× SE of the paired differences**
  and **> 0.02 pp** (a floor against adopting noise-level changes).
  Otherwise rollback. All margins/thresholds logged.
- Validation label access remains extra complex-medium measurement not
  counted in campaign budgets (disclosed, as before); it never touches
  defined labels.

## 5. Primary metric and success criterion

**Primary:** transfer-phase (T, defined medium) in-band hit rate @10,000
queries, mean over 10 matched seeds, real revealed labels.
**Success criterion (unchanged bar):** RSI mean in-band rate **beats both**
greedy and fixed evolution in phase T, with paired per-seed differences
reported (mean, SD, seeds positive). Anything else is a null on the
criterion, reported as such, however interesting secondary metrics are.
Secondary: W and D in-band, mean |label−13.5|, queries to 50/100 in-band,
in-band @500/@2,000, prevalence-normalised lift vs random, prior-only and
post-campaign defined-test Spearman, proposals adopted / distinct
candidates / margins, duplicate queries (must be 0).

## 6. Anti-circularity and honesty rules (unchanged)

Oracle-only label access; predictions labelled; no invented fitness;
equal budgets; frozen policy in W/T; no novelty/"ideal model" claim;
nothing published/posted; null/negative results reported as-is;
explain-back checkpoint (18 questions, Stage 2 report) remains open and
visible — Apon chose to run Stage 3, so it does not delay the run.

## 7. Deliverables

`code/stage3.py`, `code/analyse_stage3.py`, benchmark results
(`results/surrogate_benchmark_stage3.json`), metrics/policy/query logs
(`stage3_` prefix), `results/stage3_figure.png`, `STAGE3_REPORT.md`,
README updated. Smoke run first (2 seeds, budget 2,000, smoke pools),
then full run.
