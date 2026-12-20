# Preregistration — RSI v2 vs Greedy (Vaishnav complex → defined transfer)

**Written:** 2026-12-20, before any RSI-v2 test campaign and before any
defined-medium label is used for anything except the pre-existing pool
manifests from Stage 2. Design: `DESIGN_RSI_V2.md`. Stage 4 untouched.
External input: ChatGPT evolution report Part IV recommendations 1,3,8,9,
11,12,17,18,19,20 incorporated as below (verified locally, not adopted on
authority); DeepSeek report pending — anything from it that changes this
design becomes a v2.1 preregistered iteration, not an edit here.

## 1. Question and success criterion

Can a policy genome meta-learned by evolution over many simulated inner
campaigns on complex-medium data, with calibrated probabilistic band
acquisition, beat greedy active learning under equal query budget and
equal prior information in transfer to defined medium?

**Primary metric:** in-band hit rate at 10,000 queries in defined medium,
band [13.25, 13.75], mean over 10 seeds (1000–1009, matched across arms).
**Success:** RSI-v2 mean paired difference vs greedy > 0 **and** vs
UCB-greedy > 0 (stronger baseline, ChatGPT Rec. 11), with per-seed paired
differences reported. Anything else is a null, reported as such.
Secondary: mean |label−13.5|, queries to 100 in-band, in-band @500/@2000,
prevalence-normalised lift vs random, final surrogate Spearman on
defined_test (information gain, Rec. 19), portfolio diversity of queried
set (mean pairwise sketch distance of in-band hits, Rec. 4 diagnostic),
compute time per arm.

## 2. Data, pools, leakage guards

- Meta/prior pool: complex_dev + complex_val + complex_eval from Stage 2
  pools (223,799 sequences, sequence-disjoint from defined pools by Stage 2
  construction incl. segment-collider guard). **All** these labels are
  prior data for **every** guided arm (fairness, DESIGN §4).
- Test pool: defined_campaign (99,162). defined_test used only for final
  reporting metrics. No defined label in meta-training, calibration,
  policy selection, or adoption.
- Oracle: labels revealed only for queried sequences, logged; duplicates
  forbidden; unmeasured sequences receive no fitness, only labelled
  predictions.

## 3. Surrogate (identical for all guided arms)

- Features: Stage-3 family (5-mer + 6-mer + position-binned 5-mers)
  signed-hashed to 2,046 dims (compute constraint on shared VM; hashing
  accuracy cost measured on meta data and reported).
- Prior ensemble: 5-fold ridge models on meta pool (each trained on 80%);
  mu = fold-mean prediction, sigma_raw = fold SD. λ chosen by cross-fitted
  Spearman on meta only, from {0.01,0.03,0.1,0.3}.
- Calibration: sigma(x) = sqrt(s0² + (k·sigma_raw)²), (s0,k) fit on
  cross-fitted meta predictions vs real meta labels (Gaussian NLL).
  Diagnostic reported: Spearman(sigma_raw, |error|) on meta (Rec. 12);
  if ≈0, uncertainty terms are expected to fail and ablation will show it.
- In-campaign update (all guided arms identical mechanism): affine
  recalibration of mu on revealed labels (shrinkage per genome/arm rule)
  + residual ridge in 128-dim hashed space on revealed labels.
  Greedy uses the same updated mu; only acquisition differs.

## 4. Arms (all: budget 10,000, batch 500, seeds 1000–1009)

1. **Random** — no prior use.
2. **Greedy** — rank by −|mu_updated − 13.5|.
3. **UCB-greedy** — rank by log P_band(mu, sigma) + 0.25·z(sigma)
   (fixed, hand-set; stronger baseline).
4. **Fixed evolution** — v1 operator mixture (inherit/greedy/explore/
   diverse, Stage-3 default weights) on updated mu.
5. **RSI v1** — operator mixture adapting every 2,000 queries; 8 candidate
   policies validated on meta inner campaigns (2,000 budget × 3 paired
   configs), strict adoption: margin > δ + 2·SE with δ=0.05 pp
   (Rec. 8), else rollback.
6. **RSI v2** — champion policy genome from §5, frozen for test campaign
   (only recalibration/residual/horizon-decay adaptation inside campaign).
7. **Ablation no-meta-learning** — hand-set default genome (documented in
   code), same acquisition family.
8. **Ablation no-uncertainty** — champion genome with sigma forced
   constant, uncertainty bonus and Thompson scale zeroed.
9. **Ablation no-shrinkage** — champion selected by raw inner-campaign
   mean on set A without LCB shrinkage or nested set-B confirmation.

## 5. Policy genome and meta-learning (RSI v2)

Genome (bounded, documented in code): sigma scale s0, sigma decay,
uncertainty bonus, uncertainty decay, inheritance weight, novelty weight,
within-batch redundancy weight, exploration-budget fraction (Rec. 17:
that fraction of each batch chosen by uncertainty/novelty among
near-band candidates), Thompson scale (Rec. 11), recalibration strength,
residual λ, target offset.
Acquisition: DESIGN §2.1 (log P_band + bonuses − sequential redundancy
penalty on 64-dim sketch cosine, updated in blocks of 50 picks).

Meta-evolution on complex meta pool only:
- Inner campaign: candidate pool 25,000 sampled from meta, budget 2,500,
  batch 500, cross-fitted mu/sigma, oracle = real meta labels.
- Population 28 (seeded with greedy-equivalent, UCB, hand-default genomes
  + random), generations 14, each policy evaluated on 6 paired inner
  configs per generation (configs rotate per generation; set A).
- Selection fitness = mean in-band rate − 1.0·SE across configs
  (LCB shrinkage); elitism 4, tournament selection, uniform crossover,
  Gaussian mutation (σ = 15% of bound width), bounds enforced.
- **Nested validation (Rec. 9):** top-5 genomes by set-A fitness plus
  greedy-equivalent genome re-evaluated on disjoint config set B
  (12 configs, different pools/seeds). Champion = best set-B LCB;
  if champion does not beat greedy-equivalent on set B, deploy
  greedy-equivalent and report that decision.
- All genomes, fitnesses, genealogy logged (Rec. 15/20).

## 6. Diagnostics (reporting only, never selection)

- Oracle upper bound (Rec. 1): max achievable in-band @10k in test pool
  and greedy's fraction of it — computed after campaigns from pool labels,
  disclosed as post-hoc diagnostic.
- Surrogate error structure on meta (Rec. 12): residual vs sigma, GC,
  predicted level.
- Evolved genome values interpreted biologically/search-wise in report.

## 7. Compute feasibility and reduced-version rule

Smoke first (2 seeds, budget 2,000, reduced meta-evolution) to verify
plumbing and timing. Full run as above if smoke timing extrapolates to
< ~3 h wall on the shared VM; otherwise the preregistered reduced version
is: seeds 1000–1004 (5 seeds), all arms, same budget — declared in the
report as reduced, never silently shrunk. Meta-evolution size is not
reduced (it is the intervention).

## 8. Reporting

RSI_V2_REPORT.md: all arms mean±SD, paired differences vs greedy and
UCB-greedy, ablations, champion genome + interpretation, adoption/
rollback log summary, failure cases, verdict on "powerful or still
loses and why", next iterations ranked (incl. DeepSeek/ChatGPT-strongest
input when arrived, as v2.1 candidates). Nulls as-is. Nothing published.
