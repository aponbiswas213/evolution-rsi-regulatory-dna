# Stage 7 Preregistration — v2+Operator Hybrid + Budget Scaling

Sealed before any Stage 7 run, 2026-12-20. Arena/protocol identical to
Stage 6 (Kircher saturation MPRA, same 23 sealed test elements, same
6 validation elements unused here, HIT Value≥0.30, INIT=20 shared
initial revealed mutants per element×seed, batch=10, leave-base-element-out
ridge prior, sigma from prior). Nothing published.

## Question
Stage 6: v2 genome (pool, inheritance/novelty/redundancy) 8.19% >
best_fixed local mix 7.75% > Thompson RSI 7.42% > Greedy-P 6.70% at
budget 200. Diagnosis: local exploitation is the signal; Thompson
allocation tax too slow. Stage 7 tests (a) deterministic hybrid of
v2 genome scoring + operator generation restriction, no bandit tax;
(b) budget scaling — does Thompson catch up as tax amortises?

## Arms (7, equal budget/prior/init)
1. greedyP — pool argmax P(hit).
2. v2_genome — pool argmax genome score exactly as Stage 6:
   P_sharp(sigma*0.40) + 0.47*inheritance + 0.38*novelty − 0.41*redundancy.
3. best_fixed — generation, fixed mix [0,.5,.3,.1,.1] over operators
   O1 surrogate-top/O2 hotspot±15/O3 position-exploit/O4 window/O5 random,
   pick argmax P(hit) in operator pool (Stage 6 definition).
4. rsi_thompson — Stage 6 Thompson operator bandit unchanged
   (mix0 [.6,.2,.1,.05,.05], prior strength 20, hit reward).
5. hybrid — per batch of 10, deterministic alternating slots:
   5 operator slots (candidate set = union of O2 hotspot±15bp of
   revealed hits [fallback top-10 revealed] and O3 same-position as
   top-10 revealed; all single mutants incl. unmeasured, generated=1)
   and 5 global slots (measured pool, generated=0); BOTH slot types
   scored by v2 genome score. No allocation learning.
6. hybrid_no_operator — ablation: genome score, global measured pool
   every slot. By construction identical policy to v2_genome; run
   separately as identity/ablation control (expected exact match).
7. hybrid_no_genome — ablation: same alternating operator/global
   candidate restriction as hybrid, scored by plain P(hit) only.

## Budget scaling design
One campaign per element×seed×arm run to 1000 queries; primary metrics
are cumulative hit rate at checkpoints 200/500/1000 (the 200 checkpoint
replicates Stage 6 conditions). Secondary: incremental hit rate in
windows 201–500 and 501–1000, mean/best Value at 1000, operator usage
by window (Thompson), generation yield. 23×6×7=966 campaigns,
966,000 ledger rows. Paired across 138 element×seed units, bootstrap CI
(10k resamples, seed fixed in analysis code).

## Gates (primary checkpoint 200 unless stated)
- H1 hybrid > Greedy-P (paired point >0, CI reported)
- H2 hybrid > v2_genome
- H3 hybrid > best_fixed (secondary gate)
- Practical bar: hybrid − Greedy-P ≥ +1 pp reported separately.
- S1 scaling: Thompson−v2 gap at 1000 > gap at 200 (catch-up), and
  Thompson−hybrid likewise; incremental-window gaps reported.
- Ablation attribution: hybrid−hybrid_no_operator = operator value;
  hybrid−hybrid_no_genome = genome value. Signs/CIs reported, no gate.
Terminology: hybrid is deterministic meta-learned acquisition +
operator restriction, NOT RSI (no self-modification). "Powerful RSI"
only if Thompson beats v2+hybrid at some checkpoint with CI>0 and
+1pp vs Greedy-P. Nulls as-is.
Verification: independent ledger recomputation (checkpoints, budgets,
duplicates, identity of arm 6 vs 2), generation yield.

## Amendment 1 (2026-12-20, before any Stage 7 results analysed)
First full attempt crashed on F9: 9/23 test elements have <1000 single
mutants in total (HBB 561 … LDLR 954); flat budget 1000 would exhaust
the universe and mechanically converge arms. Partial output discarded,
no numbers inspected. Amended: campaigns run to min(1000, universe);
checkpoint 200 analysed on all 23 elements (primary H1–H3); checkpoints
500 and 1000 analysed only on the 14 elements with universe ≥1000
(BCL11A, FOXE1, IRF4, IRF6, MSMB, MYCrs11986220, MYCrs6983267,
PKLR-24h, RET, SORT1, SORT1-flip, TCF7L2, ZFAND3, ZRSh-13), paired
84 units. Depletion caveat: at 1000 queries arms have queried
55–74% of those universes, so cumulative gaps shrink mechanically;
incremental windows are the cleaner scaling signal. Gates unchanged.

Correction: universe≥1000 rule yields 15 elements (SORT1.2 also
qualifies, omitted from Amendment 1 list by miscount); scaling paired
n=90. Rule, not list, governed analysis.
