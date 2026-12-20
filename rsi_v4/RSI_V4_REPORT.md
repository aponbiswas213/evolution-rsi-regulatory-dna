# RSI v4 Report — Context-Conditioned Genome Across Regimes

**Date:** 2026-12-20 · **Design:** `DESIGN_RSI_V4.md` ·
**Preregistration:** `PREREGISTRATION_RSI_V4.md` (both before meta/test
runs; plumbing smoke disclosed, no design change from it).
**Status:** full run completed — meta-evolution 111 s, sealed test
580 campaigns 345 s (3 workers, shared VM). Nothing published/submitted.

## Simple conclusion first

**Context conditioning learned something real, but RSI v4 did not beat
greedy overall and clearly lost to the RSI-v2 fixed genome.** Pooled
paired across 58 regime×seed cells: v4 − greedy **+0.010 pp**
(95% CI [−0.078, +0.100], tie), v4 − v2-fixed **−0.222 pp**
(CI [−0.310, −0.137]). Preregistered gates G-A/G-B/G-C/G-D **failed**;
only G-E (conditioning attribution) passed: v4 beat shuffled-state by
**+1.127 pp** (CI [+0.654, +1.653]) and zero-state base by +0.096 pp
(CI includes 0). ChatGPT +1 pp lower-CI gate and DeepSeek >2 pp bar:
not met. Honest verdict: **state→parameter conditioning is not noise —
destroying state meaning destroys performance — but the learned
conditioning generalises worse than one good fixed genome.** This is
meta-learned context-conditioned acquisition, not online RSI.

Where v4 genuinely helped: **weak-surrogate regime** (v4 5.456% vs
greedy 5.143%, v2 5.120%; paired +0.31/+0.34 pp, 8/8 seeds) and
sparse pool (tie v2, +0.095 pp vs greedy). Where it hurt:
greedy-favourable T1 (−0.350 pp vs greedy, 0/8), narrow band
(−0.274 pp), Gosai K562 (−0.312 pp), low budget vs v2 (−0.525 pp).
Conditioning appears to buy robustness when the surrogate is weak and
pay for it when the surrogate is already good — ChatGPT Scenario E
pattern, at small magnitude.

## Results (sealed regimes, in-band % mean ± SD)

| Regime | Greedy | Greedy-P | UCB | v2 fixed | **v4** | v4 shuffled | v4 zero-state | Static oracle bound* |
|---|---|---|---|---|---|---|---|---|
| T1 greedy-favourable (10k) | 6.100±0.052 | 6.006±0.104 | 5.808±0.099 | **6.126±0.043** | 5.750±0.058 | 5.425±0.042 | 6.226±0.075 | v2 6.126 |
| T2 sparse pool (2.5k) | 5.510±0.351 | 5.495±0.351 | 5.360±0.407 | 5.600±0.286 | 5.605±0.315 | 5.360±0.462 | **5.625±0.276** | v2 5.600 |
| T3 weak surrogate (10k) | 5.143±0.113 | 5.502±0.069 | 4.975±0.073 | 5.120±0.118 | 5.456±0.086 | 5.146±0.136 | 5.117±0.107 | Greedy-P 5.502 |
| T4 wide band (10k) | 51.565±0.241 | 52.039±0.201 | 49.635±0.361 | **52.486±0.111** | 51.985±0.161 | 46.008±0.127 | 50.436±0.196 | v2 52.486 |
| T5 narrow band (10k) | 3.553±0.063 | 3.499±0.061 | 3.400±0.067 | **3.568±0.047** | 3.279±0.033 | 3.000±0.059 | 3.551±0.048 | v2 3.568 |
| T6 low budget (2.5k) | 5.655±0.321 | 5.385±0.360 | 5.020±0.352 | **6.150±0.398** | 5.625±0.194 | 4.905±0.315 | 5.815±0.387 | v2 6.150 |
| T7 Gosai K562 (5k) | 2.588±0.157 | 2.588±0.157 | 2.588±0.157 | 2.636±0.160 | 2.276±0.102 | 2.244±0.342 | **2.648±0.225** | v2 2.636 |
| T8 Gosai SK-N-SH (5k) | 2.780±0.234 | 2.780±0.234 | 2.780±0.234 | **2.988±0.076** | 2.932±0.101 | 2.456±0.065 | 2.936±0.062 | v2 2.988 |

Yeast n=8 seeds, Gosai n=5. *Static oracle bound = per-regime best mean
among {v2, hand, explore, inherit, Greedy-P}, selected on test —
reporting-only upper bound, not a competitor. Note v4 zero-state beat
the bound in T1/T2/T7 (its base genome was learned during conditioning
training, not in the static library).

Pooled paired (58 cells, bootstrap CI): v4−greedy +0.010 pp
[−0.078,+0.100]; v4−Greedy-P −0.045 [−0.112,+0.024]; v4−UCB +0.469
[+0.261,+0.695]; v4−v2 −0.222 [−0.310,−0.137]; v4−shuffled +1.127
[+0.654,+1.653]; v4−zero +0.096 [−0.062,+0.269]. Pooled pp is dominated
by wide-band scale; per-regime table is the primary read.
**Independent verification** (`code/analyse_verify.py`): all 580
campaigns recomputed from query ledger + pool labels, max diff 0.0,
duplicates 0, every campaign exactly at budget.

## Gates (preregistered)

- G-A beat greedy and v2 pooled: **FAIL** (tie greedy, lose v2).
- G-B practical margin (+0.30/+0.20 pp): **FAIL**.
- G-C majority regimes: **FAIL** (4/8 vs greedy, 2/8 vs v2).
- G-D no catastrophe T1 (≥−0.30 pp): **FAIL** (−0.350 pp).
- G-E conditioning attribution: **PASS** (shuffled +1.127 pp; zero
  +0.096 pp, CI includes 0 — pass on point estimate as preregistered,
  weak on zero-state).
- ChatGPT +1 pp lower-CI / DeepSeek >2 pp: **FAIL**.

## What the genome learned (and why it backfired in good regimes)

Nested inner validation looked promising: champion +0.841 pp vs greedy
on set B (v2 fixed +0.161 pp) — then sealed transfer shrank it to a tie.
Champion base: sigma_scale 0.52, unc_bonus 0.12, a_inh 0.17, a_nov 0.10,
a_red 0.47, explore/thompson ≈0, target_offset −0.35 band-widths.
Largest W: sigma_scale←remaining **−1.50** (bound), sigma_scale←revealed
Spearman −0.999, unc_bonus←remaining −0.641, target_offset←bias −0.613,
a_red←band-width +0.597, a_inh←concentration −0.556.

Parameter trajectories show the failure mode plainly: **sigma_scale
saturates from 0.4 (first batch) to 2.5 (last batch) in every regime**,
unc_bonus rises late (0.055→~0.24), a_inh and a_red are driven to 0.
The system learned "flatten P(band) and explore more as budget runs
out" — the opposite of the textbook explore-early/exploit-late. That
helps when predictions are weak/wide (T3/T4: flattening avoids
over-trusting a bad surrogate) and hurts when predictions are sharp and
the band narrow (T1/T5/T7: flattening throws away ranking signal).
Likely cause, disclosed as interpretation: inner fitness was pp
difference vs greedy averaged over regimes, so wide-band configs
(large pp scale) dominated selection; inner budgets (1.5–4k) also
differ from sealed 10k campaigns, so the remaining-budget state
trajectory extrapolates. State conditioning overfit the inner regime
mixture — a regime-level winner's curse, cousin of Stage 3's.

Factorial attribution: meta-learning (v2 report +0.86 pp; here zero-state
base learned under conditioning training is itself strong, best/tied in
T1/T2/T7) > conditioning (+0.096 pp over zero, +1.127 over shuffled —
state meaning matters, net gain over best static ≈0) > candidate
evolution (not re-run; v2: dilutes). Policy-level evolution works;
conditioning on top of it does not yet pay.

## Limitations

- Inner regime mixture ≠ sealed mixture; pp-fitness scale bias toward
  wide bands (diagnosed above, not fixed post-hoc).
- Gosai sigma constant (HepG2-val residual SD 0.912; val Spearman
  0.487, K562 prior Spearman 0.379, SK-N-SH 0.440 reporting-only) —
  uncertainty state feature uninformative in human regimes; Greedy-P =
  greedy there because constant sigma makes P(band) monotone in closeness.
- 8/5 seeds, retrospective oracle, pool-constrained, hashed surrogate
  (absolute rates not comparable to Stage 3/4 full-feature runs).
- Shuffled-state ablation destroys state meaning but also pushes
  parameters to extremes; +1.127 pp overstates pure conditioning value.
  Zero-state is the cleaner comparator (+0.096 pp, NS).
- No mutation-allowed/diversity-scored regimes (oracle constraint,
  preregistered subset of DeepSeek C1–C10).

## Manuscript implication

Strengthens the negative-result manuscript with a mechanism result:
even context-conditioned meta-learning — the external critiques' top
recommendation — does not beat a fixed meta-learned genome or greedy
overall, though it wins under weak surrogates. The defensible claim
narrows further: meta-learned acquisition ≈ greedy; conditioning helps
only in degraded-surrogate regimes; regime-mixture overfitting is the
new binding constraint. Do not claim powerful RSI.

## Next ranked steps

1. **Regime-normalised inner fitness** (diff divided by greedy rate or
   band prevalence per config) + inner budgets matched to deployment;
   re-test conditioning — directly targets diagnosed flaw.
2. **Constrain sigma_scale trajectory** (bound W on remaining, or
   monotone explore-early prior) as preregistered ablation.
3. **Weak-surrogate specialist**: condition only on surrogate-quality
   state (revealed Spearman/calibration), freeze rest at v2 champion —
   smallest conditioning that captures T3 win.
4. Stronger surrogate re-test (Stage-3 regime question) with v2/v4.
5. Second-order meta-genome (genuine RSI) only after 1–3.
6. Explain-back checkpoint (still open) before any submission claim.

## Files
`DESIGN_RSI_V4.md`, `PREREGISTRATION_RSI_V4.md`, `code/rsi_v4.py`,
`code/analyse_verify.py`, `results/meta_evolution.json`,
`results/test_metrics_full.json` (ledger+state/param logs),
`results/summary_full.json`, `results/rsi_v4_figure.png`,
`results/gosai_prepared.npz`, logs in `results/`.
Figure: `results/rsi_v4_figure.png`.
