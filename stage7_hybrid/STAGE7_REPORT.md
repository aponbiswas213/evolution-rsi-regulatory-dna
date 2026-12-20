# Stage 7 Report — v2+Operator Hybrid + Budget Scaling

**Date:** 2026-12-20 · Preregistered (PREREGISTRATION_STAGE7.md, incl.
Amendment 1 universe-size correction before results analysed) ·
966 campaigns, 900,144 ledger rows. Nothing published.

## Simple conclusion first

**Hybrid beats Greedy-P by +1.52 pp (practical bar passed) but only
ties v2 — the genome does all the work, operator restriction adds
nothing. Thompson RSI does catch up with budget, reaching parity by
1000 queries, but never beats v2/hybrid.**

Hit rate % (Value≥0.30), @200 all 23 elements; @500/@1000 the 15
elements with universe ≥1000:

| Arm | @200 | @500 | @1000 | incr 201–500 | incr 501–1000 |
|---|---|---|---|---|---|
| v2_genome (=hybrid_no_operator) | **8.16±8.23** | **7.08** | 5.85 | 6.27 | 4.63 |
| hybrid | 8.13±8.33 | 6.92 | **5.86** | 5.97 | 4.80 |
| best_fixed | 7.92±7.68 | 6.73 | 5.73 | 5.88 | 4.74 |
| rsi_thompson | 7.35±7.40 | 6.68 | 5.73 | 6.22 | 4.77 |
| hybrid_no_genome | 7.00±6.98 | 6.30 | 5.65 | 5.89 | 5.00 |
| Greedy-P | 6.61±6.54 | 6.23 | 5.58 | 6.15 | 4.92 |

Paired @200 (138 units, bootstrap CI):
- **H1 hybrid − Greedy-P +1.518 pp CI [0.920,2.181], 17/23 elements:
  PASS, and +1 pp practical bar PASS** (first arm to clear it vs
  Greedy-P in this arena; v2 alone also does: +1.551 [0.982,2.185]).
- **H2 hybrid − v2 −0.033 pp CI [−0.348,0.279]: FAIL** (tie).
- H3 hybrid − best_fixed +0.203 pp CI [−0.290,0.717]: point pass, CI
  includes 0 — weak.
- Ablations: operator value (hybrid − hybrid_no_operator) −0.033 pp
  @200, −0.158 @500, +0.009 @1000 — **zero**. Genome value
  (hybrid − hybrid_no_genome) **+1.127 pp CI [0.554,1.746]** @200.
  Identity control exact: hybrid_no_operator picks identical to
  v2_genome in 100% of ledger rows, as constructed.

## Budget scaling: does Thompson catch up? Yes — to parity, not beyond
Scaling subset (15 elements, 90 units), Thompson − v2 cumulative:
@200 **−0.922 pp CI [−1.678,−0.228]** → @500 −0.396 [−0.782,−0.016]
→ @1000 **−0.129 [−0.279,0.018]** (tie). Thompson − hybrid likewise
−0.972 → −0.238 → −0.138. **S1 catch-up: PASS in direction.**
Incremental windows confirm it is not only depletion arithmetic:
Thompson − v2 is −0.044 pp in queries 201–500 and **+0.138 pp** in
501–1000 (CIs include 0); early allocation tax, later parity.
Operator mix shifts slowly as diagnosed: O1 surrogate-top
40.5% (21–200) → 34.6% → 32.4% (501–1000); O2 hotspot 21.6% → 25.6%.
Even at 1000, a third of Thompson queries still go to the weakest
local operator — prior strength 20 + hit-only reward adapts too slowly.
Caveat: at 1000 queries arms have consumed 55–74% of these universes;
cumulative gaps shrink mechanically for every pair (hybrid−Greedy-P
+1.99 @200 scaling-subset → +0.29 @1000), and late incremental hit
rates fall for all arms as hotspots deplete. Greedy-P's late
incremental rate (4.92%) actually exceeds v2's (4.63%) in 501–1000 —
local exploitation front-loads hits, then exhausts its neighbourhood.

## Interpretation / terminology
Deterministic hybrid = v2 genome with a redundant restriction;
inheritance-weighted acquisition already encodes hotspot/position
exploitation softly, hard operator restriction adds no signal.
Hybrid is not RSI (no self-modification). Thompson operator-bandit
RSI: beats Greedy-P at every checkpoint (+0.74/+0.45/+0.15 pp),
catches v2 by 1000, never exceeds it — allocation learning works but
is dominated by putting the same local prior directly in the score.
Manuscript implication: strongest practical arm remains v2 genome
(+1.55 pp vs Greedy-P @200, practical bar cleared); RSI mechanism
still not the winner — score-embedded local structure is.

## Verification / notes
Independent ledger recomputation: 966 campaigns, duplicates 0,
max checkpoint hit-rate diff 0.0, generation yield 99.68%.
@200 values differ slightly from Stage 6 (v2 8.16 vs 8.19, Greedy-P
6.61 vs 6.70, Thompson 7.35 vs 7.42): vectorised reimplementation
uses top-10 fallback centres for inheritance when no revealed hit yet
(Stage 6 used −999, i.e. zero inheritance) and 1e-9 tie noise.
Disclosed; ordering/gates unchanged in kind.

## Next ranked
1. Drop operator restriction; tune v2 genome terms (inheritance
   radius/weight) on validation elements only, sealed re-test.
2. Faster Thompson (weaker prior, value-shaped reward) if RSI
   mechanism itself is the claim — preregister vs v2 @200.
3. Double-mutant arena needs measured doubles/wet-lab; do not invent.
4. Explain-back before submission claims.
