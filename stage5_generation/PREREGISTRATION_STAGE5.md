# Stage 5 / RSI v5 Preregistration

Written 2026-12-20 before any Stage-5 result. Design: DESIGN_STAGE5.md.

## Data/splits
Gosai Table S2 (MD5-verified in Stage 4; licence not displayed —
research use, no redistribution). Variant groups exactly {R,A}, both
200 nt, Hamming 1, SNP. Seeded shuffle (20261220) of loci into
prior 40,000 / validation 20,000 / campaign 60,000 / reporting rest.
Candidate allele per validation/campaign locus: seeded random R/A;
other allele oracle-only. Prior: both alleles revealed.
Specificity hit: HepG2 ≥1.0, K562 <0.5, SK-N-SH <0.5 (real labels).

## Surrogate
Hashed 5-mer ridge, multi-output (3 cells), trained prior loci only,
frozen for all arms. Residual sigma from prior cross-fit for Greedy-P.
Surrogate score is never counted as fitness.

## Campaign
Budget 5,000 oracle queries/arm/seed, batch 250, 8 seeds (1000-1007),
matched candidate pools per seed (seeded subsample order/tie-breaks;
pool = campaign candidate alleles). Arms: random, greedy, Greedy-P,
pool-evolution-v2weights, generation-fixed, RSI-v5, RSI-pool-ablation.
Duplicates forbidden (resubmission wastes no budget only if identical
sequence already queried — it is blocked and replaced; ledger records).
Generated non-exact-match: query spent, no label returned.
RSI v5: every 1,000 queries, propose 8 operator-mix variants; evaluate
incumbent vs best proposal on validation loci (1,000 queries × 2 seeds);
adopt only if mean margin > between-seed SD of incumbent (strict rule);
else rollback. Validation labels never enter campaign.

## Primary metric/gates
Specificity hit rate @5,000 (real labels / exact-match real labels).
G1: RSI v5 paired mean > greedy AND > generation-fixed.
G2 practical: ≥ +0.30 pp vs both (report vs ChatGPT +1 pp honestly).
G3: majority of seeds positive vs both.
Secondary: exact-match yield/query, generated hits, queries-to-50-hits,
mean specificity margin of revealed, operator-mix trajectory,
adoption count. Yeast generation exact-match sample check (secondary).

## Smoke-yield amendment clause
Smoke (yield only, 1 seed, ≤1,000 queries, disclosed) before full run.
If exact-match yield/query < 0.2% under fixed generation, amend gates
before full run: primary becomes RSI v5 vs generation-fixed (policy
quality within generation arena) + generation yield vs random-mutation
baseline; vs-greedy becomes reported context (access arithmetic).
Amendment must cite measured smoke yield. No other gate changes.
