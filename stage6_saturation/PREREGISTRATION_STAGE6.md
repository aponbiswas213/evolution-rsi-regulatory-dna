# Stage 6 Preregistration — Saturation-Mutagenesis Arena

Sealed before pilot run, 2026-12-20. Design: DESIGN_STAGE6.md.

## Entry-gate pilot (validation elements, 3 seeds)
Arms: Greedy-P, generation_fixed, random_mutation, random_pool.
Gates, all required to proceed to full run:
- P1 yield: exact measured fraction of generated proposals ≥1%
  (expected ~99.8% from coverage audit).
- P2 headroom: pooled validation hits (Value≥0.30) ≥50 and Greedy-P
  hit rate > random_pool (arena discriminates).
- P3 credit audit: 0 duplicate queries; every credited hit is the
  generated mutant's own measured label; distinct-target coverage
  reported. Memorization audit reported (fraction of generated mutants
  within 10 bp of a revealed mutant) with interpretation: saturation
  arena is neighbourhood-by-design, credit is not retrieval.
If any gate fails: stop, report pilot only, do not spend full budget.
Best fixed operator mix selected on validation only, from grid:
[1,0,0,0,0], [.6,.2,.1,.05,.05], [.4,.3,.15,.1,.05], [.4,.2,.2,.1,.1],
[.2,.4,.2,.1,.1], [0,.5,.3,.1,.1], [.7,.1,.1,.05,.05], [.3,.3,.3,.05,.05].

## Full run (test 23 units × 6 seeds × 200 queries, 8 arms)
Primary metric: hit rate % (Value≥0.30) per campaign.
Secondary: mean Value queried, best Value, hits in first 100,
operator usage/posteriors, generation yield, distinct targets.
Gates (paired across 138 element×seed campaigns, bootstrap CI):
- G1 RSI Thompson > Greedy-P (point >0; CI reported)
- G2 RSI Thompson > v2_genome
- G3 RSI Thompson > generation_best_fixed
- Practical bar: +1 pp vs Greedy-P reported separately, not required
  for G1. Majority-of-elements win reported.
Terminology: operator-bandit acquisition adaptation; "powerful RSI"
only if G1–G3 + practical bar all pass. Nulls reported as-is.
Verification: independent ledger recomputation, duplicates, budgets.
Nothing published.
