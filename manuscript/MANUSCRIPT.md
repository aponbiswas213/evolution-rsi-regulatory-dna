# Arena dependence of evolved and self-improving search policies for regulatory DNA design: ties with greedy in pool selection, gains over Greedy-P in saturation mutagenesis, under equal measurement budget on real MPRA data

**Author:** Apon Biswas

**Affiliation:** [PLACEHOLDER — Apon to confirm exact affiliation wording, e.g. School of Bioengineering, Dalian University of Technology, Dalian, China]

**Corresponding author email:** [PLACEHOLDER — Apon to fill]

**ORCID:** [PLACEHOLDER — optional, Apon to fill]

> **DRAFT — NOT SUBMITTED, NOT POSTED.** This manuscript was prepared as a
> package for the author's review. It must not be submitted to bioRxiv or
> anywhere else until the author has personally verified every claim,
> completed the explain-back checkpoint, and approved the final text
> (see `SUBMISSION_CHECKLIST.md`).

## Abstract

Regulatory DNA design — choosing promoter or enhancer sequences that
produce a desired gene-expression level — can be framed as search over
sequence patterns (sequence → pattern → trait). We asked whether
evolving the search policy itself, or letting it recursively improve
itself under equal measurement budget with held-out-label validation
and rollback, beats greedy active learning. We tested this in
preregistered retrospective campaigns replaying measurement campaigns
on real massively parallel reporter assay (MPRA) data, hiding labels
and revealing them only for queried sequences, across three arenas.
In **pool selection** (6,739,258 DREAM yeast promoters; Vaishnav yeast
complex→defined medium transfer; Gosai human HepG2→K562/SK-N-SH
transfer), guided search beat random ~2–3× and transferred across
contexts, but online policy RSI never beat greedy (weak proposer:
0/40 proposals adopted, tie; strict validation: −0.209 pp vs greedy in
transfer; loose validation after a surrogate upgrade, Spearman
0.599→0.741: −0.480 pp, winner's curse; human transfer: criterion
failed in K562, nominal within-noise edge in SK-N-SH). A meta-learned
policy genome evolved over inner campaigns stopped losing (6.12% vs
greedy 6.11% in-band, paired +0.009 pp, CI [−0.053,+0.071], a tie;
meta-learning ablation +0.86 pp, shrinkage/nested validation
+0.19 pp), and context-conditioning that genome on campaign state
tied greedy (+0.010 pp) while losing to the fixed genome (−0.222 pp),
winning only under a weak surrogate. In a **specificity arena**
(HepG2-high/K562-low/SK-N-SH-low, literal generation credited only on
exact match to a measured sequence), retrospective generation was
entry-gate underpowered (0.13% exact-match yield); probabilistic
Greedy-P was strongest (2.09% vs greedy 1.69%), and RSI's sole win was
learning to abandon generation. In a **saturation-mutagenesis arena**
(Kircher et al. 2019; ~99.8% of single substitutions measured, so
generated mutants carry real labels; 23 held-out elements), the
evolved policy genome beat Greedy-P by +1.48 to +1.82 percentage
points at 200 queries (8.19–8.45% vs 6.61–6.70% activating-mutant hit
rate, clearing a preregistered +1 pp practical bar), because
inheritance/novelty/redundancy terms exploit local hotspot structure
the surrogate cannot predict; operator-bandit RSI also beat Greedy-P
(+0.72 pp) but never the genome, operator restriction added nothing
(−0.03 pp), and re-tuning the genome on six validation elements
overfit them (+1.28 pp apparent, −0.18 pp sealed; shrinkage with
leave-one-element-out cross-validation repaired this to a tie).
An external kill-test on fresh saturation data (Siraj et al.; arms and
endpoint frozen before label download; 86 sealed test CREs, 4,128
campaigns) confirmed the direction but failed its preregistered gates:
frozen genome 18.99% vs Greedy-P 17.91% @200, +1.08 pp absolute
(CRE-cluster CI [+0.685,+1.480] pp), yet only +6.0% relative at ~14.5%
hit prevalence, below the ≥20% confirmation bar; Thompson again beat
Greedy-P (+0.81 pp) but not the genome (−0.27 pp), so no RSI claim is
made. Factorial attribution on development units (Stages 11–12) found
genome score terms +1.32 pp and Thompson selection +1.18 pp, while
online within-campaign self-modification was harmful unconstrained
(−3.12 pp, learning anti-inheritance from selection-biased queried
data) and, after sign-constrained/scalar/propensity-logged redesigns,
only tied the frozen policy (nested CV −0.059 pp); no online candidate
was frozen. All saturation effects are therefore reported in absolute
percentage points with prevalence context, not relative lift.
Conclusion: policy evolution's value is arena-dependent — no gain
where a rich pool and strong surrogate make greedy near-optimal, real
gain where revealed labels expose local structure — and validation
statistics (campaign noise, regime mixture, validation-element count,
prevalence-dependent effect framing) are the binding constraint on
self-improvement at every level tested. The saturation winner is a
meta-learned/evolved acquisition policy, not online RSI.

**Keywords:** regulatory DNA; promoter design; MPRA; active learning;
evolutionary search; recursive self-improvement; directed evolution;
negative result; preregistration; saturation mutagenesis; meta-learning; arena dependence; Greedy-P; external validation

## Introduction

Engineered biological systems need gene expression at chosen levels, in
chosen conditions. Promoters and enhancers are the control elements that set
those levels, and their activity is determined by sequence patterns —
transcription-factor binding motifs, core-promoter elements, and motif
grammar. This suggests a simple framing, which motivated this work:
**sequence → pattern → trait**. Mutating base pairs creates, destroys,
strengthens, weakens, or re-spaces patterns; the resulting expression trait
can be measured; favourable patterns can be selected across generations, as
in directed evolution. The open question we tested is whether the search
itself should also evolve: whether a system that studies its own campaign
history — which operators, exploration rates, and selection rules produced
improvement — and updates its own search policy, recursively, finds better
sequences under a fixed measurement budget than a fixed policy does.

Each ingredient of this idea already exists. Active learning has been used
to optimise regulatory DNA under measurement budgets, including leveraging
data across experimental conditions (Shen, Kudla & Oyarzún, 2025).
Reinforcement-learning and generative methods design regulatory sequences
against surrogate oracles, including in yeast two-media and human cell-line
contexts (TACO; Yang et al., ICLR 2025). Adaptive greedy evolutionary design
(AdaLead; Sinai et al., 2020) and oracle-guided in-silico directed evolution
of synthetic enhancers (Taskiran et al., *Nature* 2024) show that
surrogate-guided evolution works. Learned and meta-evolved genetic-algorithm
operators transfer across optimisation tasks (Lange et al., 2023). Recursive
self-improvement with matched budgets and rollback has been reported for
enzyme design (EnzymeRSI), and self-improving edit policies under oracle
budgets for protein design (SILO). A literature audit conducted before this
work (2026-12-20, `NOVELTY_AUDIT.md`) found no exact match for the specific
combination tested here — bounded RSI of an evolutionary regulatory-DNA
search policy, versioned, retained only if it beats the previous version at
equal budget on held-out *real* MPRA labels, rolled back otherwise, and
tested for cross-context transfer (medium transfer in yeast and
HepG2-to-K562/SK-N-SH cell-type transfer in human data, same absolute
activity band, locus-disjoint pools). Absence in that search is not proof of
novelty, and we make no "first" claim; the contribution evaluated here is
the combination plus the evaluation discipline, and the result is negative in the pool arena. Probabilistic acquisition (Greedy-P, ranking by calibrated P(in band / specificity)) is adopted as the strong baseline in later stages, and saturation-mutagenesis MPRA (Kircher et al. 2019; Siraj et al. SatMut as external confirmation data), where generated mutants carry real measured labels, provides the arena in which literal generation can be credited without invented fitness. The combination now also includes cross-arena comparison under one equal-budget discipline; still no "first" claim.

Two design choices distinguish this evaluation from oracle-based design
studies. First, final scoring uses only real measured labels, revealed
through a hidden-label oracle under a fixed query budget; surrogate outputs
are predictions and never count as measurements, and unmeasured sequences
receive no invented fitness. This avoids the circularity of optimising and
scoring against the same surrogate. Second, every stage was preregistered
(objective, arms, budgets, seeds, success criterion, adoption/rollback rule)
before running, and success required RSI to beat *both* fixed-policy
controls — greedy active learning and fixed-policy evolution — at equal
budget. Beating random search was explicitly not the bar. Third, **arena is an experimental variable**: the same equal-budget discipline is applied across three arenas differing in candidate access (pool / exact-match generation / measured mutants) and objective (band / specificity / activation). Terminology is disciplined throughout: a meta-learned/evolved acquisition genome is not online RSI, and "RSI beats greedy" is never written without arena qualifier and mechanism distinction.

We report Stages 1–4 (pool arena), RSI v2 (meta-learned genome) and v4
(context conditioning), Stage 5 (specificity + literal generation),
Stages 6–9 (saturation arena: first wins over Greedy-P, hybrid,
tuning, shrinkage), Stage 10 (frozen external kill-test on Siraj
SatMut), and Stages 11–12 (factorial attribution and online-redesign
null on development units only). Stages 7–9 reuse the Stage 6 test
elements (adaptive reuse, disclosed in Methods and Limitations),
which is exactly why Stage 10 used fresh elements with arms/endpoint
frozen before label download, and why Stages 11–12 make no
confirmatory claim.

## Methods

### Datasets

**DREAM yeast promoters (Stages 1, 1b).** Random Promoter DREAM Challenge
2022 training data (Rafi et al., *Nature Biotechnology* 2025): 6,739,258
random 80-bp promoter sequences (in a constant flanking context; 82.0% of
rows are 110 bp = 17 bp prefix + 80 bp variable + 13 bp suffix) with mean
expression labels measured in yeast. Downloaded as `train_sequences.txt`
from Zenodo record 7395397 (DOI 10.5281/zenodo.7395397); MD5
`dc3cee8766bd157a000ea501edc0a5e1` verified against the record. Licence: CC
BY per the OpenAIRE record for that DOI (the Zenodo landing-page text
fetched did not itself display the licence; attribution required — see
checklist). Labels range 0–17 with mean 11.147 and a hard ceiling at 17
(0.255% of sequences). Pools (split seed 20261220): campaign 200,000;
policy-validation 49,542; final test 49,502, after exact/reverse-complement
deduplication (0 duplicates found) and a near-duplicate guard removing
956 validation/test sequences sharing an exact 27-bp segment with a campaign
sequence.

**Vaishnav yeast promoters (Stages 2, 3).** Random promoter expression
measured in complex and defined media (Vaishnav et al., *Nature* 2022),
Zenodo record 4436477. Downloaded files: both expression `.h5` files
(expression only, no sequences) and both training text files (sequences +
labels); all four MD5s verified against the record (complex txt
`4983ec724b503f06e5f466a6c3aaea45`, defined txt
`bd94100c15d7575e265c002cf6e84712`, complex h5
`0f642b543000d4a1adee35bdaadcf1e8`, defined h5
`9534956b7e63ff69ae96db37010b7c07`). The licence was not displayed on the
record page; data were used for research with citation and are not
redistributed (see checklist — licence must be confirmed before any public
release). Pools were stride-sampled, exact/reverse-complement deduplicated,
and made **sequence-disjoint across media** — stricter than a paired design,
so no candidate's complex-medium label was known when it was queried in
defined medium: complex_dev 100,000; complex_val 24,783; complex_eval
99,016; defined_campaign 99,162; defined_test 24,787, with a 27-bp
segment-collider guard against complex_dev. Split manifests with hashes are
in `results/`.

**Gosai human cis-regulatory elements (Stage 4).** Gosai et al.
(*Nature* 2024, DOI 10.1038/s41586-024-08070-z), Zenodo record 10698013,
file `DATA-Table_S2__MPRA_dataset.txt`, MD5
`a1b36bb5e270b6414e74f2a83ea47e5d` (obtained via the Tewhey lab public
bucket after Zenodo returned HTTP 403; MD5 matches the record exactly).
798,064 rows, mostly ~200 nt, log2 fold-change labels in K562, HepG2, and
SK-N-SH; the paper's 776,474 training-sequence count differs by processing
definition. The dataset licence was not displayed on the record —
flagged; research use with citation, no redistribution (see checklist).
Development cell HepG2 (lowest median label standard error, 0.152); band
[1.10, 1.20] log2FC chosen from the HepG2 distribution only (81.9–83.5th
percentile, 1.59% full-table prevalence).

**Kircher saturation mutagenesis (Stages 6–9, 11–12 development).**
Kircher et al. 2019 (*Nature Communications*, DOI
10.1038/s41467-019-11526-w [author to verify full author list]);
processed table via MPRA-MNIST, Zenodo 17453603, CC-BY-4.0, MD5
`eacbb118660a3bd39575d88b1a03f7a7` verified. Single-nucleotide variants
only; ~99.8% of single substitutions measured per element, so
generated mutants carry real labels (generation yield 99.6–99.7%).
6 validation + 23 test elements; prior excludes the same base element.
Objective: activating mutants (value ≥0.30 log2), not specificity/band.
Stage 5 specificity definition (Gosai): HepG2 ≥1.0, K562 <0.5,
SK-N-SH <0.5 log2FC; prevalence 0.84% in pool; locus-disjoint
prior/validation/campaign pools; literal generation credited only on
exact match to a measured sequence.

**Siraj SatMut (Stage 10 external kill-test; Stages 11–12 validation
development).** Siraj et al., *Nature* 2026, DOI
10.1038/s41586-026-10121-6 [author to verify full citation]; Zenodo
15297965, **CC BY-NC 4.0** (non-commercial, cite, no raw
redistribution); `data_satmut.zip` MD5
`0043848d7658ac5cf402634b9685102e` verified. Audit: 454,092 rows;
primary reference/alternate non-diplotype subset 114 CREs / 228
backgrounds / 273,988 rows; 14 diplotype-pair CREs excluded; coverage
mean 99.98% (min 96.8%) of 600 mutants per unit; 0 missing labels,
0 duplicates; delta = log2Skew identity verified; no Kircher overlap
by coordinates ±1 kb or 31-mer parent share.

### Later-stage arms and protocols (RSI v2/v4, Stages 5–12)

**Greedy-P** ranks by calibrated P(in band / specificity / activation)
under the surrogate. **RSI v2** is a meta-learned acquisition-policy
genome (band-distance/probabilistic fitness, calibrated uncertainty,
diversity, redundancy terms) evolved over many simulated inner
campaigns with shrinkage/Bayesian adoption and nested validation;
meta-training labels/prior were available to greedy arms too (fairness
ledger), test query budget equal. **RSI v4** conditions that genome on
decision-time-computable campaign state (remaining budget, recent hit
rate, calibration, pool coverage, band difficulty; no hidden labels),
meta-trained across a preregistered regime matrix and tested on sealed
regimes, with shuffled-state and zero-state ablations. Absolute rates
in v2/v4 are not comparable to Stage 3 (hashed surrogate, disclosed).

**Stage 5** (specificity/generation): 7 arms × 8 seeds × 5,000 queries;
generation operators (mutation/motif/recombination) credited only on
exact match; RSI adapts generation fraction/operator mix with
validation keep/rollback. Amendments 1–3 (entry-gate/memorization/
credit-rule audits from external critique) arrived after preregistration
was sealed/run started and are reporting-only; timing disclosed, gates
unchanged. **Stages 6–9** (saturation): budget 200 primary (500/1,000
scaling checkpoints), 23 test elements × 6 seeds = 138 paired units;
arms include Greedy-P, v2 genome, best-fixed operator mix
[0, 0.5, 0.3, 0.1, 0.1] selected on validation, Thompson operator
bandit, hybrid and its genome/operator ablations, tuned genome
(meta-evolution on 6 validation elements only, fresh-seed guard),
shrunk genome (leave-one-validation-element-out CV lambda path), fast
and consolidation Thompson variants. **Adaptive reuse disclosure:**
Stages 7–9 reuse the Stage 6 test elements and Stage 8/9 validation
elements come from the Stage 6 pilot; they are preregistered re-tests,
not pristine confirmatory evidence. Stage 7 Amendment 1 (scaling
checkpoints on 15 elements with universe ≥1,000) and Stage 9 pre-run
freeze amendment are disclosed in stage reports.

**Stage 10 kill-test:** genome/hybrid/Thompson/Greedy-P arms, endpoint
(delta ≥ +0.30, same threshold as Kircher), surrogate (Kircher-SNV-only
prior, n=39,170, sigma=0.355; no Siraj label in prior) and protocol
frozen in `FREEZE_MANIFEST.md` **before** downloading Siraj labels.
Preregistered gates: K1 v2 relative lift ≥+20% vs Greedy-P AND
cluster-CI lower bound >0; K1b hybrid (secondary); K2 Thompson beats
v2 with CI lower bound >0 AND itself ≥+20% vs Greedy-P — anything less
is no RSI claim. Split by sha256(CRE id): 28 validation CREs (pilot
only, no tuning) / 86 sealed test CREs × 4 units × 3 seeds × 4 arms =
4,128 campaigns @200, 825,600 ledger rows. Inference: CRE-cluster
bootstrap (86 clusters, 10,000 resamples) primary — ICC ≈0.62–0.67, so
effective sample is CREs, not campaigns; naive campaign CIs shown only
to illustrate clustering, never for gates. Pilot (validation only):
yield 99.93%, prevalence 16.4%, Greedy-P 20.68% > random 16.32%, all
pilot gates passed, protocol unchanged.

**Stages 11–12 (development only, no confirmatory claim):** 118 units
(Siraj validation 28 CREs × 4 + Kircher validation 6 elements), 34
clusters, seeds 0–2, budget 200. Stage 11: 2×2×2 factorial genome
on/off × online theta adaptation on/off × Thompson/greedy selector,
identical budget, 5,664 campaigns; online mechanism penalised logistic
fit on selection-time score components, prior centred at frozen theta,
adoption only if held-out-half log-likelihood improves, rollback
otherwise; tau×eta grid with nested 5-fold grouped CV. Stage 12:
sign-constrained (w_inh, w_nov, w_red ≥ 0) and scalar-only
(temperature/redundancy) adaptation fitted on propensity-logged uniform
exploration points (exploration cost charged to budget), queried-fit
ablation, meta-learned init-state→config rule; 2,832 campaigns.
Sealed Siraj/Kircher test sets untouched in both stages. A fresh
many-element saturation dataset audit (Stage 11) found none adequate:
GSE328309 (5 mouse enhancers) and Melnikov 2012 (2 enhancers) are
sanity-check only; Kircher/Siraj remain the only many-element sets and
both are used.


### Retrospective campaign design

Each campaign replays a measurement campaign: labels are hidden, an arm
queries sequences in batches of 500, and the oracle reveals real labels only
for queried sequences, logging every query. Budgets were scored at 500,
2,000, and 10,000 queries (primary: 10,000), with 10 matched seeds
(1000–1009), a shared 200-sequence seed set counted in budget, and zero
duplicate queries in all arms and stages. Surrogates were trained only on
revealed labels (plus, in transfer phases, the complex-medium development
prior described below); surrogate outputs are predictions throughout.

### Arms

Four equal-budget arms in every stage: (i) **random** search; (ii) **greedy**
fixed-policy active learning, ranking by surrogate prediction (Stage 1:
maximum predicted expression; Stages 1b–4: predicted closeness to target);
(iii) **fixed-policy evolution**; (iv) **full RSI**, evolution plus policy
self-improvement.

Evolution was **pool-constrained**: literal mutated offspring would almost
never exist in the measured pool, and unmeasured sequences must not receive
invented fitness. Evolution therefore selects *measured* pool sequences
scoring surrogate prediction plus inheritance (k-mer similarity to the best
queried parents) plus exploration picks. This is an operationalisation, not
literal sequence-level mutation/recombination — a central limitation
(Discussion).

### RSI loop and adoption/rollback

Every 2,000 queries, RSI analysed campaign history and proposed policy
updates. Stages 1/1b used a binary explore-vs-inherit comparison proposing
changes to exploration fraction, noise, inheritance weight, and parent
count. Stages 2–4 used an operator-mixture policy
(inherit/greedy/explore/diverse) with per-operator exponential-moving-average
credit (in-band rate, target error), generating 8 distinct candidates per
round (credit-softmax, single-operator boosts, Dirichlet jitter, parameter
jitter). Each proposal was validated at equal budget on a held-out
policy-validation pool and adopted only under the preregistered rule
(Stages 1/1b/2 and, restored after Stage 3's winner's-curse harm, Stage 4:
beat current policy by more than between-seed SD; Stage 3: larger paired
validation, 4,000 queries × 4 paired seeds, adopt if mean paired margin
> 1× paired SE and > 0.02 percentage points); otherwise
it was rolled back. All proposals, validations, and decisions were logged.
Validation label access is extra measurement not counted in campaign
budgets, disclosed here and in stage reports.

### Objectives and stages

**Stage 1** maximised expression; primary metric best-found at 10,000
queries. **Stage 1b** targeted a narrow band, [13.25, 13.75] (13.5 ± 0.25),
chosen in preregistration from the label distribution: the initially
suggested 12.0 ± 0.25 contains 12.02% of sequences (57.5% of labels are
exact integers), too prevalent to demand precision; the chosen band has
1.57% prevalence overall (1.55% campaign pool). Primary metric: in-band hit
rate at 10,000 queries. **Stage 2** kept the band and tested transfer:
development in complex medium (RSI adapts, validated only on complex_val),
then frozen-policy within-complex evaluation and frozen-policy transfer to
defined medium; no defined-medium label was used in development or adoption.
**Stage 3** repeated Stage 2 exactly except for an upgraded surrogate
(5-mer + 6-mer counts + position-binned 5-mers, 13,312 features, ridge
λ-ensemble {0.03, 0.1, 0.3}, replacing 6-mer ridge λ=10) and the looser
paired validation rule above. **Stage 4** tested human cell-type transfer: development in HepG2 (RSI
adapts, validated only on HepG2 validation pool), then frozen-policy
within-HepG2 evaluation and frozen-policy transfer to K562 and SK-N-SH at
the same absolute band [1.10, 1.20] log2FC; no target-cell label was used
in development or adoption. Pools were locus-overlap-cluster disjoint
(chromosome + position, clusters merged when <200 bp apart), so
reference/alternate allele pairs never straddle development and transfer;
a segment-collider guard was applied, zero exact/reverse-complement pool
overlap was verified, and ~1.5% residual shared 31-mers are disclosed
(Limitations). Phases were D (HepG2 development) / W (within-HepG2) /
T-K562 / T-SK-N-SH, 10,000 queries each for guided arms. Implementation
note: ridge conjugate-gradient tolerance 1e-8 (prediction difference
<0.0007 log2FC vs tighter tolerance), disclosed in preregistration. Each
stage's success criterion, preregistered before running, required RSI to
beat both fixed-policy controls on the primary metric (Stage 4: in both
transfer cell types).

### Surrogates

Stages 1–2: ridge regression on 6-mer counts (4,096 features), λ=10.
Stages 3–4: feature/λ ensemble above (Stage 3 selected by a disclosed
benchmark screen on a complex_dev internal split; Stage 4 adapted to
~200 nt sequences). No neural network was used (compute
environment constraint, stated in preregistration); ensemble-SD uncertainty
was evaluated and found uninformative (Spearman vs |error| ≈ −0.01 to
−0.04) and was not used for selection.

## Results

All values are mean ± SD over 10 seeds, computed from real revealed labels;
every number was verified against `results/summary*.json` for this
manuscript (see `TABLES.md`). Full tables are in `TABLES.md`; Figures 1 and 4
summarise in-band stages.

### Stage 1: ceiling saturation makes best-found uninformative

All four arms found the maximum label, 17.0 ± 0.0 at 10,000 queries —
including random search — typically within the first few hundred queries.
With 0.255% of 6.74M sequences at the ceiling, best-found cannot separate
methods, and the preregistered criterion failed (null). Secondary metrics
separated arms: mean queried expression random 11.136 ± 0.018, greedy
13.794 ± 0.039, evolution 13.459 ± 0.137, RSI identical to evolution;
top-1% hit rate 1.49%, 7.52%, 5.85%, 5.85% respectively. RSI rolled back
40/40 proposals because validation campaigns also saturated (best = 17,
SD = 0), so no proposal could ever be adopted. Surrogate test Spearman was
0.498 for the random arm's unbiased sample (0.41–0.43 for biased active
arms).

### Stage 1b: target-seeking works; weak proposer, informative rollback

In-band hit rate at 10,000 queries: random 1.55% ± 0.12% (pool prevalence,
as expected), greedy 3.06% ± 0.09%, evolution 2.98% ± 0.10%, RSI
2.98% ± 0.10%. Guided arms roughly doubled random and halved mean absolute
target error (2.755 → ~1.45). RSI adopted 0/40 proposals again, but now
informatively: validation in-band means tied exactly (2.50% vs 2.50%), and
only two distinct proposal variants were ever generated. The rollback rule
correctly refused non-improving policies; the proposer was too weak. The
preregistered criterion failed: RSI tied fixed evolution and trailed greedy
(paired evolution − greedy = −0.086 percentage points).

### Stage 2: transfer without penalty; RSI edges evolution, trails greedy

Transfer (defined medium) in-band hit rate: random 2.12% ± 0.15%, greedy
5.91% ± 0.07%, evolution 5.64% ± 0.09%, RSI 5.71% ± 0.13%. Paired
RSI − evolution = +0.066 percentage points (7/10 seeds positive);
RSI − greedy = −0.209 points (0/10 positive); criterion failed. Raw
transfer drop was negative for every arm because the same absolute band is
more prevalent in defined medium (2.09% vs 1.26% pool prevalence);
prevalence-normalised lift vs random (≈2.7× in defined vs ≈2.1× within
complex) shows no visible transfer penalty. A prior-only surrogate trained
on complex-medium development labels predicted defined-medium test labels at
Spearman 0.59–0.61. The stronger proposer generated 320 distinct candidates
and adopted 3/40 rounds; adopted policies shifted weight toward greedy and
away from diverse/explore. Mean best-candidate validation margin
(+0.039 points) was well below the mean adoption threshold (0.110 points):
most candidates were genuinely near-equivalent on validation.

### Stage 3: better surrogate, worse RSI — winner's curse

The surrogate upgrade raised held-out complex Spearman from 0.599 to 0.741
(defined-test reporting 0.659 → 0.780); most of the gain came from fixing
over-regularisation (old features at λ=0.03 already reached 0.730), the
rest from position-aware features (Figure 2). Every guided arm gained
~0.8–0.9 points in transfer: random 2.12% ± 0.15%, greedy 6.81% ± 0.14%,
evolution 6.42% ± 0.12%, RSI 6.33% ± 0.11%. But RSI now trailed both
controls (paired RSI − greedy = −0.480 points, 0/10 seeds positive;
RSI − evolution = −0.095 points, 2/10 positive); criterion failed for the
third time. Looser validation adopted 23/40 rounds (vs 3/40 in Stage 2),
yet transfer RSI worsened relative to Stage 2's stricter rule. Mean adopted
margin (+0.072 points) was comparable to mean paired SE (0.065 points),
consistent with winner's-curse overfitting: with eight candidates per round
and margins within validation noise, adoption chases validation-campaign
luck that does not transfer across medium. Figure 3 shows adoption/rollback
by stage.

### Stage 4: human cell-type transfer — strict rollback protects, greedy still not beaten

Transfer in-band hit rate at 10,000 queries (band [1.10, 1.20] log2FC):
within HepG2, random 1.42% ± 0.16%, greedy 3.23% ± 0.07%, evolution
3.13% ± 0.09%, RSI 3.18% ± 0.07%; transfer K562, random 1.45% ± 0.13%,
greedy 2.99% ± 0.08%, evolution 2.80% ± 0.07%, RSI 2.80% ± 0.08%;
transfer SK-N-SH, random 1.59% ± 0.09%, greedy 3.32% ± 0.08%, evolution
3.29% ± 0.07%, RSI 3.35% ± 0.06% (Table 7, Figure 4). Paired differences:
K562 RSI − greedy = −0.188 percentage points (0/10 seeds positive),
RSI − evolution = +0.004 points (5/10); SK-N-SH RSI − greedy = +0.024
points (6/10), RSI − evolution = +0.058 points (8/10). Guided
prevalence-normalised lift was 1.95–2.24×; lift ratios vs within-HepG2
were ~0.89–0.95, a small real transfer penalty unlike yeast. Prior-only
surrogate Spearman (HepG2 development prior, test pool, reporting only)
was ~0.46 in HepG2, ~0.35 in K562, and ~0.40 in SK-N-SH. RSI generated
320 distinct candidates and adopted 5/40 rounds under the restored strict
rule. Early checkpoints showed an inheritance advantage in K562 at
500–2,000 queries that reversed by 10,000, as in yeast (descriptive;
primary metric is at 10,000). A reporting-only band-sensitivity analysis
(shifted/wider/narrower bands recomputed from revealed labels) found the
ordering stable: no band choice makes RSI beat greedy in both transfer
cells. The preregistered criterion — beat both controls in both transfer
cell types — **failed** (partial/null); the SK-N-SH nominal edge is within
seed noise and is not a success claim. Independent verification recomputed
every headline number from the raw query log (maximum difference 0.0),
audited pool overlaps (all zero), and rechecked the adoption rule on all
40 rounds.

### RSI v2: meta-learning ties greedy (pool arena)

Transfer in-band @10,000 (12 arms × 10 seeds, identical prior/surrogate):
RSI v2 meta-evolved genome 6.12% ± 0.04% vs greedy 6.11% ± 0.05%,
paired +0.009 pp CI [−0.053,+0.071] — a statistical tie (Table 8,
Figure 5). It beat UCB-greedy (5.94%), Greedy-P (5.85%), factorial
hybrid (5.88%), bandit v3 (5.64%), RSI v1 (5.61%), fixed evolution
(5.54%), and random (2.12%). Ablations: no-meta-learning 5.26%
(meta-learning +0.86 pp), no-shrinkage 5.93% (shrinkage/nested
validation +0.19 pp, the Stage 3 winner's-curse fix), no-uncertainty
6.15% (uncertainty terms not the active ingredient). Literal criterion
(paired >0 vs greedy and UCB) was technically met; preregistered
practical gates (+1 pp, +2 pp) were not. Correct terminology:
meta-learned evolutionary acquisition, not yet powerful RSI. RSI
stopped losing; it did not beat greedy practically.

### RSI v4: conditioning is real, net gain ≈ 0

Sealed 8 regimes, 580 campaigns, equal budget (Table 9, Figure 6):
pooled v4−greedy +0.010 pp CI [−0.078,+0.100] (tie), v4−v2-fixed
−0.222 pp CI [−0.310,−0.137], v4−shuffled-state +1.127 pp,
v4−zero-state +0.096 pp (NS), v4−UCB +0.469 pp. Gates G-A–G-D failed
(wins 4/8 regimes vs greedy, 2/8 vs v2; greedy-favourable regime
−0.350 pp); conditioning-attribution gate G-E passed. v4 won the
weak-surrogate regime (5.456% vs greedy 5.143%, v2 5.120%, 8/8 seeds)
and tied the sparse pool, but lost narrow-band, low-budget, and Gosai
K562 regimes. Diagnosis: learned sigma_scale saturating 0.4→2.5
late-campaign flattens P(band) — helpful when predictions are weak,
harmful when sharp; inner fitness dominated by wide-band regimes
(regime-mixture winner's curse: nested +0.841 pp shrank to sealed tie).

### Stage 5: specificity arena, generation entry-gate failure

Specificity hit rate @5,000, 8 seeds (Table 10, Figure 7): Greedy-P
2.09% ± 0.14% > greedy/pool-evolution/RSI-pool 1.69% ± 0.12% > RSI v5
1.43% ± 0.14% > fixed generation 1.01% ± 0.09% > random 0.84% ± 0.08%.
RSI v5 − Greedy-P −0.660 pp (0/8 seeds), − fixed generation +0.428 pp
(8/8) via learned generation fraction 0.50→0.086 (24/32 adopted) —
win-by-abandoning-generation; exact-match yield did not improve
(0.11% vs 0.13% fixed). Overall exact-match yield 0.13% (25/19,000),
below the ≥1% entry gate; yeast mutants 0/44,448 exact matches.
Memorization audit: 91% of generated hits within Hamming ≤1
(neighbourhood retrieval by design), 4 distinct generated hit targets.
Gates vs greedy failed. Retrospective exact-match credit charges
~99.9% of generation queries as waste and understates wet-lab
generation — a methods result, stated as limitation; invented fitness
remains banned.

### Stage 6: saturation arena, first wins over Greedy-P

Activating-mutant hit rate @200, 23 elements × 6 seeds (Table 11):
v2 genome 8.19%, best-fixed mix 7.75%, Thompson RSI 7.42%, fixed
generation 7.07%, Greedy-P/greedy 6.70%, random ~4.8–4.9%. Paired
RSI−Greedy-P +0.721 pp CI [+0.464,+0.982] (gate G1 pass; +1 pp bar not
met); RSI−v2 −0.761 pp (G2 fail); RSI−best-fixed −0.330 pp (G3 fail);
v2−Greedy-P +1.482 pp CI [+1.000,+1.993]. Generation yield 99.65%.
Local hotspot exploitation is the signal (position-exploit and hotspot
operators highest hit/op); Thompson allocation tax (73/180 queries on
surrogate-top operator) is the RSI deficit. Generation itself is not
the advantage; local structure is.

### Stage 7: hybrid = genome; Thompson catches up to parity

Hybrid 8.13% vs Greedy-P 6.61% @200: +1.518 pp CI [+0.920,+2.181],
clearing the +1 pp practical bar (v2 alone +1.551 pp; Table 11,
Figure 8). Hybrid−v2 −0.033 pp CI [−0.348,+0.279] (tie, gate fail);
operator-restriction value ≈0 at all checkpoints (−0.033 @200,
−0.158 @500, +0.009 @1000); genome value +1.127 pp CI [+0.554,+1.746].
Identity control exact: hybrid-no-operator picks identical to v2 in
100% of ledger rows. Thompson−v2 cumulative: −0.922 pp @200 →
−0.396 @500 → −0.129 @1000 (tie), with depletion caveat (55–74% of
universes consumed by 1,000; Greedy-P late incremental rate 4.92%
exceeds v2 4.63% in queries 501–1000 as hotspots exhaust).

### Stage 8: tuning overfits validation elements

Tuned genome 8.27% vs original 8.45% @200 sealed: −0.178 pp
CI [−0.598,+0.225] (gate fail), despite +1.28 pp over original on
fresh validation seeds (10.97% vs 9.69%); fresh→test gap −2.70 pp
tuned vs −1.24 pp original (Table 12). Tuned−Greedy-P +1.641 pp passes
the +1 pp bar but original is +1.819 pp — tuning added nothing. Fast
Thompson +0.101 pp vs original Thompson @200 (CI includes 0), behind
by @500/@1000 (−0.16 pp, CIs exclude 0); parity-earlier gate failed.
Fresh seeds guard seed noise, not element overfitting;
validation-element count (6), not seed count, is binding.

### Stage 9: shrinkage repairs, creates nothing

Leave-one-validation-element-out CV peaks at λ*=0.125 (+0.299 pp vs
λ=0, CI [−0.104,+0.688]); λ=1 loses −0.97 pp out-of-element,
confirming Stage 8 overfitting. Sealed shrunk genome 8.42% vs original
8.45%: −0.029 pp CI [−0.264,+0.217] (tie, gate fail); shrunk−Greedy-P
+1.790 pp (original +1.819 pp). Thompson consolidation +0.122 pp @500
vs fast, still −0.033/−0.131 pp vs original Thompson @500/@1000.
Recommendation, preregistered: stop genome tuning on this 6-element
validation set. Adaptive reuse of Stage 6 test elements disclosed.

### Stage 10: external kill-test — direction confirms, gates fail

Hit rate @200 (delta ≥0.30), 86 CREs × 4 units × 3 seeds (Table 13,
Figure 9): hybrid-frozen 19.02% ± 8.40%, v2-frozen 18.99% ± 8.48%,
Thompson 18.71% ± 8.39%, Greedy-P 17.91% ± 8.45%; init prevalence
14.46%; generation yield 99.95%. CRE-cluster bootstrap: K1
v2−Greedy-P +1.080 pp CI [+0.685,+1.480], relative +6.0%
CI [+3.7%,+8.6%], 58/86 CREs — **FAIL** (CI excludes 0, relative lift
far below ≥20% bar); K1b hybrid−Greedy-P +1.112 pp CI [+0.707,+1.532],
+6.2% — FAIL same way; hybrid−v2 +0.032 pp CI [−0.093,+0.156], tie;
Thompson−Greedy-P +0.809 pp CI [+0.634,+0.992], +4.5%, 75/86 CREs
(most consistent, smallest magnitude); K2 Thompson−v2 −0.271 pp
cluster CI [−0.584,+0.033] — **FAIL** (naive campaign CI
[−0.455,−0.088] would wrongly call it significant; ICC ≈0.64–0.67).
Ordering hybrid≈v2>Thompson>Greedy-P in all cell/background
breakdowns. Mean delta favours Thompson/Greedy-P over genome arms:
genome trades mean for threshold hits. Absolute-pp + prevalence
framing mandatory (14.5% here vs ~4.8% Kircher); no relative-lift
headline; no RSI claim — Thompson is second again on fresh data.
Verification: 4,128 campaigns, budgets exact, duplicates 0, max
recomputed diff 0.0, init identical across arms.

### Stage 11: factorial attribution; online adaptation harmful (development only)

2×2×2 factorial, 118 development units, 34 clusters (Table 14,
Figure 10). Paired cluster-bootstrap effects: genome main effect
**+1.32 pp CI [+0.83,+1.80]** (pass); Thompson selector **+1.18 pp
CI [+0.89,+1.51]**; online modification **−3.12 pp CI [−3.73,−2.54]**
(harmful). Interactions G×O +1.57, G×S −0.55 (partial redundancy),
O×S +1.13 pp. Best cell frozen genome+Thompson 20.99% unit-weighted,
+0.38 pp CI [+0.07,+0.69] vs frozen v2-greedy on development — a
candidate awaiting fresh data, selection disclosed, dev estimate an
upper bound, not a claim. Nested grouped CV online-from-v2 −0.17 pp
CI [−0.57,+0.19], wins 13/34 clusters — gate fail; grid monotone in
shrinkage, optimum at frozen boundary, no online candidate frozen.
Mechanism: inheritance weight flips +0.47→−0.40; associational fit on
selection-biased queried points learns anti-inheritance (local
depletion confounding), and held-out-half log-likelihood on the queried
distribution cannot detect counterfactual ranking collapse. Earlier
Thompson losses are explained: it used plain P(hit) score against
genome-greedy; factorially, genome score and Thompson allocation are
additive-ish gains.

### Stage 12: online redesign fixes catastrophe, creates no gain (development only)

Sign constraints alone cut online harm −3.12→−0.20 pp (~93% repaired;
inheritance no longer flips, final w_inh 0.61 vs −0.40 unconstrained).
Scalar-only adaptation on propensity-logged exploration points tied
frozen genome+Thompson (−0.002 to −0.164 pp, CIs include 0);
exploration-fitted full theta overshot inheritance (0.47→0.63–1.15)
and lost −0.39 to −0.50 pp; meta-learned state→config rule −0.14 pp,
unstable across folds (Table 15, Figure 11). Nested grouped CV
candidate −0.059 pp CI [−0.34,+0.25] — freeze gate **FAIL**; no online
candidate frozen. Frozen arm reproduced Stage 11 best cell exactly
(20.99%). Online self-modification has now tied or lost in every form:
unconstrained, sign-constrained, exploration-fitted, scalar-only,
meta-rule. Prediction on unbiased points still ≠ acquisition utility.


## Discussion

Three consistent findings emerge. First, **objective design dominates**:
maximum-seeking saturated against a label ceiling and taught nothing about
relative method quality, whereas narrow-band target-seeking separated arms
cleanly and matches the real engineering need (a chosen expression level,
not the maximum). Second, **transfer is not the hard part here**: surrogate
priors and frozen policies developed in complex medium performed in defined
medium at ~2.7–3.2× random with no prevalence-normalised penalty, and in
human cell types at ~2.0–2.2× random with only a small penalty (lift ratio
~0.89–0.95), suggesting motif patterns predictive of expression are
substantially shared across these contexts. Third, and centrally, **bounded policy-level RSI did
not beat greedy active learning in the pool arena under any tested configuration, and online self-modification never beat the frozen evolved policy in any arena** — weak
proposer (tie), strong proposer with strict validation (small gain over
fixed evolution, still behind greedy), or strong proposer with loose
validation (worse). Sharper predictions strengthened greedy most, because
inheritance, exploration, and diversity terms dilute pure
predicted-closeness ranking once the surrogate is decent; RSI's own adopted
policies moved toward greedy, independently indicating where the value was.

The binding constraint was validation statistics. Certifying a policy
improvement of ~0.05–0.1 percentage points in in-band rate requires
validation campaigns whose noise is well below that margin; at ~1–2% band
prevalence, thousands of validation queries yield only tens of in-band hits.
Strict adoption (Stage 2) therefore rarely fires, and loose adoption
(Stage 3) fires on noise. This is a general hazard for self-improving
search under measurement budgets: the meta-level evaluation consumes the
same scarce resource as the search itself, and multiple-candidate selection
without shrinkage or multiplicity correction manufactures apparent
improvement. Future RSI designs should budget validation explicitly, use
shrinkage/empirical-Bayes adoption, validate on metrics closer to the
transfer objective, or adapt a different policy space (e.g. acquisition
function or batch composition) where effects are larger.

Strict versus loose adoption across Stages 2–4 forms a consistent pattern:
strict rules adopted 3/40 (Stage 2) and 5/40 (Stage 4) rounds and RSI was
never worse than fixed evolution in transfer, whereas loose adoption
(23/40, Stage 3) made RSI worse than both controls. Rollback is protection,
not advantage. The SK-N-SH nominal edge (+0.024 points, 6/10 seeds) is a
within-noise contrary datapoint that must be reported; K562 (0/10 seeds vs
greedy) is the cleaner signal. Human absolute performance was limited by
the linear surrogate (prior-only Spearman ~0.46 in HepG2, below
Malinois-class CNNs); Stage 3 logic predicts a stronger surrogate would
strengthen greedy most — stated as a hypothesis, not tested in human data.

These results do not show that evolution or self-improvement cannot help
regulatory design in other formulations — literal sequence-level mutation
with a validated generative model, specificity objectives where diversity
may matter remain untested here. They do show
that, in this preregistered equal-budget comparison on real labels, the
simple method was the strong one, and that oracle-scored evaluations that
never face a greedy control at equal budget may overstate the value of
policy adaptation.

**Arena dependence is the unified finding.** Pool arena: online RSI
loses (Stages 1–4), meta-learned genome ties greedy (v2 +0.009 pp),
context conditioning ties greedy and loses to fixed genome (v4
−0.222 pp vs v2), winning only under weak surrogate. Specificity/
exact-match generation arena: entry-gate underpowered (0.13% yield),
Greedy-P strongest, RSI wins only by abandoning generation.
Saturation arena: evolved genome beats Greedy-P +1.48 to +1.82 pp
(Kircher) and +1.08 pp absolute externally (Siraj, gates failed on
relative bar); Thompson RSI beats Greedy-P (+0.72/+0.81 pp) but never
the genome. Three binding constraints are one winner's-curse family at
three levels: validation-campaign noise (Stage 3), regime mixture
(v4), validation-element count (Stages 8–9). Mechanism ranking in
saturation: score-embedded local structure (genome, +1.32 pp factorial)
and Thompson allocation (+1.18 pp) are additive-ish; online theta
adaptation is harmful unconstrained (−3.12 pp) and gainless after
sign/scalar/propensity redesigns (Stage 12). Greedy-P is a required
baseline (Stage 5 +0.408 pp over margin greedy); entry-gate yield is
an evaluation-design requirement for generation claims. Stage 10
shows the local-structure advantage generalises externally in absolute
terms (+1.08 pp vs +1.55 pp Kircher @200, same order, somewhat
smaller — not pure test-set-reuse artefact), but relative-lift framing
does not transport across prevalences; future confirmation bars should
be absolute pp or prevalence-normalised (e.g. fraction of headroom),
preregistered. Gates K1/K1b/K2 all failed and are reported as failed,
not re-barred post hoc.


## Limitations

1. **Pool-constrained evolution** is not literal mutation/recombination;
   inheritance-as-similarity may understate true evolutionary search.
2. **Retrospective only.** Nothing here shows a designed promoter works in
   cells or improves biomanufacturing; that requires synthesis and wet-lab
   measurement.
3. **Two species, episomal reporters, transformed human cell lines**
   (yeast promoters; Gosai human elements in HepG2/K562/SK-N-SH);
   specificity (target-high/off-target-low) objective not tested.
4. **Linear surrogates** (k-mer ridge); motif interactions enter only via
   position bins. A CNN surrogate might change absolute performance, though
   Stage 3 suggests it would strengthen greedy further.
5. **Band prevalence differs across media**, confounding raw transfer drop;
   prevalence-normalised lift is the interpretable measure. Band rarity in
   DREAM partly reflects label quantisation (continuous secondary metrics
   agreed in direction).
6. **Validation labels are extra measurement** beyond campaign budgets
   (disclosed); validation seeds/pools were reused across rounds in
   Stages 1–2 (correlated decisions).
7. **Stride sampling** of Vaishnav files assumes file order is effectively
   random (pool marginals matched full-file marginals).
8. Reverse transfer directions (defined → complex; K562- or
   SK-N-SH-developed human transfer) were not run. Dataset licence
   confirmations are incomplete, including Gosai (see Methods/checklist).
9. **Residual homology** in Stage 4: ~1.5% of transfer-pool 31-mers also
   occur in the development pool despite locus clustering and the segment
   guard. The Stage 4 band width (0.10 log2FC) is below median label
   standard error (0.15–0.21), so in-band hits partly reflect measurement
   noise; continuous metrics and band-sensitivity analysis agreed in
   direction.
10. **Saturation objective is activation**, not specificity/band;
    single-mutant neighbourhood only, no measured doubles. Saturation
    hits are measured mutants, not designed promoters.
11. **Adaptive reuse:** Stages 7–9 reuse Stage 6 test elements;
    Stage 8/9 validation elements reused from Stage 6 pilot.
    Preregistered re-tests, not pristine confirmatory evidence.
    Stages 11–12 use development units seen in Stages 8–10; no
    confirmatory claim. Frozen genome+Thompson candidate (+0.38 pp
    dev) awaits fresh many-element data; none adequate was found.
12. **Hashed surrogate in v2/v4:** absolute rates not cross-comparable
    to Stage 3.
13. **Stage 5 exact-match credit** understates real wet-lab generation.
14. **Stage 10 prevalence** (14.5% vs ~4.8% Kircher) makes cross-dataset
    comparison absolute-pp only; Siraj data CC BY-NC 4.0, no raw
    redistribution; validation/diplotype CREs now seen, another
    kill-test needs truly fresh data.

## Conclusions

Under preregistered, equal-budget evaluation on real MPRA labels,
policy evolution's value is arena-dependent. In pool selection, bounded
recursive self-improvement did not beat greedy, a meta-learned genome
tied greedy, and context conditioning tied greedy while losing to the
fixed genome. In specificity search with exact-match generation credit,
generation was entry-gate underpowered and Greedy-P was strongest. In
saturation mutagenesis, where generated mutants carry real labels, the
evolved acquisition genome beat Greedy-P by +1.48 to +1.82 pp
(Kircher) and +1.08 pp absolute on fresh external data (Siraj; relative
confirmation gates failed and are reported as failed), Thompson
allocation added a factorial +1.18 pp on development units, and online
within-campaign self-modification never beat the frozen policy in any
tested form. We recommend equal-budget Greedy-P controls, entry-gate
yields for generation claims, budgeted validation with shrinkage,
adequate validation-element counts, absolute-pp + prevalence framing,
cluster-robust inference, and reporting nulls and failed gates with
the same care as positive results. No unqualified "RSI beats greedy"
claim is made: the saturation winner is a meta-learned/evolved
acquisition policy, not online RSI.

## Data and code availability

DREAM data: Zenodo 7395397 (DOI 10.5281/zenodo.7395397). Vaishnav data:
Zenodo 4436477. Gosai data: Zenodo 10698013 (Gosai et al., *Nature* 2024,
DOI 10.1038/s41586-024-08070-z). Kircher saturation data: MPRA-MNIST
Zenodo 17453603 (CC-BY-4.0). Siraj SatMut data: Zenodo 15297965
(CC BY-NC 4.0, non-commercial; no raw redistribution). No dataset is
redistributed here. Code, preregistrations,
stage reports (Stages 1–12, RSI v2/v4), query/policy logs, split manifests, and summary results are
in the project repository [PLACEHOLDER — GitHub/Zenodo DOI to be added by
author before submission; see `REPRODUCIBILITY.md`]. No designed sequence is
claimed to function in cells.

## Author contributions

[PLACEHOLDER — Apon to confirm.] A.B. conceived the sequence→pattern→trait
evolution-plus-RSI idea, set the requirements (real dataset, real-world
applicability, data abundance, novelty check), chose stage directions, and
directed the work.

## AI-assistance disclosure

An AI assistant (Muse, Meta) was used extensively under the author's
direction for literature/novelty searching, implementation of the campaign
code, running analyses, and drafting this manuscript and its figures/tables
from the verified results files. The author is responsible for reviewing,
verifying, and approving all content before any submission, and must be able
to explain and defend every claim. ChatGPT (OpenAI) and DeepSeek were also used, under the author's direction, as auxiliary critique/design inputs in sequential rounds (reports saved in the project repository); external claims were adopted only after local verification against real data, and DeepSeek's unverified external numbers were not used. AI tools are not authors. [PLACEHOLDER —
author to confirm this statement is complete and accurate, and to add any
other AI tools used.]

## Competing interests

[PLACEHOLDER — author to declare; none known to the drafting assistant.]

## Funding

[PLACEHOLDER — author to declare.]

## References

1. Rafi, A. M. et al. A community effort to optimize sequence-based deep
   learning models of gene regulation. *Nature Biotechnology* 43, 1373–1383
   (2025). DOI: 10.1038/s41587-024-02414-w.
2. Vaishnav, E. D. et al. The evolution, evolvability and engineering of
   gene regulatory DNA. *Nature* 603, 455–463 (2022).
   DOI: 10.1038/s41586-022-04506-6.
3. Shen, Kudla & Oyarzún. Optimization of regulatory DNA with active
   learning. *Computational and Structural Biotechnology Journal* (2025).
   DOI: 10.1016/j.csbj.2025.09.033. [Author to verify full author list.]
4. Yang et al. Regulatory DNA Sequence Design with Reinforcement Learning
   (TACO). *ICLR* (2025).
   https://iclr.cc/virtual/2025/poster/30369 [Author to verify full
   author list.]
5. Sinai, S. et al. AdaLead: A simple and robust adaptive greedy search
   algorithm for sequence design. arXiv:2010.02141 (2020).
6. Taskiran, I. I. et al. Cell-type-directed design of synthetic enhancers.
   *Nature* (2024). DOI: 10.1038/s41586-023-06936-2. [Author to verify
   volume/pages.]
7. Lange, R. T. et al. Discovering evolution strategies via meta-black-box
   optimization / Learned Genetic Algorithms. arXiv:2304.03995 (2023).
   [Author to verify exact title/authors.]
8. EnzymeRSI: dual-loop recursive self-improvement for enzyme design.
   arXiv:2611.06321 (2026). [Author to verify authors/title before citing.]
9. Khanna & Grimm. SILO: self-improvement imitation for protein design.
   arXiv:2605.26690 (2026). [Author to verify authors/title before citing.]
10. Random Promoter DREAM Challenge data. Zenodo 7395397.
    DOI: 10.5281/zenodo.7395397.
11. Vaishnav et al. random promoter expression data. Zenodo 4436477.
    [Author to verify record title/licence.]
12. Gosai, S. J. et al. Machine-guided design of cell-type-targeting
    cis-regulatory elements. *Nature* (2024).
    DOI: 10.1038/s41586-024-08070-z. [Author to verify full author list,
    volume/pages.]
13. Gosai et al. MPRA dataset (Table S2). Zenodo 10698013.
    [Author to verify record title/licence.]

14. Kircher, M. et al. Saturation mutagenesis of twenty disease-associated
    regulatory elements at single base-pair resolution. *Nature
    Communications* (2019). DOI: 10.1038/s41467-019-11526-w.
    [Author to verify full author list/title.]
15. MPRA-MNIST processed saturation table. Zenodo 17453603 (CC-BY-4.0).
    [Author to verify record title.]
16. Siraj et al. Saturation mutagenesis (SatMut). *Nature* (2026).
    DOI: 10.1038/s41586-026-10121-6. [Author to verify full author
    list/title.]
17. SatMut data. Zenodo 15297965 (CC BY-NC 4.0). [Author to verify
    record title.]

## Figure legends

**Figure 1.** In-band hit rate at 10,000 queries (mean ± SD, 10 seeds) by
arm for Stage 1b (DREAM target band), Stage 2 (Vaishnav complex→defined
transfer), and Stage 3 (same transfer, upgraded surrogate). Greedy leads in
every stage; RSI never beats both controls. (`figures/figure1_arms_across_stages.png`)

**Figure 2.** Surrogate benchmark Spearman correlation: old 6-mer ridge
(λ=10, Stage 2), old features at λ=0.03, new position-aware features, and
Stage 3 λ-ensemble, on held-out complex and defined-test (reporting only).
Most gain came from fixing over-regularisation. (`figures/figure2_surrogate_improvement.png`)

**Figure 3.** RSI proposal rounds adopted vs rolled back by stage
(40 rounds each). Looser validation in Stage 3 adopted 23/40 yet transfer
RSI worsened — winner's curse. (`figures/figure3_adoption_rollback.png`)

**Figure 4.** Stage 4 human cell-type transfer: in-band hit rate at
10,000 queries (mean ± SD, 10 seeds) by arm within HepG2 and in frozen
transfer to K562 and SK-N-SH (band [1.10, 1.20] log2FC). RSI tied fixed
evolution in K562 and nominally edged both controls in SK-N-SH within seed
noise; preregistered criterion failed. (`figures/figure4_stage4_human_transfer.png`)

**Figure 5.** RSI v2 meta-learned genome vs equal-budget arms, Vaishnav
transfer: 6.12% vs greedy 6.11%, tie. (`figures/figure5_rsi_v2.png`)

**Figure 6.** RSI v4 context-conditioned genome across sealed regimes:
ties greedy pooled, loses to v2 fixed, wins weak-surrogate regime.
(`figures/figure6_rsi_v4.png`)

**Figure 7.** Stage 5 specificity arena: Greedy-P strongest, exact-match
generation entry-gate underpowered. (`figures/figure7_stage5_specificity.png`)

**Figure 8.** Stage 7 saturation hybrid: +1.518 pp vs Greedy-P, tie with
v2 genome; operator value ≈0. (`figures/figure8_saturation_hybrid.png`)

**Figure 9.** Stage 10 external kill-test (Siraj, 86 sealed CREs):
direction confirms (+1.08 pp absolute), relative gates fail.
(`figures/figure9_stage10_killtest.png`)

**Figure 10.** Stage 11 factorial attribution (development only): genome
+1.32 pp, Thompson +1.18 pp, online modification −3.12 pp.
(`figures/figure10_stage11_factorial.png`)

**Figure 11.** Stage 12 online redesign (development only): sign/scalar/
propensity fixes tie frozen policy, no gain, no candidate frozen.
(`figures/figure11_stage12_online_redesign.png`)
