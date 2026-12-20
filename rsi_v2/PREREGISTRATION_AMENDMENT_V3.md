# Preregistration Amendment — v3 bandit + factorial arms (pre-result)

Written 2026-12-20 after DeepSeek/ChatGPT critiques arrived, **before**
meta-evolution or any test campaign was run and before any defined label
was used beyond Stage-2 pool manifests. Original preregistration arms and
success criterion unchanged; additions:

1. **greedy_p** arm: log P_band ranking, same calibrated surrogate/update.
2. **rsi_v3_bandit** arm: DESIGN §8 (5 strategies, Thompson bandit,
   incumbent protection ≥30% Greedy-P in adaptive phase, meta-learned
   Beta priors from 12 inner meta campaigns per strategy, prior strength
   200, posterior discount 0.995/batch, phases 1k/7.5k/1.5k within the
   same 10,000 budget, batch 500).
3. **factorial_hybrid** arm: half batch champion-genome acquisition,
   half batch v1 evolution operators.
4. Evidence-ladder/gate reporting (DESIGN §8); DeepSeek >2 pp bar and
   ChatGPT +1 pp lower-CI gate reported alongside paired >0 criterion.
5. Query ledger: queried indices per arm/seed saved to results.
6. **Calibration before sharpness (DeepSeek):** diagnostic on meta showed
   fold-disagreement sigma uninformative (Spearman 0.016 vs |error|) and
   E[y|mu] nonlinear/saturating. Prior mu therefore gets cross-fitted
   binned nonlinear recalibration and sigma(x) from a residual-variance
   model (hashed features + mu terms, Spearman ~0.17–0.19 vs |error| on
   held-out meta; static top-10k ranking 2.88%→3.00% held-out meta).
   Identical calibrated mu/sigma given to every guided arm.
