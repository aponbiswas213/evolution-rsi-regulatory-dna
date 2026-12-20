# RSI v2 Report — Meta-Learned Policy Genome vs Greedy (Vaishnav Transfer)

**Date:** 2026-12-20 · **Design:** `DESIGN_RSI_V2.md` (+ §8 external-critique
merge) · **Preregistration:** `PREREGISTRATION_RSI_V2.md` +
`PREREGISTRATION_AMENDMENT_V3.md` (both before meta/test results; a
2,000-query plumbing smoke on seed 1000 was run and is disclosed — no
design change was made from it). **Status:** full run completed
(12 arms × 10 seeds × 10,000 queries; prepare 955 s, meta-evolution
560 s, test 504 s on shared VM). Stage 4 untouched. Nothing published.

## Simple conclusion first

**RSI finally stopped losing to greedy — but it did not beat it in any
practical sense.** Transfer in-band @10k: RSI v2 **6.12% ± 0.04** vs
greedy **6.11% ± 0.05** (paired **+0.009 pp**, 95% CI [−0.053, +0.071],
6/10 seeds positive — a statistical tie). The preregistered literal
criterion (paired mean > 0 vs greedy *and* UCB-greedy) is technically met
(RSI v2 − UCB = +0.175 pp, CI [0.048, 0.302]), but ChatGPT's +1 pp
lower-CI gate and DeepSeek's >2 pp bar are **not** met. Honest verdict:
**meta-learned acquisition is now competitive with greedy and clearly
beats every weaker baseline; it is not yet "powerful" in the sense of
dominating greedy.** Terminology per both external critiques: this is
meta-learned evolutionary acquisition, evidence-ladder rung "beats
P(hit)-greedy / UCB / static genome / RSI v1, ties closeness greedy".

## Results (defined medium, real revealed labels, equal 10k budget)

| Arm | In-band @10k | Mean \|err\| | Q to 100 | @2,000 |
|---|---|---|---|---|
| Random | 2.12% ± 0.19 | 4.774 | 4,782 | 2.09% |
| **Greedy (closeness)** | **6.11% ± 0.05** | 1.164 | 1,815 | 5.46% |
| UCB-greedy | 5.94% ± 0.15 | 1.302 | 2,236 | 4.37% |
| Greedy-P (P(band)) | 5.85% ± 0.03 | **1.137** | 1,942 | 5.08% |
| Fixed evolution | 5.54% ± 0.08 | 1.353 | 1,944 | 5.14% |
| RSI v1 (strict adoption) | 5.61% ± 0.17 | 1.354 | 1,944 | 5.14% |
| **RSI v2 (meta-evolved genome)** | **6.12% ± 0.04** | 1.139 | 1,739 | **5.77%** |
| RSI v3 bandit (DeepSeek) | 5.64% ± 0.07 | 1.304 | 1,978 | 5.04% |
| Factorial hybrid (genome+evo) | 5.88% ± 0.07 | 1.238 | 1,778 | 5.73% |
| Ablation: no meta-learning | 5.26% ± 0.06 | 1.691 | 2,301 | 4.27% |
| Ablation: no uncertainty | **6.15% ± 0.07** | 1.140 | **1,728** | **5.88%** |
| Ablation: no shrinkage | 5.93% ± 0.08 | 1.166 | 1,867 | 5.35% |

Paired RSI v2 differences: vs greedy +0.009 pp (tie), vs UCB +0.175 pp,
vs fixed evolution +0.584 pp (10/10), vs RSI v1 +0.507 pp (10/10).
Duplicates 0 all arms. Oracle upper bound @10k in this pool = 20.71%
(2,071 in-band sequences exist); greedy reaches 29% of oracle — headroom
exists, search is not pool-saturated (ChatGPT Rec. 1 diagnostic).
Absolute rates are **not comparable to Stage 3** (greedy 6.81% there):
different surrogate (hashed 1,536-dim, cross-fitted Spearman 0.723 on
meta, residual-128 in-campaign update vs full refits) given identically
to all arms here; comparison is within-experiment only.

## What actually worked (ablation attribution)

1. **Meta-learning over inner campaigns: +0.86 pp** (6.12 vs 5.26 hand
   genome). This is the big win. Policy population inner-campaign fitness
   rose generation 0→13 (best 2.61%→~2.99%, median 2.27%→2.84%);
   champion confirmed on nested set B at 2.97% vs greedy-equivalent
   genome 2.55% — nested validation did not collapse the gain, unlike
   Stage 3's winner's curse.
2. **Shrinkage/nested selection: +0.19 pp** (6.12 vs 5.93 no-shrinkage).
   Direct evidence the Stage-3 diagnosis was right and the fix works.
3. **Calibration before sharpness (DeepSeek):** fold-disagreement sigma
   was again uninformative (ρ=0.016 vs |error|); nonlinear binned
   recalibration + residual-variance sigma model (ρ=0.23) improved
   held-out meta static ranking 2.88%→3.00% and MAE 2.405→2.302.
   But note ablation 4:
4. **Uncertainty terms did not help in transfer:** no-uncertainty
   ablation (constant sigma, no bonus/Thompson/explore) scored 6.15%,
   nominally above full RSI v2. Sigma(x) learned in complex medium does
   not transfer its ranking value to defined medium, or the champion's
   small uncertainty weights are noise. Either way: uncertainty is not
   the active ingredient here.
5. **Bandit meta-controller (DeepSeek v3) lost:** 5.64%. Allocation
   converged sensibly (71.6% Greedy-P, 15.4% PoolEvo, 8.6% Thompson,
   3.3% UCB, 1.1% RandomDiv) but every non-Greedy-P strategy is weaker
   than closeness greedy in transfer, so adaptive allocation pays an
   exploration tax with nothing to buy. Bandit helps only if some
   strategy actually beats the incumbent in some regime — none did.
6. **Candidate evolution still dilutes:** fixed evolution 5.54%, hybrid
   5.88% (between genome and evolution — interaction negative), RSI v1
   strict adoption adopted 11/40 and still only 5.61%.

## Champion genome and what it means

sigma_scale 0.40 (bound), sigma_decay 1.11, unc_bonus 0.08, unc_decay
3.32, a_inh 0.47, a_nov 0.38, a_red 0.41, explore_frac 0.00, thompson
0.03, calib_strength 0.43, resid_lam 26.0, target_offset −0.01.
Interpretation: selection sharpened P(band) (small sigma scale = trust
the calibrated mean, rank almost by calibrated closeness), kept moderate
inheritance + novelty + within-batch redundancy terms, killed explicit
exploration/Thompson, and heavily regularised residual updates
(don't chase campaign noise). In Apon's framing: the winning search
pattern is "exploit calibrated pattern→trait predictions, stay near
revealed in-band parents, don't fill a batch with near-duplicate
patterns, adapt aim slowly." That is a *learned* conclusion, not a
hand-set one — the hand genome with more exploration scored 5.26%.

## Acceptance gates (ChatGPT Part VIII / DeepSeek)

G0 integrity ✓ (ledger saved, duplicates 0, equal budgets/prior).
G1 beats strongest non-RSI comparator: **tie** with greedy, beats
Greedy-P/UCB. G2 practical effect >+1 pp lower CI ✗ (+2 pp DeepSeek ✗).
G3 online > frozen: not tested (v2 is frozen meta-learned; v1 online
adaptation was worse). G4 > bandit ✓ (6.12 vs 5.64) — but bandit was
weak. G5 evolution contribution: policy-level evolution ✓ (+0.86 pp
meta-learning ablation), candidate-level evolution ✗. G7 transfer ✓
(policy developed in complex, tested defined, no defined labels in
development). G8 cost: meta-training 560 s + prepare 955 s disclosed;
no test-budget validation tax. G9 provenance ✓ (logs, ledger, genomes).

## Failure cases / limitations

- Tie with greedy is the headline limit; 10 seeds, one transfer
  direction, one species/reporter, retrospective oracle only.
- Hashed-feature surrogate weaker than Stage-3 full features; regime may
  differ with a sharper surrogate (Stage 3: sharper helped greedy most).
- Inner campaigns use cross-fitted mu/sigma and pool subsamples of the
  meta pool — simulation-to-transfer gap remains (inner champion edge
  +0.42 pp over Greedy-P genome shrank to +0.27 pp vs Greedy-P and
  +0.01 vs closeness greedy in transfer).
- Sigma(x) transfer failure (ablation 4) not yet diagnosed per-motif.
- Information-gain secondary metric (final defined_test Spearman) was
  not computed — final surrogate state not saved; disclosed gap.
- DeepSeek's cited external numbers remain unverified and unused.

## Next iterations, ranked

1. **Stronger surrogate + same meta-learning** (full features/CNN-class,
   refit updates): test whether meta-learned policy keeps parity when
   greedy sharpens — the Stage-3 regime question.
2. **Context-conditioned genome** (ChatGPT top recommendation): genome
   conditioned on context features (surrogate quality, sigma
   distribution, estimated prevalence) meta-learned across varied inner
   contexts (bands, budgets, pool sizes — DeepSeek regime matrix).
3. **Drop/repair uncertainty**: either context-adaptive sigma
   recalibration in-campaign or remove uncertainty terms (ablation says
   simpler is better here); diagnose sigma transfer by motif/GC.
4. **Literal sequence generation** (motif-level operators, surrogate-
   screened internal evolution): the one regime where both external
   reports agree evolution should finally beat pool-greedy — needs
   oracle-reality-gap guardrails.
5. **Second-order meta-genome** (genuine RSI per DeepSeek): policy that
   modifies inner-campaign design/selection itself, validated nested.
6. Gosai human transfer of the frozen champion (Stage 4 context) once
   Apon chooses — sealed outer context test.

## Files
`DESIGN_RSI_V2.md`, `PREREGISTRATION_RSI_V2.md`,
`PREREGISTRATION_AMENDMENT_V3.md`, `code/rsi_v2.py`, `code/common.py`,
`code/update_prepared.py`, `code/analyse.py`,
`results/meta_evolution.json`, `results/test_metrics_full.json`,
`results/summary_full.json`, `results/query_ledger_full.npz`,
`results/rsi_v2_figure.png`, logs in `results/`.
