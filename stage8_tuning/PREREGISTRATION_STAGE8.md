# Stage 8 Preregistration — Genome Tuning (validation only) + Faster Thompson

Sealed before any Stage 8 run, 2026-12-20. Arena/protocol as Stage 6/7
(Kircher saturation MPRA, HIT Value≥0.30, INIT=20 shared initial revealed
mutants per element×seed, batch=10, leave-base-element-out ridge prior,
sigma from prior). Nothing published.

## Question
Stage 7: v2 genome 8.16% @200 > Thompson RSI 7.35% > Greedy-P 6.61%;
genome value +1.127 pp, operator restriction ~0; Thompson catches v2 by
1000 queries but adapts too slowly (prior strength 20, hit-only reward,
O1 still 32% of late queries). Stage 8 tests (a) can tuning the v2 genome
terms on validation elements only beat the original genome on sealed test
elements; (b) can a faster Thompson (weaker prior / value-shaped reward /
discounting, selected on validation) beat original Thompson and reach v2
parity earlier than 1000 queries?

## Data discipline (sealed test)
- Tuning/selection use ONLY the 6 Stage 6 validation elements
  (ZRSh-13h2, GP1BA, UC88, LDLR.2, TERT-GAa, PKLR-48h). Note: these were
  also used in Stage 6 pilot to pick best_fixed mix — disclosed reuse.
- The 23 test elements are untouched until the final sealed test run,
  after champion genome and fast-Thompson config are frozen to disk.
- Tuning seeds 100–105; fresh validation selection seeds 200–207
  (never used in meta-evolution/screening). Test seeds 0–5 (as Stage 7).
- Deterministic per-campaign RNG seed = crc32(element|seed), so initial
  revealed set is identical across arms within element×seed (Stage 7 used
  Python hash(), process-randomised; this is a disclosed reproducibility
  fix, inits therefore differ from Stage 7, pairing within Stage 8 exact).

## Genome tuning (meta-evolution, validation only)
Genome score (pool, measured only), 7 tunable parameters:
  score = P_sharp(sigma*sharp) + w_inh*exp(-d_hit/r_inh)
        + w_nov*min(1, d_rev/r_nov) − w_red*sum_batch exp(-|pos-bp|/r_red)
Original v2: sharp .40, w_inh .47, r_inh 15, w_nov .38, r_nov 50,
w_red .41, r_red 10.
Bounds: sharp [.15,1.0], w_inh [0,1.2], r_inh [3,40], w_nov [0,1.0],
r_nov [10,120], w_red [0,1.0], r_red [3,30].
Meta-evolution: population 20 (original + 9 Gaussian perturbations of
original in normalised space sd .15 + 10 uniform-in-bounds), 12 generations,
elitism 4, tournament size 3, uniform crossover, Gaussian mutation sd .12
(normalised, clipped to bounds), RNG seed 8. Fitness = mean hit rate @200
over 6 validation elements × 6 tuning seeds (36 campaigns/genome).
Champion selection (winner's-curse guard): top-5 distinct genomes by tuning
fitness re-evaluated on fresh validation seeds 200–207 (48 campaigns each);
champion = argmax fresh-seed hit rate @200. Original genome also evaluated
on fresh seeds for the overfitting audit (not eligible as champion; the
tuned-vs-original comparison is the sealed-test gate).

## Faster Thompson variants (screen + select on validation)
Operator bandit as Stage 6/7 (O1 surrogate-top, O2 hotspot±15, O3
position-exploit, O4 window, O5 random; pick argmax P(hit) in operator
pool). Config axes: prior strength, initial mix, reward, discount
(alpha/beta decayed toward initial prior by gamma per batch).
alpha0 = 1 + strength*mix0; beta0 = 1 + strength*(1-mix0)*0.2 (Stage 7 form).
Value-shaped reward: r = clip((Value+0.2)/0.5, 0, 1) if measured else 0;
alpha += r, beta += 1−r. Hit reward: alpha += hit, beta += 1−hit.
Variants (preregistered, 8):
1. thompson_orig: strength 20, mix0 [.6,.2,.1,.05,.05], hit, gamma 1
2. fast_prior5: strength 5, else orig
3. fast_prior2: strength 2, else orig
4. fast_value: strength 20, value reward, else orig
5. fast_discount: strength 20, hit, gamma .95/batch
6. fast_combo: strength 5, value, gamma .95
7. fast_combo2: strength 2, value, gamma .90, mix0 [.34,.22,.22,.11,.11]
8. fast_combo3: strength 5, value, gamma .90
Screen: all 8 on validation × tuning seeds, budget min(500, universe),
primary screen metric hit rate @200. Selection: top-3 fast variants
re-evaluated on fresh validation seeds; champion fast config = argmax
fresh hit rate @200 (tie-break @500). Original also evaluated fresh for audit.

## Sealed test arms (6, equal budget/prior/init)
1. greedyP — pool argmax P(hit)
2. v2_original — genome, original parameters
3. v2_tuned — genome, champion tuned parameters (frozen pre-test)
4. thompson_original — variant 1
5. thompson_fast — champion fast config (frozen pre-test)
6. best_fixed — generation fixed mix [0,.5,.3,.1,.1] (Stage 6)
One campaign per element×seed×arm to min(1000, universe):
23×6×6 = 828 campaigns. Checkpoints 200 (all 23 elements, primary),
500/1000 on scaling subset universe≥1000 (15 elements, as Stage 7).
Paired across element×seed units, bootstrap CI 10k resamples (seed 7).

## Gates (primary checkpoint 200, all elements, unless stated)
- G1 v2_tuned > v2_original (paired point >0; CI reported)
- G2 v2_tuned > greedyP, with practical bar tuned−greedyP ≥ +1 pp
  reported separately (both must hold for full pass)
- G3 thompson_fast > thompson_original @200
- G4 parity-earlier: on scaling subset, parity = paired diff vs
  v2_original ≥ −0.25 pp at a checkpoint. Fast must reach parity at
  200 or 500 while original Thompson does not reach parity at that
  same checkpoint. (Stage 7 original: −0.92 @200, −0.40 @500, −0.13
  @1000 scaling subset — parity only @1000 by this definition.)
Secondary: fast vs greedyP (+1 pp bar), tuned/fast at 500/1000,
incremental windows, operator usage by window, generation yield.
Terminology: tuned genome = meta-learned acquisition, not RSI.
Thompson = operator-bandit RSI mechanism; "powerful RSI" only if fast
Thompson beats v2_tuned at some checkpoint CI>0 and +1 pp vs greedyP.

## Overfitting audit (preregistered)
For champion genome and fast Thompson: tuning-seed validation hit rate,
fresh-seed validation hit rate, sealed-test hit rate @200, and the gaps
(tuning−fresh, fresh−test), alongside original-genome/original-Thompson
fresh-validation vs test gaps as no-selection controls. Parameter distance
of tuned genome from original reported. Selection counts disclosed
(genomes evaluated, Thompson variants screened).

## Verification
Independent ledger recomputation: campaigns, budgets exact, duplicates 0,
checkpoint hit rates recomputed from ledger (max diff), generation yield,
champion configs in test ledger match frozen selection files. Nulls as-is.
