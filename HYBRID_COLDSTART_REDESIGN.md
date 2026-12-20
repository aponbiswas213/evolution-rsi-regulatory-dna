# Hybrid cold-start redesign: no champion, genome evolves from scratch

Date: 2026-12-21. Status: design evaluation, nothing run/published.
Inputs: HYBRID_MODEL_DESIGN.md, hybrid_lnp/H1_REPORT.md (toehold null),
COLDSTART_ARENA_SEARCH.md (EMG top, protein second), Stages 1–12 lessons.

## Verdict on original hybrid in cold-start

Original hybrid assumes a frozen evolved champion meta-trained on development
contexts. Cold-start deletes exactly that asset. Three components break:

1. **Frozen genome → nothing to freeze.** Weights (mean/uncertainty/novelty/
   redundancy/Pareto) were the proven +1.1–1.8 pp component. From scratch they
   are uninformative priors; shrinkage-to-frozen becomes shrinkage-to-arbitrary.
2. **Detector → uncalibrated.** H1 detector fired 90% with dev-calibrated
   thresholds because cross-context calibration was always poor. Cold-start has
   no dev contexts from the target arena, so thresholds are guesses; a detector
   that always fires = online always on = Stage 11 harm with extra steps.
3. **Generator → pure tax until proven.** H1 generator waste 55/300 queries
   (exact-match mutants almost never in pool); Stage 5 yield 0.13%. In
   cold-start, generated candidates additionally lack surrogate training data
   nearby, so ranking them is least reliable exactly when budget is scarcest.

What survives: Thompson/Pareto selection (prior-free), version ledger +
rollback discipline, equal-total-budget fairness, sign-constrained scalar
adaptation, propensity logging. Redesign keeps those, replaces champion with
**genome evolution inside the campaign**.

## Redesigned architecture (cold-start hybrid, CSH)

Two nested loops, both starting empty, every oracle call charged:

**Inner loop — candidate evolution.** Population of candidates (EMG decoder
configs / protein mutants / formulations) evolved by mutation/recombination,
selected by Pareto Thompson over surrogate posteriors trained only on labels
bought so far in this campaign. No pretrained encoder/surrogate for any arm.

**Outer loop — policy genome evolution.** Policy genome = acquisition weights
(mean, uncertainty, novelty, redundancy, Pareto contribution), exploration
fraction, generator fraction, recalibration/round size. Population of ~12–20
genomes; each genome's fitness = campaign progress (hypervolume / accuracy
per label) over a sliding window of rounds it governed, evaluated by
interleaving genomes across rounds (round-robin blocks) so fitness comparisons
share the same campaign history — no separate validation budget, no
counterfactual oracle needed. Selection/mutation of genomes every K rounds;
champion genome governs exploitation blocks; rollback if champion's block
performance falls below population median for 2 consecutive blocks.

Key differences from failed online RSI (Stages 11–12):
- Genome fitness is **measured campaign outcome**, not associational fit on
  queried points → no anti-inheritance flip mechanism.
- Adaptation is **population selection**, not gradient/logistic update → sign
  flips require a genome carrying them to actually win blocks.
- No frozen centre needed; shrinkage replaced by population diversity +
  elitism cap (champion ≤50% of rounds until it wins ≥3 blocks).

**Detector, recalibrated honestly.** No absolute thresholds. Detector becomes
relative: shift declared only if calibration error / residual CUSUM exceeds
its own campaign-to-date distribution by preregistered quantile (e.g. >90th
percentile of past rounds) with hysteresis (2 consecutive rounds) and cooldown
(≥3 rounds). Detector output only modulates exploration fraction and genome
mutation rate — it cannot switch online adaptation on/off, because genome
evolution is always on. This removes H1's 90%-fire failure mode by
construction: firing rate is bounded ~10% of rounds by the quantile rule.
Detector ablation (fixed exploration) must be run; if detector adds nothing,
publish that.

**Generator budget cap.** Generator fraction starts at 0. It earns budget only
by measured yield: after each block, generator yield = fraction of generated
candidates with real labels beating current Pareto front / entering population
top-quartile. Cap = min(20%, 2× measured yield share), updated per block;
yield <2% over ≥50 generated → generator off for campaign (Stage 5/H1 rule).
In pool-constrained retrospective arenas, generated candidates count only on
exact-match real labels, waste charged. In EMG config space, every generated
config is evaluable on bought labels — generator waste is compute, not labels,
so cap applies to evaluation slots instead.

**Cold-start seeding.** Round 0: space-filling / diversity-maximal initial
batch, identical for all arms, charged to budget. Genome population seeded
with diverse corners (pure greedy, pure uncertainty, pure novelty, balanced,
Pareto-heavy) — the frozen-from-scratch baselines are literally members of
the initial population, so CSH can only win by selection improving on them.

## Pilot gates vs frozen-from-scratch

Primary arena EMG (GRABMyo, per arena search), protein as second.
Arms, equal total label budget incl. exploration/detector/genome blocks:
(a) frozen-from-scratch fixed policy (best corner genome, never adapted),
(b) greedy, (c) contextual bandit over strategies, (d) fixed evolution
(candidate evolution, fixed policy genome), (e) CSH full,
(f) CSH no-detector, (g) CSH no-generator, (h) oracle strategy (reporting).

Preregistered gates:
- **G0 kill-checks first:** strategy-ranking flip (arena search K1), horizon
  ≥20 decision rounds, co-measured objectives. Fail → no pilot.
- **G1 primary:** CSH beats frozen-from-scratch AND bandit AND fixed evolution
  on primary endpoint (EMG: future-day accuracy per calibration minute;
  protein: hypervolume/hit rate @ budget), cluster bootstrap (user/landscape)
  CI excludes 0, majority of units, no catastrophic unit loss.
- **G2 mechanism:** champion genome at campaign end differs from all seed
  corners and its blocks beat seed-corner blocks; ablation (d) loses to (e).
  If CSH wins but genome never changed, claim is candidate evolution, not RSI.
- **G3 detector/generator honesty:** detector firing rate 3–25% of rounds;
  generator yield and cap trajectory reported; ablations (f)/(g) reported
  win or lose.
- **G4 tax accounting:** genome-block interleaving cost quantified — CSH
  rounds governed by non-champion genomes vs frozen arm's all-champion rounds;
  win must survive including that tax (it is inside equal budget by design).
- Kill: G1 fails, or genome population collapses to seed corner in >80% units
  (cold-start evolution found nothing), or detector ablation ties CSH and
  generator cap hits 0 everywhere (hybrid = fixed evolution, publish negative).

## Risks / honest limits

- Interleaved genome fitness is confounded by campaign phase (early rounds
  easier gains); mitigate by block randomisation + phase-normalised fitness,
  disclose residual confounding.
- Population 12–20 genomes × blocks may still be validation-tax heavy at
  horizon 20; preregister population size by horizon, smaller if shorter.
- EMG config evolution may be dominated by recalibration strategy, not genome
  weights; G2 mechanism gate catches false attribution.
- Novelty: Self-CMA-ES / meta-black-box precedents exist; defensible gap is
  interleaved in-campaign policy-genome evolution + rollback + equal label
  budget + cold-start real bio data + frozen-from-scratch discipline.
  Absence in search ≠ proof; formal search required.

## Recommendation

Do not port original hybrid to cold-start. Run CSH only after EMG K1
ranking-flip kill-check passes; preregister G0–G4 before touching future-day
labels. If K1 fails, cold-start does not rescue RSI and that negative, with
frozen-from-scratch discipline, is the publishable result.
