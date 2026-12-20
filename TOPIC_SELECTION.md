# Evolution + Recursive Self-Improvement — Topic Selection

Date: 2026-12-20
Status: recommendation, not yet chosen by Apon. Novelty = "no exact match found in searches on 2026-12-20", not proof that no work exists anywhere. A systematic literature search is required before any novelty claim in a proposal or post.

## Apon's criteria
1. Real-world problem.
2. Real dataset, large enough that we do not run out of data.
3. Results applicable in the real world.
4. Approach not already done in that exact form.

## What the search changed
- PET-degrading enzyme as the core: REJECT as core. Data for one enzyme family is comparatively sparse and heterogeneous, and reinforcement-learning directed evolution including PETase was reported in 2026. PETase can be a later transfer target, not the data foundation.
- Enzyme/protein RSI in general: ALREADY DONE in close form. EnzymeRSI (Nov 2026) is a dual-loop recursive self-improvement system for enzyme design evaluated on ProteinGym. SILO (NeurIPS 2026) is self-improvement imitation for protein design under oracle budgets. ProteinGym itself is huge (~2.7M missense variants, 217 DMS assays), so data is not the problem — novelty of the exact framing is.
- Antimicrobial peptides: data exists (DBAASP/DRAMP/dbAMP, roughly 20k-35k entries each, overlapping and heterogeneous MIC/toxicity conditions), but evolutionary/RL design (AMPainter, 2025) and a self-evolving bifunctional peptide engine (under review, 2026) already exist. Validation also needs wet-lab MIC + toxicity.
- Catalysts/materials: self-evolving multi-agent catalyst discovery reported 2026; also outside Apon's bioengineering centre.
- AAV capsid: ~284k variants, real gene-therapy value, but one main landscape, heavily ML-optimised already, and virus-engineering sensitivity.
- Aptamers: only ~1.4k-4k curated records in the main databases. Too small; we would run out.
- CRISPR guides: many prediction tools, strong context dependence, crowded.
- Nanoparticle delivery: sparse, heterogeneous data. We would run out.

## Recommended core: regulatory DNA design for biomanufacturing and gene therapy

Real problem: engineered cells need gene expression at a chosen level, in a chosen cell type / growth condition, without wasting months screening. Promoters/enhancers are the control knobs for yeast/bacterial factories (enzymes, insulin-type products, biofuels, materials) and for cell-specific gene-therapy expression.

Why data will not run out:
- MPRA Dataset Collection: >150M labelled DNA subsequences from 12 studies; ~123M random promoter sequences with measured expression, plus splicing and 5'UTR translation sets.
- Yeast random promoters: ~6.7M unique 80-bp sequences with measured expression (DREAM); Vaishnav data across two media, tens of millions of sequence-environment pairs.
- Human enhancers: ~776k 200-nt sequences measured across HepG2 / K562 / SK-N-SH.
- Multiple contexts = multiple tasks: yeast rich vs defined medium, human cell types, bacteria, Drosophila. That is what makes recursive improvement testable: does the search policy get better on a context it has never seen?

Adjacent work found (so we do not overclaim):
- Active learning optimisation of regulatory DNA on yeast promoters (2025).
- RL design of regulatory DNA (TACO, ICLR 2025) on yeast promoters + human enhancers, using a trained oracle.
- Reviews proposing self-improving sequence-to-function models via AI-experiment loops.

Gap not found in these searches:
A bounded recursive self-improvement loop where the *evolutionary search policy itself* (mutation operators, population size, exploration/exploitation balance, acquisition rule, stopping rule) is versioned, updated from campaign history, kept only if it beats the previous policy at equal measurement budget, rolled back if it does not, and tested for transfer to a held-out medium / cell type / species using real measured labels — not only a surrogate oracle's opinion.

## Honest evaluation design (anti-circularity)
- Retrospective campaigns: hide labels, give the system a fixed query budget (e.g. 500 / 2,000 / 10,000 measured sequences), reveal real MPRA labels only for queried sequences.
- Evolution operates over the measured library and recombinations that exist in the library; any proposed sequence without a real measurement is labelled unmeasured, never given invented fitness.
- A separate surrogate model may guide proposals, but final scoring uses held-out real labels.
- Controls: random search, greedy active learning with fixed policy, evolution with fixed policy (no RSI), RSI policy. Equal budget for all.
- Transfer test: train/update policy on some contexts, test on a completely held-out context.
- Success metric: best real expression found / target-expression error vs number of measurements, mean and spread across seeds and contexts, plus failure cases.
- Wet-lab claim gate: no claim of a working promoter until a designed sequence is synthesised and measured. Retrospective success = "finds good measured sequences with fewer queries", nothing more.

## Runner-up
5'UTR design for mRNA therapeutics: 280k randomised human 5'UTRs with measured ribosome loading, plus ~205k variants across HEK293T / T cells / HepG2. Real and applicable, but smaller and narrower than regulatory DNA, and genetic-algorithm design there is already established.

## Next step before building
1. Apon chooses / rejects the regulatory-DNA core.
2. Systematic novelty search (exact phrases + citation chasing on ALDE, TACO, EnzymeRSI, SILO, regulatory active learning).
3. Learn-first checkpoint: Apon explains promoter/enhancer, MPRA, fitness landscape, oracle vs real label, and what RSI changes, in his own words.
4. Only then: smallest retrospective campaign on one yeast dataset with fixed-policy controls.
