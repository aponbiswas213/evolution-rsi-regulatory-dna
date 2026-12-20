# Stage 9 Preregistration — Shrinkage Tuning (LOEO-CV) + Thompson Consolidation

Sealed before any Stage 9 run, 2026-12-20. Arena/protocol as Stage 6/7/8
(Kircher saturation MPRA, HIT Value≥0.30, INIT=20 shared initial revealed
mutants per element×seed, batch=10, leave-base-element-out ridge prior,
sigma from prior, crc32(element|seed) campaign RNG). Nothing published.

## Question
Stage 8: genome tuned on 6 validation elements overfit them (+1.28 pp
fresh-validation, −0.178 pp sealed test vs original v2 genome); fast
Thompson (fast_combo2) edged original Thompson @200 (+0.101 pp, CI incl. 0)
but trailed @500/@1000 because discounting+value reward keep exploring weak
operators late. Stage 9 tests the two Stage 8 next-ranked fixes:
(a) shrinkage of the tuned genome toward the original v2 genome, with the
shrinkage weight λ selected by leave-one-validation-element-out (LOEO)
cross-validation — never on test elements;
(b) Thompson consolidation: fast adaptation early, frozen incumbent
allocation late.

## Data discipline / honest reuse disclosure
- Tuning/selection use ONLY the 6 Stage 6/8 validation elements
  (ZRSh-13h2, GP1BA, UC88, LDLR.2, TERT-GAa, PKLR-48h).
- The 23 test elements are untouched by Stage 9 tuning/selection and are
  run once, after λ* and the shrunk genome are frozen to disk.
- DISCLOSED ADAPTIVE REUSE: these 23 elements were already the Stage 7/8
  test set, and Stage 9's design was motivated by Stage 8 test results.
  Stage 9 sealed-test numbers are therefore not pristine confirmatory
  evidence; they are a pre-registered re-test on a reused test set.
  Effect sizes must be read with that inflation risk.
- Seeds: tuning 100–105, fresh selection 200–207 (as Stage 8); LOEO
  held-element evaluation seeds 300–311 (new, never used in any tuning or
  selection); test seeds 0–5 (as Stage 7/8, identical inits across arms).

## (a) Shrinkage tuning with LOEO-CV
Genome and original v2 parameters as Stage 8:
  score = P_sharp(sigma*sharp) + w_inh*exp(-d_hit/r_inh)
        + w_nov*min(1, d_rev/r_nov) − w_red*sum_batch exp(-|pos-bp|/r_red)
  original: sharp .40, w_inh .47, r_inh 15, w_nov .38, r_nov 50,
            w_red .41, r_red 10. Bounds as Stage 8.
Shrinkage path from original g0 to a tuned genome g1 at weight λ:
  weight/sharp parameters (sharp, w_inh, w_nov, w_red): linear,
    g(λ) = (1−λ)·g0 + λ·g1;
  radius parameters (r_inh, r_nov, r_red): geometric (log-space),
    g(λ) = g0^(1−λ) · g1^λ.
  λ grid: {0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 1.0}.
LOEO procedure (proper: the held element influences nothing upstream):
  For each held validation element h (6 folds):
  1. Meta-evolution exactly as Stage 8 (pop 20 = original + 9 Gaussian
     perturbations sd .15 normalised + 10 uniform; 12 generations,
     elitism 4, tournament 3, uniform crossover, mutation sd .12;
     RNG seed 8 every fold) with fitness = mean hit rate @200 over the
     other 5 validation elements × tuning seeds 100–105.
  2. Champion_h: top-5 distinct genomes by tuning fitness re-evaluated on
     the same 5 elements × fresh seeds 200–207; champion = argmax.
  3. Evaluate the shrinkage path original→champion_h at every λ on the
     held element h only, seeds 300–311, hit rate @200. λ=0 is the
     original genome (no-selection control within each fold).
λ selection: λ* = argmax over grid of LOEO mean hit rate @200
(6 held elements × 12 seeds = 72 campaigns per λ; tie-break smaller λ).
LOEO gain = LOEO(λ*) − LOEO(0). If LOEO gain ≤ 0, λ* is set to 0, the
shrinkage hypothesis is reported as a null, and the recommendation is to
STOP genome tuning on this validation set (more validation elements would
be required; none are available without a new dataset).
Final shrunk genome (frozen pre-test): shrinkage path at λ* from original
to the Stage 8 champion tuned genome (tuned/selected on all 6 validation
elements in Stage 8; frozen_configs.json there). Disclosed assumption:
λ selected from fold champions transfers to the full-validation champion
direction. Normalised parameter distance shrunk-vs-original and
tuned-vs-original reported.

## (b) Thompson consolidation (fixed a priori, no tuning)
- thompson_fast: Stage 8 champion fast_combo2 exactly (strength 2,
  mix0 [.34,.22,.22,.11,.11], value-shaped reward, discount γ=.90/batch).
- thompson_consolidate: identical to thompson_fast for queries 1–200.
  At the batch boundary reaching 200 queries, freeze incumbent allocation:
  p_op = P(op = argmax Thompson draw) under the fast posterior at that
  moment, estimated by 20,000 Monte Carlo beta draws (campaign RNG,
  consumed only after query 200, so the ≤200 prefix is untouched).
  For queries 201–1000 operators are sampled iid from fixed p; no
  alpha/beta updates, no discounting.
  AMENDMENT (pre-run, after smoke only, no Stage 9 results seen): the
  originally drafted p_op ∝ alpha/(alpha+beta) was replaced because a
  smoke campaign showed it is near-uniform (≈0.19–0.21 per operator),
  i.e. it does not freeze the incumbent allocation but erases it.
  Win-probability p is the allocation Thompson itself would use at the
  freeze moment.
  Freeze point 200 is fixed from the Stage 8 diagnosis (fast ≥ original
  @200, behind @500), not tuned in Stage 9. By construction consolidate
  ≡ fast through query 200 in every campaign (verified from ledger).
- thompson_original: Stage 7/8 config (strength 20, mix0
  [.6,.2,.1,.05,.05], hit reward, γ=1).
Validation audit only (not selection): fast/original/consolidate on
6 validation elements × fresh seeds 200–207, budget 500.

## Sealed test arms (6, equal budget/prior/init)
1. greedyP — pool argmax P(hit)
2. v2_original — original genome
3. v2_shrunk — shrunk genome at λ* (frozen pre-test; = original iff λ*=0)
4. thompson_original
5. thompson_fast — fast_combo2
6. thompson_consolidate — fast-early/freeze-late as above
23 elements × 6 seeds × 6 arms = 828 campaigns, budget min(1000, universe).
Checkpoints: 200 (all 23, primary for genome gates), 500/1000 on scaling
subset universe≥1000 (15 elements, primary for consolidation gates).
Paired across element×seed units, bootstrap CI 10k resamples (seed 7).

## Gates
Genome (primary @200, all elements):
- G1 v2_shrunk > v2_original (paired point >0; CI reported). If λ*=0,
  G1 is a null by construction and reported as such.
- G2 v2_shrunk > greedyP with practical bar shrunk−greedyP ≥ +1 pp
  (both must hold for full pass; original−greedyP reported alongside).
- G0 (selection gate, validation only): LOEO gain at λ* > 0. Failure ⇒
  recommend stopping genome tuning on this validation set.
Consolidation (scaling subset; consolidate ≡ fast @200 by construction):
- G3 thompson_consolidate > thompson_fast @1000 (paired point >0, CI).
- G4 thompson_consolidate > thompson_original @500 (paired point >0, CI;
  @1000 reported).
- G5 practical: consolidate−greedyP ≥ +1 pp at @200 (all elements) or
  @1000 (scaling), reported separately; parity vs v2_original
  (diff ≥ −0.25 pp) at 500/1000 scaling reported.
Secondary: all arms @200/500/1000, incremental windows 201–500/501–1000,
operator usage by window, frozen allocation distribution, generation
yield, per-element λ curves.
Terminology: shrunk genome = meta-learned acquisition, not RSI. Thompson
arms = operator-bandit RSI mechanism; "powerful RSI" only if a Thompson
arm beats v2_original CI>0 at some checkpoint and +1 pp vs greedyP.

## Overfitting audit (preregistered)
LOEO λ curve (mean ± per-element), λ* and LOEO gain with paired CI vs
λ=0; fold champions and their distances from original; Stage 8 champion
path evaluated on validation fresh seeds (audit only); tuning→LOEO→test
hit-rate gaps for shrunk vs original (no-selection control); Thompson
validation-audit vs test gaps for fast/original/consolidate; selection
counts disclosed (genomes evaluated per fold, λ grid size, Thompson
configs: 0 tuned in Stage 9). Adaptive test-reuse disclosure above
repeated in report.

## Verification
Independent ledger recomputation: campaigns, budgets exact, duplicates 0,
checkpoint hit rates recomputed (max diff), init identical across arms,
consolidate≡fast ledger prefix (orders ≤200) identical per campaign,
generation yield, frozen λ*/genome in test match selection files.
Nulls reported as-is; nothing published.
