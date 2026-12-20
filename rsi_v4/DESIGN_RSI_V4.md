# RSI v4 Design — Context-Conditioned Genome Across Regimes

**Date:** 2026-12-20 · **Owner:** Apon Biswas (direction: context-conditioned
genome across regimes) · **Inputs:** `rsi_v2/RSI_V2_REPORT.md` (meta-learned
fixed genome ties greedy 6.12% vs 6.11% in Vaishnav transfer; meta-learning
+0.86 pp, shrinkage +0.19 pp, uncertainty/bandit/candidate-evolution did not
help), ChatGPT RSI-v2 critique (context-conditioned meta-learning ranked #1:
learn *when* strategies work, state must be computable at decision time,
falsification = compare vs best frozen policy from same campaigns),
DeepSeek reports as summarised in the v2 report (validation tax, calibration
before sharpness, regime matrix C1–C10, win bar vs Greedy-P/Thompson/UCB,
terminology discipline), `STAGE4_REPORT.md` (Gosai HepG2→K562/SK-N-SH,
greedy not beaten, strict rollback protects). External reports are input
only; every claim is tested locally. DeepSeek's unverified external numbers
are not used.

## 1. Idea in Apon's framing

Sequence → pattern → trait. RSI v2 learned one fixed *search pattern* (how
much to trust predicted patterns, inherit from revealed in-band parents,
avoid near-duplicate patterns in a batch). But the right search pattern
should depend on the campaign's situation: early vs late, surrogate
trustworthy vs miscalibrated, pool rich vs sparse, band narrow vs wide,
hits flowing vs drying up. RSI v4 evolves a **state → acquisition-parameter
map**: the genome no longer *is* the parameters, it is the rule that sets
them from campaign state. If conditioning is real, v4 must beat both greedy
and the v2 fixed genome across regimes, and must beat itself with shuffled
state. If a fixed genome matches it, conditioning adds nothing (ChatGPT
falsification criterion) and we say so.

## 2. State features (decision-time only, no hidden labels)

Computed before each batch from: revealed labels only, prior predictions
over the pool (labelled predictions), and known campaign constants
(budget, pool size, band). Hidden pool prevalence is **never** used;
prevalence is estimated from prior predicted P(band) mean and revealed
hit rate. 12 features, fixed transforms (no fitting on test):

1. remaining budget fraction (centred)
2. log recent hit-rate ratio vs prior-predicted band fraction
3. log cumulative hit-rate ratio vs prior-predicted band fraction
4. revealed calibration MAE / prior-mu IQR (centred, clipped)
5. revealed Spearman(mu, y) − 0.5 (0 until 50 revealed)
6. mean sigma / prior-mu IQR (clipped)
7. pool coverage (queried / pool size, scaled)
8. log2(band width / prior-mu IQR) (clipped)
9. log10(pool size) − 4.5
10. log10(budget) − 3.7
11. log10(prior-predicted band fraction / 0.02) (clipped)
12. revealed bias mean(y−mu) / prior-mu IQR (clipped), plus queried-set
    concentration ||mean sketch of queried|| as feature 13 if used — final
    list frozen in code `STATE_NAMES` and preregistration.

## 3. Conditioned genome (sparse, interpretable)

Eight acquisition parameters are conditioned; the rest stay at v2 champion
values (sigma_decay, unc_decay, calib_strength, resid_lam). Each parameter
depends only on a preregistered sparse subset of state features (23
coefficients total + 8 base values = 31 evolved numbers — deliberately
small, per DeepSeek winner's-curse arithmetic):

| Parameter | State inputs |
|---|---|
| sigma_scale | calibration MAE, revealed Spearman, remaining |
| unc_bonus | remaining, recent hit ratio, sigma level |
| a_inh (inheritance) | recent hit ratio, cumulative hit ratio, concentration |
| a_nov (novelty) | coverage, concentration, recent hit ratio |
| a_red (batch redundancy) | pool size, coverage, band width |
| explore_frac | remaining, recent hit ratio, calibration MAE |
| thompson | remaining, sigma level, revealed Spearman |
| target_offset (fraction of band width) | revealed bias, calibration MAE |

Positive parameters: exp(log-base + W·s), clipped to v2 bounds.
target_offset is in band-width units so the same genome transfers from
yeast (width 0.5) to Gosai (width 0.10). Base initialised at v2 champion;
zero-W individual = exactly v2 fixed genome (nested model, fair comparison).

## 4. Meta-learning across regimes (inner campaigns, complex medium only)

Inner campaigns sample regimes, paired across the population each
generation: pool size {8k sparse, 20k, 40k rich}, band half-width
{0.125 narrow, 0.25 standard, 0.5 wide} around 13.5, surrogate strength
(mu shrink {1.0, 0.75, 0.5} + added prediction noise {0, 0.8, 1.6}),
budget {1500, 2500, 4000}. Fitness = mean over paired configs of
(in-band rate − greedy rate on same config) − 1·SE − small L2 penalty on
W (shrinkage toward fixed genome). Population 20, generations 8, 6 paired
configs/generation, elitism + tournament + uniform crossover + Gaussian
mutation. Nested selection: top-5 on fresh set A2 re-evaluated on disjoint
set B (16 configs); champion = best set-B LCB. The champion is deployed
for the sealed test even if nested B does not favour it over the fixed
genome — this is a research test of conditioning, and nested results are
reported as diagnostics (no silent rollback that would make v4 ≡ v2).

## 5. Sealed test regimes (leave-regime/context-out)

Meta-training touches **only** Vaishnav complex-medium meta pool. Sealed
test: defined-medium regimes (transfer context never meta-trained) varying
richness/sparsity, surrogate strength, band width, budget; plus Gosai
K562 and SK-N-SH campaign pools with HepG2-dev prior (species + cell-type
transfer, never meta-trained). Exact matrix, seeds, budgets in
preregistration. This is a feasible subset of DeepSeek C1–C10 (no
mutation-allowed or diversity-scored cells: oracle is pool-constrained,
diversity is not the scored objective — disclosed).

## 6. Arms (equal budget, prior, surrogate, batch schedule per regime)

Greedy closeness · Greedy-P · UCB · RSI v2 fixed champion genome ·
**RSI v4 context-conditioned** · v4 shuffled-state ablation (state vector
components permuted by a fixed permutation — same parameter distribution,
destroyed state meaning) · v4 zero-state ablation (base genome only,
learned under conditioning training) · static-library oracle upper bound
(reporting only: per-regime best mean among a fixed library of static
genomes, selected on test — an upper bound, never a competitor).

Factorial attribution: meta-learning = v2 fixed vs hand/greedy baselines
(v2 report) and zero-state base vs champion base; conditioning = v4 vs
zero-state and v4 vs shuffled-state; evolution = policy-level (meta)
vs candidate-level (v2 report: candidate evolution diluted; not re-run).

## 7. Terminology honesty

Even if v4 wins, it is **meta-learned context-conditioned acquisition**
(policy-level evolution offline), not online recursive self-improvement:
the system does not modify its own search procedure during deployment.
Genuine RSI (second-order) remains a later, separately validated step.
