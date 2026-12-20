# Stage 3 Report — Surrogate Upgrade, Re-test RSI vs Greedy

**Date:** 2026-12-20 · **Preregistration:** `PREREGISTRATION_STAGE3.md`
(written before the campaign; surrogate selection screen on complex_dev
internal split disclosed there) · **Status:** full preregistered run
completed (10 seeds × 10,000 queries/phase, 5,149 s); **null on the
preregistered RSI success criterion — and RSI got worse, not better.**
Nothing published. No novelty or "ideal model" claim.

## Simple conclusion first
The surrogate upgrade worked exactly as hoped, and it made greedy win by
*more*. Held-out complex Spearman rose **0.599 → 0.741**; every guided arm
gained ~+0.8–0.9 pp transfer in-band rate vs Stage 2. But ordering in
transfer: **greedy 6.81% > fixed evolution 6.42% > RSI 6.33% > random
2.12%**. RSI now trails *both* controls (paired RSI−greedy **−0.480 pp**,
0/10 seeds positive; RSI−evolution **−0.095 pp**, 2/10 positive), so the
criterion **failed**. Sharper predictions reward pure closeness ranking;
inheritance/exploration/diversity dilution costs more, not less. Also,
loosening validation adoption (23/40 rounds adopted vs 3/40 in Stage 2)
did not help transfer — consistent with winner's-curse overfitting to
validation campaigns: adopted margins were small and did not generalise
across medium.

## Surrogate benchmark (preregistration §3)
Train 10,000 complex_dev (seed-0 split); Spearman vs real labels:

| Model | Held-out complex_dev | complex_eval | defined_test (reporting) |
|---|---|---|---|
| Old 6-mer ridge λ=10 (Stage 2) | 0.599 | 0.597 | 0.659 |
| Old 6-mer λ=0.03 | 0.730 | 0.729 | 0.768 |
| New features λ=0.1 | 0.742 | 0.741 | 0.781 |
| **New λ-ensemble (Stage 3)** | **0.741** | **0.740** | **0.780** |

New features = 5-mer + 6-mer counts + position-binned 5-mers (8 bins),
13,312 features; ensemble λ ∈ {0.03, 0.1, 0.3}. Most of the gain was
fixing over-regularisation (λ=10 on frequency-scaled features), the rest
position-aware features. Ensemble-SD uncertainty was **uninformative**
(Spearman vs |error| ≈ −0.01 to −0.04) — reported, not used for selection.
No CNN: this VM has numpy/scipy only and the surrogate refits every batch;
stated in preregistration. Fit ≈0.65 s at 10k train.
(`results/surrogate_benchmark_stage3.json`)

## Setup (as preregistered)
Identical to Stage 2 except surrogate and validation: same Vaishnav pools
(sequence-disjoint), band [13.25, 13.75], phases D→W→T, four arms, 10
matched seeds, 10,000 queries/phase, batch 500, Stage 2 proposer
(8 distinct candidates/round, operator credit). Validation: 4,000 queries
× 4 paired seeds, rotating seed base by round, adopt if mean paired margin
> 1× paired SE and > 0.02 pp. No defined label in development/selection/
adoption. Smoke passed first (validation path separately exercised).
Duplicate queries: 0.

## Results (mean ± SD, 10 seeds, real revealed labels)
### Transfer phase T — defined medium (primary)
| Arm | **In-band @10k** | Mean \|label−13.5\| | Queries to 100 | @500 | @2,000 |
|---|---|---|---|---|---|
| Random | 2.12% ± 0.15% | 4.765 | 4,876 | 2.02% | 1.99% |
| Greedy | **6.81% ± 0.14%** | **1.157** | **1,624** | **5.08%** | **6.28%** |
| Evolution (fixed) | 6.42% ± 0.12% | 1.281 | 1,878 | 4.08% | 5.31% |
| Full RSI | 6.33% ± 0.11% | 1.271 | 1,823 | 4.10% | 5.62% |

Paired: RSI−greedy **−0.480 pp** (SD 0.207, 0/10 positive);
RSI−evolution **−0.095 pp** (SD 0.183, 2/10 positive).
**Preregistered success criterion: FAILED (null).**
Vs Stage 2 transfer: greedy 5.91→6.81, evolution 5.64→6.42, RSI
5.71→6.33, random unchanged 2.12 (same seeds/pools — sanity check passes).
Lift vs random ≈3.2× greedy, 3.0× evolution/RSI.

### Development D and within-medium W (complex)
| Arm | D in-band | W in-band | W mean \|err\| |
|---|---|---|---|
| Random | — | 1.25% ± 0.11% | 4.568 |
| Greedy | 2.68% ± 0.09% | 3.25% ± 0.07% | 1.547 |
| Evolution | 2.64% ± 0.09% | 3.12% ± 0.06% | 1.643 |
| RSI | 2.67% ± 0.11% | 3.15% ± 0.08% | 1.646 |

Prior-only surrogate (Phase-D complex labels) predicts defined_test at
Spearman 0.742 (greedy prior) / 0.749 (evolution/RSI prior), up from
0.59–0.61 in Stage 2. Post-campaign defined-test Spearman 0.765–0.786
(random arm highest, 0.786 — learning defined directly still beats the
prior at this budget; prior value is early-campaign guidance).
Transfer drop raw negative again (band prevalence higher in defined);
prevalence-normalised lift shows no transfer penalty, as Stage 2.

### RSI proposer / validation behaviour
40 rounds, 320 distinct candidates, **23 adopted** (Stage 2: 3) under the
larger validation + paired-SE rule; mean best margin +0.072 pp, mean
paired SE 0.065 pp. Adopted policies were heterogeneous (some toward
inherit/explore, some toward greedy; diverse weight usually shrank).
Within-complex, RSI edged fixed evolution (W 3.15 vs 3.12%); in transfer
it fell behind both controls. Interpretation, stated as hypothesis not
proof: with margins this small relative to validation noise, adopting
23/40 mostly chases validation-campaign luck (winner's curse), and
complex-medium validation gains do not transfer. Stage 2's stricter rule
(3/40) produced a better transfer RSI. Validation-noise reduction by
size alone was insufficient; the adoption statistic needs shrinkage /
stronger evidence, or validation on a metric closer to transfer.

## Failure cases and limitations
1. **Greedy wins bigger with a better surrogate.** The evolution/RSI
   premise — inheritance/exploration pays — is not supported in this
   landscape/objective at any surrogate quality tested. This is now a
   three-stage consistent finding (1b, 2, 3), not a tuning accident.
2. **Validation overfitting:** looser adoption hurt. Margins ~0.07 pp are
   within noise; no multiple-comparison correction across 8 candidates.
3. Pool-constrained evolution, not literal mutation/recombination
   (unchanged). Linear surrogate; motif interactions only via k-mer
   position bins. Ensemble uncertainty uninformative.
4. Same confounds as Stage 2: band prevalence differs across media;
   stride sampling; validation labels extra complex measurement;
   single species, episomal reporter, retrospective only. Reverse
   direction not run. Licence not displayed on Zenodo record (flagged).
5. Runtime 5,149 s (vs Stage 2 554 s) — ensemble refits + larger
   validation; compute cost of RSI machinery is itself a finding.

## What this teaches / next decision for Apon
Surrogate quality was a real bottleneck for *absolute* performance
(+0.14 Spearman, +0.9 pp in-band) but not for the *RSI-vs-greedy*
question: sharpening predictions strengthens greedy most. Options:
(a) **Gosai human cell-type transfer** with the upgraded surrogate —
test whether specificity objectives (where exploration/diversity might
matter) behave differently; (b) **proposer/validation rethink** —
shrinkage adoption, candidate-count correction, or RSI over a different
policy space (e.g. acquisition function / batch composition rather than
operator mixture); (c) **manuscript package** — three preregistered
stages, clean nulls, transfer + surrogate findings are already a coherent
methods story; write it up before more stages.
Recommendation: (c) outline first while results are fresh, then (a) if
Apon wants the human context. Explain-back checkpoint remains open.

## Apon explain-back questions (18 previous still open; added)
19. Why did a better surrogate make greedy win by more, not less?
20. Stage 3 adopted 23/40 proposals, Stage 2 only 3/40 — why did more
    adoption produce a worse transfer RSI? What is winner's curse?
21. Most surrogate gain came from λ, not new features — what does λ do,
    and why was λ=10 wrong for frequency-scaled features?
22. Ensemble uncertainty correlated ~0 with error — why, and what would
    a real uncertainty estimate need?

## Files
`PREREGISTRATION_STAGE3.md`, `code/stage3.py`, `code/benchmark_stage3.py`,
`code/analyse_stage3.py`, `results/surrogate_benchmark_stage3.json`,
`results/stage3_figure.png`, `results/summary_stage3_full.json`,
`results/metrics_stage3_full.json`, `results/policy_log_stage3_full.json`,
`results/query_log_stage3_full.csv`, `results/inband_curves_stage3_full.npz`.
