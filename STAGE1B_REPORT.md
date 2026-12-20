# Stage 1b Report — Narrow Expression-Band Target-Seeking

**Date:** 2026-12-20 · **Preregistration:** `PREREGISTRATION_STAGE1B.md` (written
before running) · **Status:** full preregistered run completed; **null on the
preregistered RSI success criterion**, but the objective/metric now works —
arms separate cleanly, and the rollback result is informative rather than
saturated. Nothing published. No novelty or "ideal model" claim.

## Simple conclusion first
Target-seeking fixed Stage 1's broken objective. Random search landed in the
narrow band [13.25, 13.75] at **1.55%** — exactly the pool prevalence, as it
should. All three guided arms roughly **doubled** that to ~3.0% and halved
mean target error (2.76 → ~1.45). But **greedy slightly beat fixed evolution,
RSI adopted 0 of 40 policy proposals again, and RSI therefore tied fixed
evolution exactly.** This time rollback is not a saturation artifact: the
validation metric was non-saturating and the proposals genuinely did not beat
the current policy (validation means tied at 2.50% vs 2.50%). The RSI
proposal mechanism as built — only two distinct proposal variants, re-proposed
repeatedly — is too weak to improve the policy in this single-context task.

## Setup (what changed from Stage 1, and only that)
- **Target band [13.25, 13.75]** (13.5 ± 0.25), chosen in the preregistration
  from the label distribution: the suggested 12.0 ± 0.25 contains 12.02% of
  all sequences (57.5% of labels are exact integers; 9.51% are exactly 12),
  too prevalent to demand precision. Chosen band prevalence: 1.57% of all
  6.74M labels, **1.55% of the campaign pool**, 1.56% validation, 1.61% test.
  Mid-high expression (~81st–83rd percentile region). Disclosed artifact:
  rarity partly reflects label quantisation; the continuous secondary metric
  (mean absolute target error) moved in the same direction, so the result
  does not rest on quantisation alone.
- Arms rank/select by **closeness to target** instead of maximum: greedy by
  −|prediction − 13.5|; evolution parents = revealed labels closest to 13.5,
  score = z(closeness) + w_inherit·z(parent similarity); RSI proposal rule
  compares explore vs inherit-exploit on recent in-band rate / target error.
- **RSI validation metric changed to in-band hit rate** (2,000 queries × 3
  seeds, adopt if proposal − current > between-seed SD) — non-saturating,
  unlike Stage 1's best-found.
- Unchanged: DREAM data (Zenodo 7395397, MD5 verified Stage 1), identical
  pools/leakage guards, hidden-label oracle + query logging (400,000 rows),
  6-mer ridge surrogate (predictions labelled as predictions), 200-sequence
  seed set, batch 500, budgets 500/2,000/10,000, 10 matched seeds (1000–1009).
- Smoke (2 seeds, 2,000 budget) passed and already showed separation
  (random ~1.5% vs active ~3% in-band). Full run: 180 s compute
  (RSI validation campaigns included in that wall time, reported not hidden).
  Code: `code/stage1b.py` (new file; Stage 1 code/results untouched).

## Results (mean ± SD over 10 seeds; real revealed labels only)
| Arm | **In-band hit rate @10k (primary)** | In-band hits | Mean \|label−13.5\| | Queries to 100 in-band | Test Spearman |
|---|---|---|---|---|---|
| Random | 1.55% ± 0.12% | 155 ± 12 | 2.755 ± 0.014 | 6,511 ± 622 | 0.498 |
| Greedy | **3.06% ± 0.09%** | 306 ± 9 | **1.447 ± 0.010** | **3,449 ± 223** | 0.418 |
| Evolution (fixed) | 2.98% ± 0.10% | 298 ± 10 | 1.450 ± 0.040 | 3,573 ± 313 | 0.424 |
| Full RSI | 2.98% ± 0.10% | 298 ± 10 | 1.450 ± 0.040 | 3,573 ± 313 | 0.424 |

- In-band rate at checkpoints: @500 random 1.50% / greedy 2.72% / evolution
  = RSI 2.02%; @2,000 random 1.61% / greedy 3.11% / evolution = RSI 2.66%.
  Evolution starts slower (inheritance term dilutes early ranking) and nearly
  catches greedy by 10k but does not pass it. Paired per-seed difference
  evolution − greedy = −0.086 percentage points (SD of difference 0.143).
- **Preregistered success criterion: FAILED (null).** RSI did not beat both
  fixed-policy controls; it tied fixed evolution exactly and trailed greedy.
  Beating random ~2× is real but was explicitly not the success bar.
- **Policy adoption: 0/40 adopted** (same count as Stage 1, different
  meaning). Validation in-band rates: current policy 2.55/2.50/2.45% across
  the 3 validation seeds (mean 2.50%, SD 0.05%); every proposal scored mean
  exactly 2.50% — a tie, never exceeding current + SD. Only **two distinct
  proposal variants** ever occurred (explore-more: explore 0.20/noise
  0.45/w_inherit 0.35; exploit-more: explore 0.05/w_inherit 0.70/parents 40),
  re-proposed across segments/seeds and re-validated on the same validation
  seeds, so the 40 decisions are repeats of 2 comparisons, not 40
  independent tests. That is a proposal-diversity design weakness, disclosed.
- Duplicate queries: 0 in all arms. Surrogate Spearman ~0.42–0.50 as Stage 1
  (random's unbiased 0.498 is the honest figure for this simple model).
- Figure: `results/stage1b_figure.png` (cumulative in-band hits and hit rate
  vs queries, mean ± SD). Summary: `results/summary_stage1b_full.json`;
  per-seed metrics, policy log, query log in `results/` (`stage1b_` prefix).

## Failure cases and limitations
1. **RSI proposal mechanism too weak:** binary explore/exploit comparison →
   only 2 policy variants; no richer history analysis (which operators,
   positions, motif edits preceded in-band hits). Rollback correctly refused
   all of them — the safety rule works; the proposer doesn't (yet).
2. **Inheritance term still not helping** vs pure greedy ranking in this
   single context; evolution ≈ greedy − 0.09 pp. Pool-constrained evolution
   (similarity-selected measured sequences) is not literal
   mutation/recombination — unchanged limitation from Stage 1.
3. Simple 6-mer surrogate (Spearman ≈ 0.50) ignores motif grammar/position;
   in-band precision is surrogate-limited (~3% vs 1.55% prevalence).
4. Band rarity partly from label quantisation (disclosed §Setup); a
   continuous-label dataset (Vaishnav) will test target-seeking without it.
5. Validation reuses the same 3 seeds/pool for every proposal — decisions
   are correlated; a stronger design would rotate validation seeds.
6. Single context, retrospective only: nothing shows a designed promoter
   works in cells, and no transfer measured yet.

## What this teaches / next decision for Apon
The measurement machinery and objective are now sound: guided search doubles
in-band yield at equal budget, and rollback demonstrably protects against
non-improving policy changes. What is missing is (a) a proposer with real
diversity/history analysis, and (b) a context where policy adaptation has
something to adapt *to*. Recommendation: **Stage 2 = Vaishnav yeast
complex → defined medium transfer** (preregister first): policy learned/
updated in complex medium, tested in defined medium at equal budget with the
same in-band objective — the original candidate gap, where fixed policies
should degrade and RSI adaptation, if real, should show. In parallel,
strengthen the proposer (operator-level credit assignment) as a preregistered
change, not a post-hoc tweak. Apon chooses; explain-back checkpoint below
still gates Stage 2.

## Apon explain-back questions (still open; 11–13 added in Stage 1b preregistration)
1. Promoter vs enhancer — how do they differ?
2. What does an MPRA measure, and what exactly is the "label" here? Why does it cap at 17?
3. Motif vs motif grammar (order, spacing, orientation)?
4. Fitness landscape — why rugged/epistatic?
5. Surrogate prediction vs real measurement — why never mix them?
6. Evolution loop vs RSI loop — what does each improve? Why did RSI change nothing here?
7. Why equal query budgets?
8. Why rollback — and why did it fire every time in both runs, for different reasons?
9. What is transfer drop, and why wasn't it measured yet?
10. What can we not claim without wet-lab validation?
11. Why did maximising saturate but target-seeking not?
12. Why can a band containing 12% of the pool not separate methods?
13. What does rollback firing 40/40 prove — and not prove — about RSI?
