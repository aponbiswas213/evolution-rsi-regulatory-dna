# Hybrid model design: frozen genome + Thompson + shift-gated bounded RSI

Date: 2026-12-20. Status: design + literature search, nothing run/published.
Context: FIELD_SEARCH_RSI.md (LNP top, toehold second), DeepSeek ALE/directed evolution, Stages 1-12 lessons.

## Core idea
Don't choose greedy vs frozen vs online globally. Regime detector switches:
- **Stable + strong surrogate + single objective:** greedy/Greedy-P (king there, proven)
- **Stable + local/Pareto structure:** frozen evolved genome + Thompson (proven +1.1-1.8pp saturation, external direction)
- **Detected shift / weak surrogate / Pareto conflict:** bounded online adaptation activates, sign-constrained scalar-only, shrinkage to frozen, rollback if validation fails
- **Generation:** evolutionary operators propose candidates; oracle credit only real labels; exact-match waste charged

## Architecture
1. **Surrogate ensemble** per objective (activity, viability, size...), calibrated, uncertainty.
2. **Frozen policy genome** meta-evolved across development contexts: weights mean/uncertainty/novelty/redundancy/Pareto hypervolume contribution/diversity. Frozen before sealed contexts.
3. **Thompson selector:** posterior sample per objective, Pareto-optimal set (qPOTS-style), batch maximin diversity.
4. **Evolutionary generator:** mutation/recombination of formulation components (lipid ratios, head/linker/tail swaps for LNP; sequence motifs toehold), novelty-aware batch selection (EGBO precedent).
5. **Regime/shift detector:** calibration error, residual CUSUM, context embedding distance, Pareto conflict rate, surrogate disagreement. Thresholds preregistered on development contexts. Hysteresis to avoid flapping.
6. **Bounded online module (shift only):** adapt ≤3 scalars (temperature, novelty weight, toxicity penalty), sign-constrained, shrinkage prior centred frozen, propensity-logged exploration ≤10% budget, adoption only if held-out-half improvement, rollback otherwise. Stage11/12 lessons encoded: no full-theta queried fit, no anti-inheritance flip.
7. **Version ledger:** every policy version, detector state, oracle call incl. policy-evaluation/exploration charged equal budget.

## Activation table
| Regime signal | Mode |
|---|---|
| Calibration good, no shift, hypervolume saturating | Greedy-P / frozen+Thompson |
| Local structure, Pareto trade-off | Frozen genome+Thompson+generator |
| Shift detected (CUSUM/calibration/context distance) | Online scalar adaptation ON |
| Online validation fails / harm | Rollback frozen, detector cooldown |
| Weak surrogate | Exploration fraction up, Thompson wider |

## Literature precedents / novelty
- Hybrid evolutionary-BO exists: EGBO, novelty-aware EGBO (Digital Discovery 2026) — evolutionary generation + qLogNEHVI ranking, synthetic benchmarks. https://pubs.rsc.org/dd/article/5/6/2684/1226530/Novelty-aware-evolutionary-Bayesian-optimisation
- qPOTS Pareto Thompson (AISTATS 2025), TSEMO Thompson+NSGA-II — Pareto Thompson precedent.
- MetaBO/learned acquisition, non-myopic BO, EnzymeRSI — learned policy precedent, crowded protein.
- Drift detection Bayesian online learning (NeurIPS 2021) change-point tempering precedent. http://proceedings.neurips.cc/paper_files/paper/2021/file/362387494f6be6613daea643a7706a42-Paper.pdf
- LNPDB verified: 19,528 formulations, 12,845 lipids, 42 publications, Nat Commun 2026. https://www.nature.com/articles/s41467-026-68818-1
- ALEdb: >11,000 mutations, 11 publications — mutation catalogue, NOT schedule counterfactuals; ALE retrospective pilot data weak, confirms DeepSeek infrastructure gap.

Defensible gap (not proof): regime-switching hybrid with frozen evolved genome + shift-gated bounded online + rollback, equal total budget incl. detector/exploration/policy calls, multi-objective real bio data, held-out contexts, vs frozen/greedy/EHVI/qPOTS. Formal novelty search required.

## Pilot 1: LNP real data (primary, publishable)
Kill-check: co-measured activity+viability per context ≥5 contexts ×500, scaffold-disjoint. If fail, toehold/AAV fallback.
Episodes held-out source/cell sequential, budget 100-300/episode. Objective Pareto hypervolume activity↑ viability↑ (+size constraint), worst-context secondary.
Arms equal budget: greedy, Greedy-P, EHVI/qNEHVI, qPOTS, fixed evolution, frozen genome+Thompson, hybrid full, hybrid no-detector, hybrid no-online, hybrid no-generator.
Gates preregistered: hybrid beats best baseline AND frozen on held-out contexts CI excludes 0, majority contexts, no catastrophic loss; online component claim requires hybrid > hybrid-no-online specifically in shift episodes. Null honest.

## Pilot 2: ALE retrospective (secondary, feasibility only)
Audit longitudinal trajectories with schedules+outcomes; ALEdb insufficient alone. If ≥50 trajectories with detectable shift found, retrospective scheduling pilot vs frozen serial transfer; else record data gap, no simulator claim. Wet-lab only with biofoundry access/quote, not assumed.

## Fairness
Same surrogate/prior/data, every oracle call charged (exploration, detector validation, policy evaluation), scaffold/source-disjoint, sealed contexts, cluster bootstrap by context, ledger recomputation, duplicates 0.

## Kill criteria
EHVI/qPOTS saturate hypervolume; detector never fires or fires randomly; hybrid = frozen everywhere (online adds nothing — publish that); co-measured LNP subset too small; novelty search finds exact combination.
