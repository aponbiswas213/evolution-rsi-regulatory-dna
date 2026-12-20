# Stage 2 Report — Vaishnav Medium Transfer + Stronger RSI Proposer

**Date:** 2026-12-20 · **Preregistration:** `PREREGISTRATION_STAGE2.md`
(written before running; only marginal label distributions inspected
beforehand) · **Status:** full preregistered primary run completed;
**null on the preregistered RSI success criterion** (RSI beat fixed evolution
but not greedy in transfer), with the stronger proposer demonstrably working
as a mechanism (320 distinct candidates, 3 adoptions) yet not enough to win.
Reverse direction (defined→complex) was **not run**. Nothing published.
No novelty or "ideal model" claim.

## Simple conclusion first
Transfer itself works: a surrogate prior + policy developed in complex
medium, frozen and tested on **sequence-disjoint** defined-medium promoters,
landed in the narrow band [13.25, 13.75] at **5.6–5.9%** for guided arms vs
**2.12%** random (pool prevalence 2.09%) — about **2.7× random** at equal
budget, with no defined label used in development or policy adoption.
But the ordering is the same lesson as Stage 1b: **greedy (5.91%) > RSI
(5.71%) > fixed evolution (5.64%) > random (2.12%)**. RSI's stronger proposer
generated 320 distinct candidate policies and adopted 3 of 40 rounds
(Stage 1b: 2 variants, 0/40), and RSI did edge fixed evolution
(+0.066 pp paired) — but it did not beat greedy, so the preregistered
criterion **failed**. The inheritance/diversity machinery still costs more
than it earns against pure predicted-closeness ranking with this surrogate.

## Setup (as preregistered)
- **Data:** Vaishnav et al. *Nature* 2022, Zenodo 4436477. Downloaded only:
  both `*_media_expression.h5` (expression only, no sequences — checked) and
  both training text files (sequences + labels), plus small README/test
  files. **All four MD5s verified against the record** (complex txt
  `4983ec72…`, defined txt `bd94100c…`, complex h5 `0f642b54…`, defined h5
  `9534956b…`). Licence not displayed on the record page; open-access
  research use with citation, no redistribution — flagged in preregistration.
- **Pools** (stride-sampled from full files, seed 20261220, exact/RC dedup,
  cross-pool disjoint, 27 bp segment-collider guard vs complex_dev):
  complex_dev 100,000 (band prevalence 1.21%), complex_val 24,783 (1.21%),
  complex_eval 99,016 (1.26%), defined_campaign 99,162 (2.09%),
  defined_test 24,787 (2.17%). 702 defined sampled sequences dropped as
  exact/RC overlaps with complex pools; segment colliders removed:
  val 217, eval 984, campaign 838, test 213. Manifest with SHA-256 hashes:
  `results/stage2_split_manifest.json`.
- **Band** [13.25, 13.75] both media (full-file prevalence complex 1.25%,
  defined 2.14%).
- **Phases per guided arm/seed:** D = development in complex_dev (10,000
  queries; RSI adapts, validated only on complex_val), W = frozen-policy
  within-complex eval, T = frozen-policy transfer to defined_campaign.
  Surrogate (same 6-mer ridge, predictions labelled) in W/T trained on
  Phase-D revealed complex labels (prior) + labels revealed so far in-phase.
  Random: W and T only, no prior. 10 matched seeds, batch 500, seed set 200.
- **Stronger proposer:** operator mixture (inherit/greedy/explore/diverse),
  per-operator EMA credit (in-band rate, target error), 8 distinct
  candidates per segment (credit-softmax ×3, single-operator boosts ×2,
  Dirichlet jitter ×2, parameter jitter ×1), equal-budget validation on
  complex_val (2,000 × 3 seeds, in-band rate), adopt best only if it beats
  current by > between-seed SD, else rollback. All logged.
- Smoke run passed first; full run 554 s. Code `code/stage2.py`,
  analysis `code/analyse_stage2.py`. Duplicate queries: 0.

## Results (mean ± SD, 10 seeds, real revealed labels)
### Transfer phase T — defined medium (primary)
| Arm | **In-band @10k (primary)** | Mean \|label−13.5\| | Queries to 100 in-band | In-band @2,000 |
|---|---|---|---|---|
| Random | 2.12% ± 0.15% | 4.765 ± 0.022 | 4,876 ± 453 | 1.99% |
| Greedy | **5.91% ± 0.07%** | **1.205 ± 0.014** | 2,147 ± 90 | 4.60% |
| Evolution (fixed) | 5.64% ± 0.09% | 1.275 ± 0.028 | **2,067 ± 93** | **4.81%** |
| Full RSI | 5.71% ± 0.13% | 1.258 ± 0.025 | 2,094 ± 88 | 4.71% |

Paired per-seed: RSI − evolution = **+0.066 pp** (SD 0.105; 7/10 seeds
positive); RSI − greedy = **−0.209 pp** (SD 0.166; 0/10 positive).
**Preregistered success criterion: FAILED (null)** — RSI did not beat both
fixed-policy controls. Evolution/RSI reach 100 in-band slightly sooner than
greedy (early inheritance helps), then greedy's precision wins by 10k.

### Development D and within-medium W (complex)
| Arm | D in-band @10k | W in-band @10k | W mean \|err\| |
|---|---|---|---|
| Random | — | 1.25% ± 0.11% | 4.568 |
| Greedy | 2.19% ± 0.06% | 2.55% ± 0.15% | 1.735 |
| Evolution | 2.25% ± 0.06% | 2.61% ± 0.18% | 1.745 |
| RSI | 2.25% ± 0.04% | 2.61% ± 0.12% | 1.736 |

**Transfer drop (W − T) is negative for every arm** (greedy −3.37 pp,
evolution −3.03, RSI −3.10, random −0.87) — not because transfer is free,
but because the same absolute band is ~1.7× more prevalent in defined
medium (2.09% vs 1.26% pool prevalence) and the defined labels are
somewhat easier for this surrogate. Prevalence-normalised lift vs random:
within-complex greedy 2.05× / evolution 2.10× / RSI 2.09×;
defined greedy 2.80× / evolution 2.67× / RSI 2.70×. By that fairer measure
there is **no visible transfer penalty** — the complex prior carries over.
Prior-only surrogate (trained only on Phase-D complex labels) predicts
defined_test at Spearman **0.59–0.61** by arm; after the transfer campaign
0.62–0.66 (random arm, defined-only training: 0.653 — the prior does not
beat simply learning defined medium directly at this budget; its value is
early-campaign guidance, visible in @500/@2,000 rates).

### RSI proposer behaviour
- **40 proposal rounds, 320 candidates, all 320 distinct** (Stage 1b: 2
  variants total). **3 rounds adopted** (seeds 1005, 1007, 1009; two
  Dirichlet-jitter candidates, one best-operator boost), 37 rolled back.
  Mean best-candidate validation margin was only +0.039 pp vs a mean
  adoption threshold (between-seed SD) of 0.110 pp — most candidates are
  genuinely near-equivalent on validation, so rollback mostly fires
  correctly, not from saturation.
- Adopted policies all shifted weight toward `greedy` and away from
  `diverse`/`explore` — the system independently moved toward what wins.
- Operator credit at end of development (typical): inherit and explore
  highest in-band EMA (~2.4–2.9%), greedy similar rate but higher target
  error, diverse lowest rate/highest error — diversity as implemented
  (penalise similarity to queried) does not pay in this landscape.
- 7 of 10 seeds never adopted: their frozen policy = default = fixed
  evolution, so RSI−evolution differences come from 3 seeds plus
  development-trajectory differences in the prior. Disclosed: the +0.066 pp
  edge is small and seed-concentrated.

## Failure cases and limitations
1. **Greedy still wins.** Inheritance + exploration + diversity dilute pure
   closeness ranking once the surrogate is decent. RSI adapts the mixture
   in the right direction but validation (2,000 queries, ~1.2% prevalence
   → ~35 in-band hits per validation campaign) is too noisy to certify
   small improvements; threshold rarely met.
2. **Transfer drop confounded by band prevalence** differing across media;
   prevalence-normalised lift is the interpretable measure (reported above).
   A prevalence-matched band per medium would be a cleaner future design —
   but changes the trait definition; preregister either way.
3. Pool-constrained evolution, not literal mutation/recombination (unchanged
   since Stage 1). 6-mer ridge surrogate (Spearman ~0.6 cross-medium)
   ignores motif grammar/position; in-band precision is surrogate-limited.
4. Stride sampling assumes file order is effectively random (head label
   mean matched full marginal; pool means/prevalences match full-file
   marginals closely). Validation reuses same 3 seeds/pool every round —
   correlated decisions. Validation label access is extra complex-medium
   measurement not counted in campaign budgets (disclosed, as Stage 1/1b).
5. Single species, episomal reporter, retrospective only. Nothing shows a
   designed promoter works in cells or improves biomanufacturing.
6. Reverse direction (defined→complex) not run; licence not displayed on
   record (flagged).

## What this teaches / next decision for Apon
The candidate gap is now measured, not hypothetical: policy + surrogate
prior transfer across media at ~2.7× random with sequence-disjoint pools,
and a credit-assignment proposer with real diversity adopts occasionally
and moves the right way — but neither evolution nor RSI beats greedy
target-seeking with a 6-mer surrogate, in either medium. The bottleneck
has moved: it is now **surrogate quality and validation noise**, not
objective saturation or proposer diversity. Options:
(a) **Gosai human cell-type transfer** (Stage 3 as planned) — same design,
harder/more valuable context, specificity objective;
(b) **surrogate upgrade** (position-aware CNN / motif-grammar features)
then re-test whether evolution/RSI can beat greedy when predictions sharpen;
(c) **proposer/validation iteration** (larger validation budget, rotated
validation seeds, prevalence-matched bands).
Recommendation: (b) first on Vaishnav (cheap, data in hand), because if
greedy still wins with a strong surrogate, the RSI premise needs rethinking
before scaling to human data. Apon chooses. Explain-back checkpoint below
still open.

## Apon explain-back questions (13 previous still open; added)
14. Why did we make pools sequence-disjoint across media instead of using
    the same sequences measured in both? What leak would pairing allow?
15. Why is transfer drop negative here, and why is lift-vs-random fairer?
16. RSI adopted 3/40 — why is that more informative than Stage 1b's 0/40?
17. Why does greedy keep beating evolution/RSI? What would have to change
    for inheritance/exploration to pay?
18. The prior-only surrogate predicts defined medium at Spearman ~0.6 —
    what does that say about motif patterns shared across media?

## Files
`PREREGISTRATION_STAGE2.md`, `code/stage2.py`, `code/analyse_stage2.py`,
`results/stage2_figure.png`, `results/summary_stage2_full.json`,
`results/metrics_stage2_full.json`, `results/policy_log_stage2_full.json`,
`results/query_log_stage2_full.csv`, `results/stage2_split_manifest.json`,
data in `data/vaishnav/` (not redistributed).
