# RSI v2 Design — Making the RSI Powerful (honestly)

**Date:** 2026-12-20 · **Directive (Apon):** "We need to make the RSI powerful."
**Status:** design + preregistration written before any RSI-v2 test campaign.
Stage 4 (Gosai) is separate and untouched by this work. Nothing published.

## 0. Why RSI v1 lost (diagnosis, from Stages 1b/2/3)

1. **Policy space too small and too close to greedy.** RSI v1 adapted a
   mixture over four operators (inherit/greedy/explore/diverse), all of which
   are perturbations of the same closeness ranking. The best point in that
   space is approximately "be greedy", so RSI could at best rediscover
   greedy, paying dilution costs on the way (Stage 3: greedy 6.81% >
   evolution 6.42% > RSI 6.33% transfer in-band).
2. **Validation noise → winner's curse.** One campaign produces 4 proposal
   rounds; validation margins (~0.07 pp) were the same size as validation
   noise. Loosening adoption (Stage 3, 23/40 adopted) made transfer *worse*;
   tightening it (Stage 2, 3/40) mostly froze the policy. A single campaign
   simply does not generate enough evidence to certify small policy gains.
3. **Diversity-as-noise.** Pool-constrained evolution's inheritance/diversity
   terms diluted a strong surrogate's ranking. Diversity was applied
   globally (penalise similarity to everything queried), not where it can
   pay: inside a batch, among near-equal top candidates whose surrogate
   errors are correlated.
4. **Too little experience.** Policy learning happened inside one 10k
   campaign, from scratch, every seed. Humans don't relearn how to search
   from zero each experiment; RSI v1 did.

**Greedy's actual weaknesses** (what a powerful RSI must exploit — greedy is
not optimal, it is just hard to beat with noise):
- Greedy ranks by |prediction − target|. The quantity that matters is
  **P(true label in band | sequence)**, which depends on per-sequence
  predictive uncertainty and calibration, not only on the predicted mean.
  Two sequences both predicted 13.5 are not equal if one's prediction is
  trustworthy and the other's is a guess.
- Greedy takes the top-500 batch as-is: near-duplicate motif patterns whose
  surrogate errors are correlated — if the surrogate is wrong about that
  pattern, the whole batch fails together.
- Greedy is myopic: it never spends a query to *learn* something that makes
  the remaining 9,500 queries smarter (information gain), nor does it adapt
  its exploration/exploitation balance over the campaign horizon.
- Greedy cannot adapt to a new context (medium/cell type): when the
  surrogate prior is systematically biased in the target context, greedy
  keeps trusting it the same way at query 9,000 as at query 500.

## 1. Apon's framing, kept: sequence → pattern → trait

Mutations create/destroy/strengthen/re-space patterns (TF motifs, core
promoter elements, GC, motif order/orientation/distance); the trait is real
measured expression; evolution selects favourable patterns. RSI v2 keeps
this and adds the missing level: **the search policy itself is a genome**
that evolves over *many* campaigns, so the system learns which patterns of
*searching* (how much to trust the surrogate, where uncertainty pays, how
much batch redundancy to tolerate, when to explore) actually produce
in-band traits under a fixed measurement budget.

## 2. Architecture

### 2.1 Acquisition-function family (the policy genome)

Every candidate sequence x gets, from the surrogate ensemble:
- `mu(x)` — predicted expression (PREDICTION, labelled as such);
- `sigma(x)` — calibrated per-sequence predictive SD (bagged-ridge ensemble
  disagreement mapped through a calibration fit on held-out meta data;
  Stage 3's λ-ensemble SD was uninformative, ρ≈0 vs |error|, because λ
  variants are near-identical models — bagging over data subsets is the fix
  to be verified on meta data before the test).

Acquisition score (higher = query sooner):

```
score(x) = log P_band( mu_cal(x),  s_t * sigma(x) )          # calibrated hit probability
         + a_unc  * g_t * z(sigma(x))                        # uncertainty bonus (info gain), horizon-decayed
         + a_inh  * z(parent_similarity(x))                   # inheritance: similarity to revealed in-band parents
         + a_nov  * z(novelty(x))                             # novelty vs queried set
         - sequential within-batch redundancy penalty          # see below
```

- `mu_cal` = affine recalibration of `mu` fit on revealed labels so far
  (context adaptation: if the prior is biased in the new medium, the policy
  corrects the aim point — greedy cannot).
- `s_t`, `g_t`: exploration scales that decay with campaign progress
  `t = queries_used / budget`, parameterised by genome (initial value +
  decay rate): early queries may buy information, late queries must cash in.
- **Within-batch redundancy:** batch is built sequentially; each pick
  penalises remaining candidates by `a_red * max cosine similarity to
  already-picked batch members` (feature-space). Diversity only where
  candidates are near-equal — not global dilution.
- Genome = {s0, s_decay, a_unc, unc_decay, a_inh, a_nov, a_red,
  recalibration strength, residual-update λ}. Greedy is (approximately) a
  point in this space (all a_* = 0, s→const, no recalibration), so RSI v2
  can only lose to greedy through estimation error, not by construction —
  which is exactly what the meta-learning + shrinkage machinery must prevent.

### 2.2 Two-level evolution

- **Level 1 (candidates):** as before, pool-constrained selection of
  sequences (literal mutation remains a stated limitation; see §6).
- **Level 2 (policies):** a population of policy genomes evolves over
  **many simulated inner campaigns** on development (complex-medium) data:
  each inner campaign hides labels behind the same oracle interface, fixed
  budget, disjoint prior/candidate slices. Policy fitness = in-band hit
  rate across inner campaigns (real revealed labels only). Selection,
  crossover, mutation of genome parameters; elitism with shrinkage (§2.3).
  This replaces "learn the policy inside one campaign" with "arrive at the
  test campaign with a policy already selected by hundreds of campaigns of
  experience" — the single biggest change from v1.

### 2.3 Shrinkage / Bayesian adoption (killing the winner's curse)

- Policy fitness estimates are **shrunk toward the population mean** by
  their standard error (empirical-Bayes): a policy that looks best on few
  campaigns is discounted exactly by how noisy that estimate is.
- **Nested validation:** genomes evolve on inner-campaign set A; the
  champion must re-confirm on a disjoint inner-campaign set B (different
  pools/seeds) before it is versioned as the deployed policy. Selection
  never sees B. This is the direct antidote to Stage 3's winner's curse.
- **Rollback preserved:** deployed policy versions are logged; if the
  champion does not beat the greedy-equivalent genome on nested validation
  by a preregistered margin, the system deploys the greedy-equivalent
  (i.e., it can decide "greedy is best here" — itself a learned conclusion,
  reported as such, not hidden).
- During the test campaign, only the cheap, low-variance adaptations run
  (recalibration, residual update, horizon decay) — no more 8-candidate
  policy proposals validated on noise.

### 2.4 Budget allocation as genome

Exploration fraction over time, uncertainty bonus decay, and the
validation-vs-search split in meta-training are genome/meta parameters,
selected by inner-campaign fitness — not hand-tuned on the test context.

### 2.5 Transfer mechanism

Policy genome + surrogate prior are developed in complex medium and frozen;
in defined medium only label-driven recalibration/residual updates adapt
(using labels revealed by the campaign itself, counted in budget). No
defined-medium label is used in meta-training, calibration fitting, or
policy selection.

## 3. What is genuinely RSI vs meta-optimisation by us (honesty box)

- **Genuinely RSI:** the system improves its own search policy from
  experience — policy genomes are proposed by variation of previous
  policies, selected by measured campaign outcomes, versioned, and rolled
  back if nested validation does not confirm improvement. The deployed
  policy is not hand-designed; its parameter values are whatever selection
  produced, and we report them and interpret them after the fact.
- **Meta-optimisation by us (not RSI):** we chose the acquisition family,
  genome parameterisation, inner-campaign simulation design, and shrinkage
  rule. That is human design of the *space* in which self-improvement
  happens — the same sense in which evolution's rules are given and
  adaptation happens inside them. We do not claim the system invented its
  own representation.
- The ChatGPT evolution report (fetched separately, not waited for) plugs
  in at: (a) §2.1 operator/diversity design, (b) §2.2 selection-pressure /
  population-size choices, (c) interpretation of evolved genome values
  against biological evolution's rules. Any change it motivates after the
  preregistration is a *new* preregistered iteration (v2.1), not a silent
  edit.

## 4. Fairness accounting (equal budget, equal information)

- **Meta-training labels:** all complex-medium labels used anywhere in
  RSI-v2 development (meta pool = complex_dev + complex_val + complex_eval,
  223,799 sequences) are given to **every guided baseline as prior data**
  (greedy, fixed evolution, RSI v1, RSI v2 and ablations all train their
  initial surrogate on the identical meta pool). RSI v2's only advantage
  may be its policy — not extra labels. This makes greedy *stronger* than
  in Stage 3 (10k prior → 223.8k prior); absolute numbers will not be
  comparable to Stage 3, and we say so.
- **Test budget:** every arm gets exactly 10,000 oracle queries in defined
  medium, batch 500, same seeds, same candidate pool, duplicates forbidden.
- **Compute** is reported per arm (meta-training compute is RSI v2's extra
  cost and is disclosed, not hidden; it buys policy, not labels).
- Ablations share the same prior/budget so gains can be attributed:
  no-meta-learning (genome = hand-set defaults), no-uncertainty
  (a_unc = 0, constant sigma), no-shrinkage (champion selected on set A
  only, no nested confirmation).

## 5. Why this should beat greedy — and how it could still lose

Should win if: calibrated P(band) ranking > closeness ranking (uncertainty
is real and estimable), batch redundancy penalty removes correlated
failures, recalibration corrects cross-medium aim bias, and meta-learned
exploration decay buys information early that pays within 10k queries.
Could still lose if: sigma(x) is uninformative even bagged (then P(band)
≈ closeness and we are back to greedy-plus-noise), inner-campaign optimum
does not transfer across media, or 10k budget is already in the regime
where myopic exploitation is near-optimal. Each failure mode maps to an
ablation/diagnostic in the preregistration, so a loss is still informative.

## 6. Limitations carried forward

Pool-constrained candidate evolution (no literal sequence mutation/
recombination — the pool is the measured universe); linear k-mer surrogate
family; retrospective oracle campaigns, no wet-lab validation; single
species/reporter; band prevalence differs across media (prevalence-
normalised lift reported alongside raw rate). No novelty/"ideal" claim.

## 7. External-model input protocol (ChatGPT + DeepSeek, Apon addendum)

Two external reports are being fetched separately (not waited for):
- **ChatGPT** — evolution theory/rules report (biological evolution's rules,
  evolutionary-algorithm formalisation, application to choosing the best in
  RSI). Plugs into §2.1–2.2 (operators, diversity, selection pressure,
  population sizing) and interpretation of evolved genome values.
- **DeepSeek** — adversarial engineering critique + powerful-RSI
  architecture proposals. Plugs into §2.1 acquisition family, §2.3
  adoption/shrinkage, §4 fairness/compute accounting, and failure-mode
  analysis.

Rules for incorporating either:
1. **No external claim is adopted on authority.** Each recommendation is
   translated into a concrete, falsifiable variant (genome parameter,
   operator, adoption rule, or ablation arm) and tested on meta
   (complex-medium) inner campaigns first.
2. A recommendation enters the deployed RSI v2 only if it improves
   nested-validation inner-campaign fitness under the same shrinkage rule
   as any policy genome (§2.3); otherwise it is reported as tested-and-
   rejected, with numbers.
3. Anything arriving after the preregistration that changes the test
   design becomes a preregistered v2.1 iteration / extra ablation arm —
   never a silent edit to the running test, and never tuned on
   defined-medium results.
4. External reports are cited as auxiliary input in the final report;
   authorship/claims remain grounded in local measurements.

## 8. External critiques merged (DeepSeek v3 + ChatGPT v2 critique, pre-test amendment)

Both external models converged, and their strongest points are adopted as
**additional preregistered arms/diagnostics** (amendment written before any
meta/test result was seen; original arms unchanged):

- **Validation tax (DeepSeek):** RSI v1 spent campaign-equivalent labels on
  validation, leaving less search budget than greedy; any adoption scheme
  must charge validation against itself. RSI v2/v3 therefore do policy
  learning on meta (historical) campaigns, not by taxing the test campaign.
- **Terminology honesty (both):** until a second-order meta-genome that
  modifies the search procedure itself is validated, the accurate name is
  **meta-learned bandit/evolutionary acquisition**, not unrestricted RSI.
  Report will place results on ChatGPT's evidence ladder (beats random <
  greedy < P(hit)-greedy < UCB/Thompson < static genome < frozen
  meta-learning < bandit < transfer) and state which rung is reached.
- **RSI v3 bandit arm (DeepSeek primary):** 5 strategies (Greedy-P,
  Thompson-band, UCB-band, PoolEvo/diversity, RandomDiv) under a Thompson
  bandit meta-controller with incumbent protection (Greedy-P ≥30% of
  adaptive batches), meta-learned Beta priors from inner campaigns,
  budget phases 1,000 init (Greedy-P) / 7,500 adaptive / 1,500 final
  confirmation (best posterior strategy frozen), all counted in the same
  10,000 budget. No policy-level evolution validation tax in test campaign.
- **Greedy-P baseline (both):** probability-of-hit greedy with the same
  calibrated surrogate given to RSI — the fairness-critical strong baseline.
- **Factorial hybrid arm (ChatGPT):** candidate-evolution × policy-genome
  hybrid (half batch each) to test interaction, not just main effects.
- **Acceptance gates (ChatGPT Part VIII):** G0 integrity, G1 beats strongest
  non-RSI comparator, G2 lower CI > +1 pp (DeepSeek proposed >2 pp vs best
  of Greedy-P/TS/UCB — reported as their bar, alongside preregistered
  paired >0 criterion), G3 online > frozen, G4 > bandit, G5 evolution
  contribution, G7 transfer, G8 cost accounting, G9 provenance/query ledger.
- **Genome identifiability:** frozen normalisation (z_sigma precomputed),
  no simplex weights, P(hit) is the sole target-utility term (no double
  counting with band distance except in greedy/evolution baselines).
- **Unverified external numbers** (DeepSeek's Gosai calibration slope,
  de-novo penalty, cross-species R²) are **not cited or used** until
  verified locally.
- Context-conditioned meta-learning and regime matrix C1–C10 are v2.1
  candidates, not silently added to this test.
