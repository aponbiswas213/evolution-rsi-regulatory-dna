# Tables — verified against results JSON (2026-12-20)

All values mean ± SD over 10 seeds unless stated. Sources:
Stage 1 `results/summary_full.json`; Stage 1b `results/summary_stage1b_full.json`;
Stage 2 `results/summary_stage2_full.json`; Stage 3 `results/summary_stage3_full.json`;
Stage 4 `results/summary_stage4_full.json` + `results/verification_stage4.json`;
surrogate `results/surrogate_benchmark_stage3.json`. Percentages rounded to 2 dp;
paired differences in percentage points (pp).

## Table 1. Stage 1 — DREAM maximum-seeking (primary: best found @10,000)

| Arm | Best found | Mean queried expression | Top-1% hit rate | Test Spearman |
|---|---|---|---|---|
| Random | 17.0 ± 0.0 | 11.136 ± 0.018 | 1.49% ± 0.09% | 0.498 ± 0.006 |
| Greedy | 17.0 ± 0.0 | 13.794 ± 0.039 | 7.52% ± 0.20% | 0.408 ± 0.045 |
| Evolution (fixed) | 17.0 ± 0.0 | 13.459 ± 0.137 | 5.85% ± 0.53% | 0.430 ± 0.020 |
| RSI | 17.0 ± 0.0 | 13.459 ± 0.137 | 5.85% ± 0.53% | 0.430 ± 0.020 |

RSI proposals: 40, adopted 0, rolled back 40. Criterion: FAILED (ceiling tie).

## Table 2. Stage 1b — DREAM narrow band [13.25, 13.75] (primary: in-band @10,000)

| Arm | In-band hit rate | In-band hits | Mean \|label−13.5\| | Queries to 100 in-band | Test Spearman |
|---|---|---|---|---|---|
| Random | 1.55% ± 0.12% | 155 ± 12 | 2.755 ± 0.014 | 6,511 ± 622 | 0.498 ± 0.006 |
| Greedy | 3.06% ± 0.09% | 306 ± 9 | 1.447 ± 0.010 | 3,449 ± 223 | 0.418 ± 0.044 |
| Evolution (fixed) | 2.98% ± 0.10% | 298 ± 10 | 1.450 ± 0.040 | 3,573 ± 313 | 0.424 ± 0.023 |
| RSI | 2.98% ± 0.10% | 298 ± 10 | 1.450 ± 0.040 | 3,573 ± 313 | 0.424 ± 0.023 |

RSI proposals: 40 rounds, 2 distinct variants, adopted 0. Criterion: FAILED.

## Table 3. Stage 2 — Vaishnav complex→defined transfer (primary: defined in-band @10,000)

| Arm | Transfer in-band | Mean \|label−13.5\| | Queries to 100 | In-band @2,000 | Within-complex in-band |
|---|---|---|---|---|---|
| Random | 2.12% ± 0.15% | 4.765 ± 0.022 | 4,876 ± 453 | 1.99% | 1.25% ± 0.11% |
| Greedy | 5.91% ± 0.07% | 1.205 ± 0.014 | 2,147 ± 90 | 4.60% | 2.55% ± 0.15% |
| Evolution (fixed) | 5.64% ± 0.09% | 1.275 ± 0.028 | 2,067 ± 93 | 4.81% | 2.61% ± 0.18% |
| RSI | 5.71% ± 0.13% | 1.258 ± 0.025 | 2,094 ± 88 | 4.71% | 2.61% ± 0.12% |

Paired RSI−evolution +0.066 pp (SD 0.105, 7/10 positive);
RSI−greedy −0.209 pp (SD 0.166, 0/10 positive).
Proposals: 40 rounds, 320 distinct candidates, adopted 3. Criterion: FAILED.

## Table 4. Stage 3 — Vaishnav transfer, upgraded surrogate

| Arm | Transfer in-band | Mean \|label−13.5\| | Queries to 100 | In-band @500 | In-band @2,000 | Within-complex in-band |
|---|---|---|---|---|---|---|
| Random | 2.12% ± 0.15% | 4.765 ± 0.022 | 4,876 ± 453 | 2.02% | 1.99% | 1.25% ± 0.11% |
| Greedy | 6.81% ± 0.14% | 1.157 ± 0.007 | 1,624 ± 143 | 5.08% | 6.28% | 3.25% ± 0.07% |
| Evolution (fixed) | 6.42% ± 0.12% | 1.282 ± 0.008 | 1,878 ± 145 | 4.08% | 5.31% | 3.12% ± 0.06% |
| RSI | 6.33% ± 0.11% | 1.271 ± 0.023 | 1,823 ± 109 | 4.10% | 5.63% | 3.15% ± 0.08% |

Paired RSI−greedy −0.480 pp (SD 0.207, 0/10 positive);
RSI−evolution −0.095 pp (SD 0.183, 2/10 positive).
Proposals: 40 rounds, 320 distinct candidates, adopted 23. Criterion: FAILED.
All values in Tables 1–7 verified directly from summary/benchmark JSON;
adoption counts from summary policy fields and policy logs.

## Table 5. Surrogate benchmark (Spearman vs real labels)

| Model | Held-out complex_dev | complex_eval | Defined test (reporting) |
|---|---|---|---|
| Old 6-mer ridge λ=10 (Stage 2) | 0.599 | 0.597 | 0.659 |
| Old 6-mer λ=0.03 | 0.730 | 0.729 | 0.768 |
| New features λ=0.1 | 0.742 | 0.741 | 0.781 |
| Stage 3 λ-ensemble | 0.741 | 0.740 | 0.780 |

Ensemble uncertainty vs |error|: Spearman −0.008 (held-out complex),
−0.038 (defined test) — uninformative, not used.

## Table 6. RSI adoption summary

| Stage | Rounds | Distinct candidates | Adopted | Rolled back | RSI vs greedy (primary) |
|---|---|---|---|---|---|
| 1 | 40 | 2 variants* | 0 | 40 | tied at ceiling |
| 1b | 40 | 2 | 0 | 40 | −0.086 pp (evolution=RSI) |
| 2 | 40 | 320 | 3 | 37 | −0.209 pp |
| 3 | 40 | 320 | 23 | 17 | −0.480 pp |
| 4 | 40 | 320 | 5 | 35 | K562 −0.188 pp; SK-N-SH +0.024 pp |

*Stage 1 proposal variants as logged; see policy logs.

## Table 7. Stage 4 — Gosai HepG2→K562/SK-N-SH transfer (primary: transfer in-band @10,000, band [1.10, 1.20] log2FC)

| Arm | Within HepG2 | Transfer K562 | Transfer SK-N-SH |
|---|---|---|---|
| Random | 1.42% ± 0.16% | 1.45% ± 0.13% | 1.59% ± 0.09% |
| Greedy | 3.23% ± 0.07% | 2.99% ± 0.08% | 3.32% ± 0.08% |
| Evolution (fixed) | 3.13% ± 0.09% | 2.80% ± 0.07% | 3.29% ± 0.07% |
| RSI | 3.18% ± 0.07% | 2.80% ± 0.08% | 3.35% ± 0.06% |

Paired K562 RSI−greedy −0.188 pp (SD 0.114, 0/10 positive);
RSI−evolution +0.004 pp (SD 0.108, 5/10).
Paired SK-N-SH RSI−greedy +0.024 pp (SD 0.059, 6/10);
RSI−evolution +0.058 pp (SD 0.071, 8/10).
Guided prevalence-normalised lift 1.95–2.24×; lift ratio vs within-HepG2
~0.89–0.95. Prior-only Spearman ~0.46 HepG2 / ~0.35 K562 / ~0.40 SK-N-SH.
Proposals: 40 rounds, 320 distinct candidates, adopted 5 (strict rule).
Criterion (beat both controls in both transfer cells): FAILED (partial/null).
Source: `results/summary_stage4_full.json`, verified against raw query log
in `results/verification_stage4.json` (max abs diff 0.0, pool overlaps 0,
adoption rule rechecked 40/40).

## Table 8. RSI v2 — meta-learned genome, Vaishnav transfer @10,000 (12 arms × 10 seeds)
Source: `rsi_v2/results/summary_full.json`.

| Arm | In-band hit rate |
|---|---|
| RSI v2 genome | 6.12% ± 0.04% |
| Greedy | 6.11% ± 0.05% |
| UCB-greedy | 5.94% |
| Factorial hybrid | 5.88% |
| Greedy-P | 5.85% |
| Bandit v3 | 5.64% |
| RSI v1 | 5.61% |
| Fixed evolution | 5.54% |
| Ablation no-uncertainty | 6.15% |
| Ablation no-shrinkage | 5.93% |
| Ablation no-meta-learning | 5.26% |
| Random | 2.12% |

Paired v2−greedy +0.009 pp CI [−0.053,+0.071] (tie). Practical +1/+2 pp gates: FAILED.

## Table 9. RSI v4 — context-conditioned genome, sealed regimes (580 campaigns)
Source: `rsi_v4/results/summary_full.json`.

Pooled paired: v4−greedy +0.010 pp CI [−0.078,+0.100]; v4−v2 −0.222 pp CI [−0.310,−0.137]; v4−shuffled +1.127 pp; v4−zero +0.096 pp (NS); v4−UCB +0.469 pp.
Selected regimes: greedy-favourable v4 5.750% vs greedy 6.100%, v2 6.126%; weak-surrogate v4 5.456% vs greedy 5.143%, v2 5.120% (8/8 seeds); Gosai K562 v4 2.276% vs greedy 2.588%, v2 2.636%.
Gates G-A–G-D FAILED, G-E (conditioning attribution) PASSED.

## Table 10. Stage 5 — specificity arena @5,000 (7 arms × 8 seeds)
Source: `stage5_generation/results/summary_full.json`.

| Arm | Specificity hit rate |
|---|---|
| Greedy-P | 2.09% ± 0.14% |
| Greedy / pool-evo / RSI-pool | 1.69% ± 0.12% |
| RSI v5 | 1.43% ± 0.14% |
| Fixed generation | 1.01% ± 0.09% |
| Random | 0.84% ± 0.08% |

RSI v5−Greedy-P −0.660 pp (0/8); RSI v5−fixed-generation +0.428 pp (8/8), gen_frac 0.50→0.086. Exact-match yield 25/19,000 = 0.13% (entry gate ≥1% FAILED).

## Table 11. Stages 6–7 — Kircher saturation @200 (23 elements × 6 seeds)
Sources: `stage6_saturation/results/summary_full.json`, `stage7_hybrid/results/summary_full.json`.

| Arm | Stage 6 | Stage 7 |
|---|---|---|
| v2 genome | 8.19% | 8.16% |
| Hybrid | — | 8.13% |
| Best-fixed mix | 7.75% | 7.92% |
| Thompson RSI | 7.42% | 7.35% |
| Fixed generation | 7.07% | — |
| Greedy-P | 6.70% | 6.61% |
| Random | ~4.8–4.9% | — |

Stage 6 paired: RSI−Greedy-P +0.721 pp CI [+0.464,+0.982] (G1 PASS, +1 pp bar not met); RSI−v2 −0.761 pp (FAIL); v2−Greedy-P +1.482 pp.
Stage 7 paired: hybrid−Greedy-P +1.518 pp CI [+0.920,+2.181] (+1 pp bar PASS); hybrid−v2 −0.033 pp (tie); genome value +1.127 pp; operator value ≈0. Thompson−v2 −0.922 @200 → −0.396 @500 → −0.129 @1000.

## Table 12. Stages 8–9 — tuning/shrinkage audit @200 sealed
Sources: `stage8_tuning/results/summary_full.json`, `stage9_shrinkage/results/summary_full.json`.

| Arm | Hit rate |
|---|---|
| v2 original | 8.45% |
| v2 shrunk (λ*=0.125) | 8.42% |
| v2 tuned | 8.27% |
| Best-fixed | 7.61% |
| Thompson fast | 7.32% |
| Thompson original | 7.21% |
| Greedy-P | 6.63% |

Tuned−original −0.178 pp CI [−0.598,+0.225] despite +1.28 pp on fresh validation seeds. Shrunk−original −0.029 pp CI [−0.264,+0.217]. LOEO λ* +0.299 pp CI includes 0. Tuning gates FAILED; stop tuning on 6 validation elements.

## Table 13. Stage 10 — Siraj external kill-test @200 (86 sealed CREs, 4,128 campaigns)
Source: `stage10_killtest/results/summary_full.json`. Init prevalence 14.46%; yield 99.95%.

| Arm | Hit rate |
|---|---|
| Hybrid frozen | 19.02% ± 8.40% |
| v2 frozen | 18.99% ± 8.48% |
| Thompson | 18.71% ± 8.39% |
| Greedy-P | 17.91% ± 8.45% |

CRE-cluster paired: v2−Greedy-P +1.080 pp CI [+0.685,+1.480], +6.0% relative — K1 FAIL (≥20% bar). Hybrid−Greedy-P +1.112 pp, +6.2% — K1b FAIL. Hybrid−v2 +0.032 pp tie. Thompson−Greedy-P +0.809 pp; Thompson−v2 −0.271 pp CI [−0.584,+0.033] — K2 FAIL. No RSI claim.

## Table 14. Stage 11 — factorial attribution, development only (118 units, 34 clusters)
Source: `stage11_factorial/results/summary_full.json`. Hit rate % @200 unit-weighted (cluster-weighted in report).

| Cell | Hit rate |
|---|---|
| Greedy-P (G0O0greedy) | 19.84% |
| Thompson only | 20.69% |
| Online greedy, no genome | 15.33% |
| Online Thompson, no genome | 17.40% |
| Frozen v2 (G1O0greedy) | 20.61% |
| Frozen genome+Thompson | 20.99% |
| Online default | 17.75% |
| Online+Thompson | 19.18% |

Effects (cluster bootstrap pp): genome +1.32 CI [+0.83,+1.80]; Thompson +1.18 CI [+0.89,+1.51]; online −3.12 CI [−3.73,−2.54]. Nested CV online-from-v2 −0.17 pp CI [−0.57,+0.19] — gate FAIL, no candidate frozen.

## Table 15. Stage 12 — online redesign, development only
Source: `stage12_online_redesign/results/summary_full.json`. pp vs frozen genome+Thompson, cluster bootstrap.

| Arm | Cluster-wtd | pp vs frozen [CI] |
|---|---|---|
| Frozen genome+Thompson | 19.65% | — |
| Scalar redundancy eps10 | 19.65% | −0.002 [−0.36,+0.36] |
| Scalar temperature eps05 | 19.64% | −0.011 [−0.32,+0.30] |
| Sign-explore tau50 | 19.60% | −0.048 [−0.44,+0.28] |
| Scalar temperature eps10 | 19.49% | −0.164 [−0.44,+0.08] |
| Sign-queried | 19.45% | −0.201 [−0.79,+0.32] |
| Sign-explore tau2 | 19.26% | −0.390 [−0.89,+0.08] |
| Sign-explore tau10 | 19.15% | −0.501 [−1.04,−0.09] |

Nested CV candidate −0.059 pp CI [−0.34,+0.25] — freeze gate FAIL. Meta-rule −0.14 pp FAIL. No online candidate frozen.
