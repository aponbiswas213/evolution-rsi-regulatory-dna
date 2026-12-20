# Stage 5 / RSI v5 Report — Generation + Specificity Arena

**Date:** 2026-12-20 · Design/preregistration before runs; Amendment 1
(smoke yield, before full run); Amendments 2–3 reporting-only
(DeepSeek/ChatGPT critiques arrived after run start, timing disclosed).
Full run: 7 arms × 8 seeds × 5,000 queries, 519 s. Nothing published.

## Simple conclusion first

**Changing the arena did not make RSI beat greedy — it revealed why
retrospective generation cannot be tested this way, and RSI's one real
win was learning to stop generating.** Specificity hit rate @5,000
(HepG2 ≥1.0, K562 <0.5, SK-N-SH <0.5; real labels, exact-match credit
only for generated sequences):

| Arm | Hit rate % mean±SD | Gen queries | Exact matches | Gen hits |
|---|---|---|---|---|
| Random | 0.84±0.08 | 0 | – | – |
| Greedy (margin) | 1.69±0.12 | 0 | – | – |
| **Greedy-P** | **2.09±0.14** | 0 | – | – |
| Pool evolution (v2 weights) | 1.69±0.12 | 0 | – | – |
| Generation fixed | 1.01±0.09 | 19,000 | 25 | 16 |
| **RSI v5** | 1.43±0.14 | 7,256 | 8 | 4 |
| RSI pool ablation | 1.69±0.12 | 0 | – | – |

Paired: RSI v5 − greedy **−0.253 pp** (CI [−0.275,−0.230], 0/8 seeds),
− Greedy-P **−0.660 pp** (0/8), − generation-fixed **+0.428 pp**
(CI [+0.378,+0.485], 8/8). **Gates G1/G2/G3 vs greedy: FAILED** (+1 pp
gate not approached). **G1b within-arena (Amendment 1): PASSED** vs
fixed generation — but see mechanism below. New finding: **Greedy-P
beats margin-greedy by +0.408 pp (8/8)** in specificity arena —
probabilistic multi-objective acquisition is the strongest baseline yet,
the bar DeepSeek/ChatGPT said to use.

## Why: exact-match accounting (the pilot was the result)

Smoke yield 1/375 (0.27%) already failed DeepSeek/ChatGPT entry gate
(≥1%, ideally ≥5%). Full run: exact-match yield **0.13%** fixed
(25/19,000), 0.11% RSI v5; specificity yield per generation query
0.08%. Oracle allele median rank 343/600 among a parent's mutants under
surrogate screening — screening cannot identify the one measured
neighbour. Yeast: 0 exact matches in 44,448 mutants vs all 6.74M
measured promoters. Four yields (fixed): validity 100%, exact 0.13%,
specificity 0.08%, novelty distinct matched targets 6 (4 hit targets)
across 8 seeds. Memorization audit: 91% of generated sequences within
Hamming ≤1 of an earlier revealed sequence — by construction this arena
is neighbourhood retrieval, flagged per DeepSeek >20% rule.
Headroom: 502 specificity hits in candidate pool + 546 in oracle set
(of 60k loci each); Greedy-P finds ~105/5,000 queries from pool alone.
Generation's theoretical extra access (546 oracle hits) is unreachable
at 0.13% match yield. **This understates real generation**: synthesised
sequences would be measured in a lab; retrospective exact-match credit
charges ~99.9% of generation queries as waste. The arena, not only the
policy, failed its entry gate.

## Operator-mix evolution — RSI learned to abandon generation

24/32 proposals adopted under strict validation; gen_frac fell
0.50 → **0.086** (identical trajectory all seeds: validation adaptation
is deterministic given same validation arenas — disclosed design flaw,
seeds not independent for policy path). Operator mix shifted point1
0.70→0.28, point2-3 0.10→0.43, crossover 0.10→0.19 — but with gen_frac
collapsed, mix is nearly irrelevant. RSI v5's +0.428 pp over fixed
generation is **win-by-abandoning-generation**, not win-by-generating-
better; its exact-match yield was not better than fixed (0.11 vs 0.13%).
Pool evolution and RSI-pool ablation exactly matched greedy hit counts
every seed (sequence order differed; inheritance/redundancy weights did
not change hit yield at this scale; RSI-pool adopted 0/32).

## Verification / leakage
Independent ledger recomputation: 280,000 rows, 56 campaigns, duplicates
0, max diff vs results 0, hit definition rechecked from labels.
Prior/val/campaign locus-disjoint; candidate/oracle allele split per
locus; surrogate prior-only frozen (Spearman K/H/SK 0.48/0.53/0.56);
validation labels never in campaign. Specificity prevalence 0.84% pool.
Implementation notes: two aborted slow runs (no results used) before
delta-scoring/shortlist optimisation; specificity criterion predeclared,
not post-hoc composite.

## Terminology / manuscript implication
Meta-learned/validation-adopted acquisition policy, not powerful RSI.
Manuscript story extends: (1) specificity arena strengthens Greedy-P,
not RSI; (2) retrospective exact-match generation is entry-gate
underpowered — a methods result about evaluation design; (3) adaptive
policy rationally abandons a losing operator, which is genuine bounded
self-improvement of strategy allocation, at small magnitude, still
below greedy. Do not claim generation works/fails in wet lab.

## Next steps (gated ladder, ChatGPT+DeepSeek convergence)
1. Stage 6 rung 0: entry-gate pilot only — any generation credit rule
   must show ≥1% exact/specificity yield or stop; consider partial-
   credit/Hamming-kernel credit with stability Spearman ≥0.8 vs exact,
   predeclared, or measured-neighbourhood datasets (saturation
   mutagenesis MPRA) where generated mutants truly have labels.
2. Saturation-mutagenesis arena: all single mutants of a promoter
   measured — literal generation with real labels, greedy pool-only
   cannot access held-out mutants; Thompson operator bandit ≤5 genes,
   incumbent protection, vs Greedy-P + v2 + best fixed mix,
   random-mutation + retrieval controls.
3. Specificity Pareto + context-aware Greedy-P as baseline to beat.
4. Explain-back checkpoint before any submission claim.
