# Stage 5 Preregistration Amendment (smoke yield, before full run)

Smoke (1 seed, 1,000 queries, disclosed): random 0.8%, greedy 2.5%,
Greedy-P 3.8% specificity hits; generation-fixed 1.6% with exact-match
yield **1/375 generation queries (0.27%, one event)** and 0 generated
hits. Oracle-allele rank among all 600 single mutants of top parents
under surrogate screening: median 343/600, 2% in top 10 — surrogate
screening barely identifies the measured neighbour. Yeast check:
44,448 single mutants of 135 sampled DREAM promoters, **0 exact
matches** in all 6,739,258 measured sequences.

Interpretation: exact-match retrospective credit makes generation
queries ~99.7% wasted regardless of policy; RSI-vs-greedy hit rate is
decided by access arithmetic, and an adaptive policy's rational move
is to learn to generate less. This understates real wet-lab generation
(synthesised sequences would be measured), stated as limitation.

Amendment (original gates G1-G3 retained and reported as-is):
- Added primary-within-arena gate G1b: RSI v5 paired > generation-fixed
  (policy adaptation value), with operator/gen_frac trajectory reported
  so "win by abandoning generation" is distinguishable from "win by
  generating better".
- Added generation-yield comparison: exact matches per generation query,
  RSI v5 vs fixed vs random-mutation expectation (~1/600 per parent
  mutant submitted unscreened).
- No other changes. No invented fitness.
