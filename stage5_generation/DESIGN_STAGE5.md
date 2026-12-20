# Stage 5 / RSI v5 Design — Generation + Specificity Arena

**Date:** 2026-12-20 · Apon directive: change the arena to literal
motif-level generation + specificity/multi-objective, where RSI can in
principle beat greedy. Prior evidence: RSI v1 lost to greedy, v2 tied
(6.12 vs 6.11%), v4 context-conditioned tied pooled and lost to v2,
winning only weak-surrogate. All prior arenas were pool selection,
single-objective band, strong surrogate — greedy-favourable.

## The core honesty problem and chosen solution

Generated sequences have no real labels. Options evaluated:
(a) **Exact-match oracle credit** — generated sequence credited only if
it exactly equals a held-out measured sequence; oracle returns its real
labels. Non-match = query spent, no label, never invented fitness.
(b) Surrogate-scored generation — rejected as primary (circular:
surrogate score is not fitness; Stage 1-4 anti-circularity rule).
(c) Specificity objective on Gosai 3-cell real labels.

**Chosen: (a)+(c).** Gosai ref/alt pairs are Hamming-1 neighbours, so
literal point mutation of a candidate-pool allele can generate the
held-out measured allele — the one structure in our real data where
exact-match generation is possible at all. Yeast random promoters:
6.7M measured 80-mers in 4^80 space; expected exact mutant matches ≈ 0
(analytic; smoke-checked). Yeast generation is therefore a disclosed
near-zero-yield secondary check, not a primary arena.

Known harshness, stated up front: in a real lab a generated sequence
would be synthesised and measured, so exact-match-only credit
*understates* generation's real value. This stage measures what can be
measured honestly retrospectively; it does not simulate wet-lab yield.

## Arena

- Loci: Gosai variant groups with exactly one R and one A allele, both
  200 nt, Hamming distance 1, single-nucleotide variant.
- Per locus, one allele (seeded random R/A) → candidate pool; the other
  → oracle-only held-out set. Greedy/pool arms can never query it;
  generation arms can reach it only by literally generating it.
- Prior loci (disjoint): both alleles + all 3 cell labels revealed to
  every arm identically; surrogate trained on prior only, frozen.
- Validation loci (disjoint, same candidate/oracle structure): RSI
  policy adoption only. Campaign loci: sealed test.
- **Specificity hit (primary trait): HepG2 log2FC ≥ 1.0 AND K562 < 0.5
  AND SK-N-SH < 0.5** (prevalence ~0.90% in Stage-4 dev pool; chosen
  from dev distribution before Stage-5 runs; narrow band [1.10,1.20]
  specificity prevalence 0.13% rejected as too rare).
- Query = one oracle submission (pool sequence or generated sequence),
  equal budget all arms. Generated non-match spends the query.
  Internal surrogate screening of generated candidates is computation,
  not queries — disclosed, same surrogate available to greedy ranking.

## Arms (equal budget/prior/surrogate)

1. Random pool. 2. Greedy specificity (pool, predicted margin score).
3. Greedy-P (pool, predicted P(specificity hit) under residual sigma).
4. Pool evolution, RSI-v2-style genome weights (inheritance/novelty/
redundancy over pool). 5. Generation evolution, fixed operator mix.
6. **RSI v5**: generation evolution + policy adapting operator mix
(point-mutation rate/count, motif substitution, crossover, parent
selection pressure, mutants screened per parent) — proposal kept only
if it beats incumbent on validation loci at equal budget, else rollback
(strict Stage-2/4 rule). 7. Ablation: RSI policy adaptation without
generation (pool-only adaptive weights). Generation-without-RSI = arm 5.

Operators (length-preserving, so exact match is possible in principle):
single/multi point mutation; motif substitution (replace a segment with
a TF-motif consensus from a fixed small library, length-preserving);
crossover (segment swap between two parents). Parents = revealed
sequences (pool hits/near-hits + exact-match generated hits).

## Smoke-yield gate (preregistered)

Before full run: measure (i) alt-allele rank among all 600 single
mutants of specificity-good parents under surrogate score, (ii)
exact-match yield per generation query under fixed policy, (iii) yeast
mutant exact-match count in a sample. If generation yield is so low
that RSI-vs-greedy on hit rate is decided by access arithmetic rather
than policy quality, file a preregistration amendment *before* the full
run re-scoping primary gates (e.g. RSI v5 vs fixed generation primary;
vs greedy reported), with measured yield numbers. No invented fitness
under any amendment.
