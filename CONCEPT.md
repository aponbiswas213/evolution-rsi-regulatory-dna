# Concept — Apon's mechanism (2026-12-20)

Apon's description, translated into project terms:

- Start from real DNA sequences in the dataset (promoter/enhancer, A/C/G/T).
- Iteratively change base pairs (point mutation, insertion/deletion, recombination / motif move).
- Each change can create, destroy, strengthen, weaken, or re-space a pattern — mainly transcription-factor binding motifs, core-promoter elements, GC content, and motif grammar (order, orientation, distance).
- Check the resulting trait against real measured data: expression level, target-expression accuracy, cell-type/medium specificity, robustness across conditions.
- Evolution: favourable patterns survive and recombine across generations; unfavourable ones are selected out.
- Pattern discovery: compare winning vs losing sequences to find which patterns, positions, and spacings are repeatedly favourable — then test those patterns on held-out contexts, not just describe them.
- Recursive self-improvement: the system studies its own campaign history — which mutation types, positions, motif edits, and exploration rates produced improvement in which context — and updates its own proposal policy for the next campaign. New policy is kept only if it beats the old policy at equal measurement budget on held-out real labels; otherwise rollback.

## Anti-self-deception rules
- A pattern found in winners is a hypothesis, not a finding, until it predicts held-out sequences/contexts and survives motif-ablation (scramble the pattern, trait should fall).
- A proposed sequence with no real measurement has no invented fitness. Surrogate predictions are labelled predictions.
- Final scoring uses real MPRA labels revealed only for queried sequences under a fixed budget.
- Controls at equal budget: random, greedy fixed-policy active learning, evolution with fixed policy (no RSI), full RSI.
