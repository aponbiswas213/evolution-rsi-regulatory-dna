# Field search: where evolution + bounded RSI can be the best choice

Date: 2026-12-20. Status: research synthesis, nothing run, nothing published.

## Hard criteria (Apon, 2026-12-20)

1. **Real-world data** — primary evidence from measured data, not a simulator we invented.
2. **Publishable later** — a credible paper path without wet lab initially (retrospective/prospective-in-silico on real labels), wet lab as later strengthening, not a prerequisite.
3. Greedy structurally weak: expensive/scarce measurement, context shift, multi-objective trade-off, long horizon, open-ended generation.
4. Data abundance: many sequential episodes/contexts so a search *policy* can learn and be tested on held-out contexts.
5. Bioengineering relevance.
6. Exact combination not already done — novelty audited, never claimed from absence alone.

## Lessons carried from regulatory DNA (Stages 1–12)

- Greedy is king in rich pool + strong surrogate + single objective. RSI tied/lost there.
- Evolved policy won where local structure + sequential information mattered (saturation arena, +1.1 to +1.8 pp over Greedy-P, externally confirmed direction).
- Online self-modification never beat the frozen evolved policy in any form tested.
- Therefore the next field must give RSI *headroom greedy cannot use*: Pareto trade-offs, context shift where today's diversity buys tomorrow's transfer, epistatic valleys, opponent adaptation, or sequential tasks. And baselines must be strong (Thompson, UCB, EHVI/qEHVI, fixed evolution, frozen policy), not just top-mean greedy.

## Novelty warning (verified)

Learned acquisition already exists: MetaBO meta-learns acquisition by RL across BO tasks; deep-kernel acquisition is trained end-to-end across tasks; non-myopic BO explicitly addresses greedy myopia. EnzymeRSI (Nov 2026 preprint, arXiv:2611.06321) already claims dual-loop RSI for enzyme design with adoption/rollback at matched budget. Self-adaptive evolution / learned CMA-ES step-size control is established.

Defensible gap, if it survives formal search: **evolutionary candidate generation + versioned search-policy genome with keep/rollback at equal total budget (including policy-evaluation calls) + sequential context shift + multi-objective real bio data, tested on held-out contexts.** Not found in our searches; that is absence of evidence, not proof of novelty. Formal novelty/patent search required before any claim.

Source-quality note: several search hits (freederia.com) state their records are synthetic/simulated unless verified; excluded from evidence.

## Candidate evaluation (12 fields)

Scoring: real data / publishable-no-wetlab / greedy weakness / context+multi-objective / episodes / novelty gap. 5 = best.

| # | Field | Real data | Publishable | Greedy weak | Shift+Pareto | Episodes | Gap | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | **LNP formulation** | 5 | 5 | 5 | 5 | 5 | 4 | **Top 1** |
| 2 | **Toehold/biosensor specificity** | 5 | 5 | 5 | 4 | 4 | 4 | **Top 2** |
| 3 | Protein multi-objective + shift | 5 | 5 | 5 | 5 | 4 | 2 | Strong, crowded (EnzymeRSI/LaMBO) |
| 4 | AAV capsid epistatic valleys | 5 | 4 | 5 | 3 | 3 | 3 | Fallback |
| 5 | Synthetic microbial consortia | 3 | 3 | 5 | 5 | 4 | 4 | Simulator-oracle risk |
| 6 | Phage/antimicrobial coevolution | 4 | 4 | 5 | 4 | 3 | 3 | RL prior art strong |
| 7 | ALE selection schedule | 3 | 2 | 5 | 4 | 2 | 4 | Counterfactuals unqueryable |
| 8 | Enzyme under shifting conditions | 3 | 4 | 5 | 5 | 3 | 2 | EnzymeRSI collision, confounding |
| 9 | Fermentation under shift | 2 | 3 | 4 | 4 | 3 | 3 | Public real data scarce |
| 10 | Metabolic pathway/strain | 2 | 2 | 5 | 5 | 2 | 3 | FBA is an LP; synthetic circularity |
| 11 | Organoid differentiation | 2 | 2 | 5 | 5 | 1 | 4 | No counterfactual labels; needs lab |
| 12 | CRISPR guide alone | 5 | 4 | 1 | 2 | 3 | 2 | Reject: one-shot ranking, greedy near-optimal |
| — | Materials/battery/catalyst | 5 | 5 | 4 | 5 | 5 | 2 | Comparator/control arm only, low bio relevance |

### 1. LNP drug-delivery formulation — Top 1
- Real data: LNPDB 19,528 formulations, 12,845 unique ionizable lipids, 42 publications; 17,116 in-vitro formulations curated with source-disjoint validation; AGILE 1,200 lipids in HeLa + RAW 264.7 (ready two-context shift); COMET/LANCE >3,000 LNPs; 6,454-formulation dataset with activity + viability.
- Greedy weak: efficacy vs viability/toxicity vs size/PDI/zeta vs tropism Pareto; in-vitro→in-vivo and cell/source shift; top-mean collapses to toxic corners/one scaffold.
- Existing work is predictive model + top-candidate screening (AGILE, LiON, COMET), not versioned policy evolution across sequential contexts.
- Risk to verify first: co-measured activity+viability subset size per context; label heterogeneity; scaffold leakage.
- Publication path: methods + nanomedicine delivery paper, retrospective on real labels, no wet lab initially. Directly relevant to DUT nanomedicine direction.

### 2. Toehold switch / biosensor specificity — Top 2
- Real data: 91,534 toehold switches, 23 viral genomes + 906 human TFs, ON/OFF labels; METIS TX-TL ~1,000 points for condition tasks.
- Greedy weak: ON-only greedy → leaky OFF; single-trigger greedy → crosstalk to near-neighbour triggers; one lysate/host → context failure. Objectives: sensitivity, dynamic range, specificity/orthogonality, robustness.
- Gap cleaner than enzyme/protein in searched terms: no versioned keep/rollback policy RSI across target panels/contexts found.
- Risk: in-vivo data, transfer to cell-free must be stated; trigger-similarity leakage if split randomly — split by trigger family.
- Publication path: synthetic-biology diagnostics design paper, retrospective real labels.

### 3. Protein multi-objective + context shift
Paired data exist: EP-Seq 6,399 mutations activity+expression/stability; Hsp90 14,160 variants × 6 conditions; ProteinGym ~2.7M mutants / 217+ assays; Tsuboyama ~776k stabilities. Greedy scalarization collapses Pareto front. But LaMBO, MOQA, MetaRLBO, EnzymeRSI crowd the claim; differentiation must be bounded policy genome + campaign hypervolume + cross-task rollback. Keep as third option / comparator.

### 4. AAV capsid
201,426 variants, 110,689 viable; epistatic valleys greedy hill-climbing cannot cross; diversity/distance objective. Limit: viability label only, tropism/immunogenicity unlabelled at scale, pool ML-biased. Fallback if LNP co-measurement fails.

### 5. Synthetic consortia
Greedy structurally weak (keystone, cross-feeding, stability trade-offs), AGORA2 7,302 models, Clark 25-species design–test–learn. But oracle is largely FBA/gLV simulation — fails hard real-data criterion as primary evidence. Two-oracle design could rescue; still simulator-specific risk.

### 6. Phage/antimicrobial coevolution
Clearest opponent-adaptation argument; empirical antibiotic landscapes (15 drugs, complete 4-allele), phage–host 115,037 interactions. Static cocktail set-cover is submodular (greedy near-optimal) — must frame sequential steering. RL cycling prior art strong; complete landscape small.

### 7–11. ALE, enzyme shift, fermentation, metabolic, organoid
All conceptually greedy-weak, all fail hard criteria today: ALE counterfactual schedules unqueryable; enzyme-shift data confounded + EnzymeRSI collision; fermentation public real multi-campaign data scarce (IndPenSim is simulated); metabolic FBA optimum is exact LP, real combinatorial titer data small; organoid atlases are cell-rich but protocol-label-poor (26 protocols), needs partner lab.

### Comparator: materials/battery/catalyst
Materials Project >154k, OC20 1.28M relaxations, battery MOBO ~14M combinations. Hundreds of sequential tasks — ideal positive control for RSI mechanism. Low bio relevance; use as control arm, not headline.

## Recommended project

**Main: LNP multi-objective sequential-context RSI. Parallel clean-novelty arm: toehold specificity RSI. Control: materials task distribution with same machinery.**

### Preregistered pilot design (LNP)
- Kill-check first: count LNPDB records with activity + viability (+size/PDI) co-measured per source/cell type; require ≥5 contexts × ≥500 usable records, scaffold-disjoint. If fail → AAV fallback.
- Episodes = held-out sources/cell types, sequential. Budget 100–300 queries/episode, equal total including policy-evaluation calls.
- Objective: Pareto hypervolume (activity ↑, viability ↑) on next unseen context; secondary worst-context, scaffold diversity.
- Policy genome: weights on predicted mean, uncertainty, scaffold novelty, toxicity penalty, batch diversity, exploration schedule. Version kept only if beats predecessor at equal budget on held-out contexts, else rollback.
- Arms: top-mean greedy, Thompson, UCB, EHVI, fixed evolution, frozen policy, RSI-versioned, RSI-no-rollback ablation.
- Gates: RSI beats best strong baseline (EHVI/Thompson) on held-out contexts, CI excludes 0, wins majority contexts, no catastrophic loss. Report null honestly.
- Leakage: scaffold/source-disjoint splits, frozen surrogate protocol, ledger of every oracle call.

### Preregistered pilot design (toehold)
- Split by trigger family/virus. Budget batches 96/384. Score ON/OFF + worst-case crosstalk in panel + dynamic range.
- Policy genome: ON/OFF/crosstalk weights, panel allocation, diversity penalty, robustness sampling.
- Same arms/gates as LNP. Context shift: held-out trigger families; TX-TL condition tasks secondary.

## What would kill the direction
EHVI/Thompson saturate hypervolume at pilot budget on held-out contexts (no headroom); co-measured LNP subset too small; formal novelty search finds exact combination; RSI wins only in one simulator/context. Any of these → stop, publish honest negative, move to fallback.

## Sources (selected, verified in search)
- LNPDB / Nature Communications; Digital Discovery LNP analysis; COMET Nature Nanotechnology 2025; AGILE.
- Toehold 91,534 switches PMC7541447; METIS PMC9256728.
- ProteinGym PMC10723403; EP-Seq Nature Communications 2024; Hsp90 PMC7069724; Tsuboyama Nature 2023; LaMBO arXiv:2203.12742; EnzymeRSI arXiv:2611.06321.
- AAV Bryant et al.; FLIP benchmark.
- AGORA2 Nature Biotechnology; Clark et al. PMC8166853.
- Antibiotic RL PMC9882109; phage–host PMC13716831.
- Materials Project; OC20 arXiv:2010.09990.
- MetaBO / non-myopic BO summaries; learned CMA-ES step-size prior art.

Full URLs in research handoffs; verify primary sources before manuscript use. No novelty claim is made here.
