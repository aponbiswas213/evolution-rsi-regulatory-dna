# Cold-start arena search: evolution must discover the best, RSI must earn its tax

Date: 2026-12-21. Status: research synthesis, nothing run, nothing published.
Criterion (Apon): **no best/frozen version available beforehand** — evolution discovers
the best from scratch and tests it; RSI is genuinely the solution, not decoration.

## Why cold-start changes the verdict

Stages 1–12 lesson: online RSI never beat a *frozen evolved champion*, because the
champion already encoded the arena's structure and adaptation only added variance/tax.
Cold-start removes that champion. But it does **not** automatically favour RSI:
a frozen-from-scratch baseline (fixed sensible policy, never adapted, same cold start)
is the honest comparator, plus greedy-from-scratch, Thompson/BO-from-scratch, and
fixed evolution. RSI wins only if **policy improvement during the campaign** beats
all of those at equal total budget including validation/exploration calls.

Necessary conditions (all must hold):
1. **True cold start:** no pretrained surrogate/champion/policy usable; first labels
   must be bought by the campaign itself. Pretrained priors (PLM naturalness, EMG
   foundation encoder) break the criterion unless banned for every arm.
2. **Long horizon:** enough rounds that validation tax amortizes (≥20–50 decision
   rounds, not 3 rounds × 16).
3. **Shift changes strategy ranking**, not only candidate ranking: e.g. exploration
   pays early / exploitation late, diversity pays before a feedstock/host change,
   recalibration strategy flips by drift type. Precondition must be measured.
4. **Real co-measured labels** for every objective claimed (H1 lesson: LNPDB had
   no viability column; toehold hypervolume saturated). Kill-check before pilot.
5. **Publishable** retrospective on real data first; wet lab later strengthening.
6. **Novelty:** exact combination audited; absence in search ≠ proof.

## Candidate evaluation

Scoring 5=best: cold-start purity / horizon / strategy-ranking shift / real
co-measured data / publishable / novelty gap.

| # | Arena | Cold | Horizon | Shift-flips-strategy | Data | Publ. | Gap | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | **Wearable EMG decoder, new user, multi-day drift** | 5 | 5 | 5 | 5 | 5 | 4 | **Top 1** |
| 2 | **Protein directed evolution, new target, no prior labels, shifting assay** | 4 | 4 | 4 | 5 | 5 | 2 | **Top 2, crowded** |
| 3 | LNP formulation, new cargo/cell, activity+viability | 4 | 3 | 4 | 3 | 5 | 4 | Rescue-data dependent |
| 4 | Phage–bacteria coevolution steering | 5 | 4 | 5 | 2 | 4 | 4 | Data too small retrospective |
| 5 | ALE selection schedule, new strain/condition | 5 | 5 | 5 | 1 | 3 | 4 | Counterfactuals unqueryable |
| 6 | Microbial consortia, changing feedstock | 5 | 3 | 5 | 2 | 3 | 4 | Simulator-oracle risk |
| 7 | Toehold biosensor panel, new trigger family | 4 | 2 | 3 | 5 | 4 | 3 | Saturated HV, greedy won (H1) |
| 8 | Assay-panel/screening campaign design | 3 | 4 | 4 | 4 | 4 | 3 | Priors exist, shift contrived |
| 9 | Cell-culture media across lines/scales | 4 | 3 | 4 | 2 | 3 | 3 | Public real data scarce |
| 10 | Organoid differentiation protocol | 5 | 3 | 5 | 1 | 2 | 4 | No counterfactual labels |

## Top 1 — Wearable EMG, cold-start new user (recommended)

**Cold start is natural, not contrived:** a new prosthesis/wearable user has no
decoder, no calibration labels, no champion. Evolution searches decoder
configurations (channel subsets, features, architecture, augmentation,
recalibration schedule); RSI improves the *search/recalibration policy* as drift
(electrode shift, sweat, fatigue, re-donning, day change) changes which strategy
works. Labelled calibration minutes are the expensive currency.

**Verified data:** GRABMyo — 43 participants, 3 sessions (Days 1, 8, 29), 16
gestures + rest, CC-BY-4.0, PhysioNet/NEMAR. NinaPro DB6 multi-session with
persistent cross-day shift; test-time adaptation literature confirms drift
severity and strategy differences (adaptive BN vs GMM+replay vs meta-learning
few-shot). Co-measured objectives in same recordings: accuracy, calibration
labels/minutes, latency/model size, worst-session robustness — no missing-column
trap. Chronological future-session holdout is clean.

**Kill-checks before pilot:**
- K1 Strategy-ranking flip: portfolio of ≥6 decoder/recalibration strategies;
  ranking correlation across days/users significantly <1, with ≥2 strategies
  each winning ≥20% of user-days. If one strategy always wins, frozen wins — kill.
- K2 Cold-start purity: ban pretrained encoders/meta-learned priors for all arms,
  or run them as a separate labelled warm-start arm. No silent champion.
- K3 Horizon: ≥3 days × multiple calibration rounds/day simulated chronologically;
  if only Day1→Day2 single jump, horizon too short — kill/extend with DB6 sessions.
- K4 Label budget realism: calibration labels counted identically; unlabelled
  adaptation data counted as stream access, same for all arms.

**Pilot design (preregister):**
- Units: user (43), chronological Day1 cold start → Day8 → Day29 sealed future.
- Arms equal label/stream budget: (a) frozen-from-scratch fixed policy,
  (b) greedy recalibration, (c) contextual bandit over strategies,
  (d) fixed evolution of decoder configs, no policy RSI,
  (e) evolution + bounded RSI policy (versioned, keep/rollback on past sessions
  only), (f) oracle strategy per day (upper bound, reporting only).
- Primary: accuracy per labelled calibration minute on future days; secondary
  worst-day accuracy, time-to-recover after shift, model size/latency Pareto.
- Gates: RSI beats frozen-from-scratch AND bandit AND fixed evolution,
  cluster=user bootstrap CI excludes 0; online claim only if policy versions
  adopted >0 and ablation no-RSI loses. Kill if K1 fails.

**Novelty audit:** EMG domain adaptation/recalibration/meta-learning crowded;
two-level evolutionary candidate search + versioned RSI search-policy with
rollback, cold-start, equal label budget, future-day holdout — not found in
searched terms. Formal search required; not proof.

## Top 2 — Protein directed evolution, new target, shifting assay

**Cold start:** new enzyme/target, zero target-specific labels; evolution proposes
mutants, RSI adapts acquisition/operator policy across rounds and an assay-condition
shift (temperature/substrate/pH) mid-campaign. Long horizon via many simulated
rounds on real DMS labels.

**Verified data:** ProteinGym DMS landscapes; FolDE benchmark (17 single + 3
multi-mutation, no initial labelled data, 3×16 rounds) and MODIFY cold-start
library design prove retrospective cold-start simulation is publishable.
**Crowding warning:** FolDE, MODIFY, JustEvo, EVOLVEpro, EnzymeRSI already occupy
cold-start/low-N directed evolution; PLM naturalness is a strong pretrained prior
that breaks pure cold-start unless banned — and banning it makes baselines
unrealistically weak vs field practice. Horizon in published benchmarks is short
(48–96 measurements); RSI tax may not amortize.

**Kill-checks:** K1 ≥20 rounds feasible per landscape without pool exhaustion;
K2 co-measured multi-objective labels (activity+stability/expression) on same
variants, not merged across assays; K3 condition-shift landscapes exist
(same variants, ≥2 conditions) else shift is invented; K4 novelty vs
FolDE/JustEvo/EnzymeRSI exact-combination search.

**Pilot:** landscapes as units, cold start round 0 empty, 24 rounds × 16,
mid-campaign condition switch on paired-condition subset; arms frozen-from-scratch
acquisition, greedy, Thompson/BO, fixed evolution, evolution+RSI, FolDE-style
warm-start labelled separately. Gate: RSI beats frozen-from-scratch and BO
cluster=landscape; kill if horizon/co-measured/shift data fail.

## Others — why not top

- **LNP rescue:** Kumar & Ardekani 6,398–6,454 formulations activity+viability
  curated (arXiv:2411.14293) and LNP Atlas 1,092 formulations CC BY 4.0 may fix
  H1 missing-viability, but labels are literature-mined/classified, contexts
  heterogeneous, horizon = sequential contexts contrived. Re-audit co-measured
  continuous labels per context before any pilot; third place.
- **Phage coevolution:** genuine opponent shift and strategy-order effects
  (sequential vs cocktail), but retrospective datasets are tiny (3–6 replicates,
  10 passages); cannot power policy comparison. Wet-lab-first, not publishable
  retrospective. Future collaboration arena.
- **ALE schedule:** perfect cold-start/shift/horizon, ALEdb is mutation catalogue
  (>11,000 mutations, 11 publications), not schedule counterfactuals. No oracle.
- **Consortia:** real screens exist (1,159 algal-bacterial consortia) but single
  context; feedstock-shift counterfactuals unmeasured, simulator circularity.
- **Toehold:** H1 already showed saturated hypervolume, greedy-favourable.

## Recommendation

Run **EMG K1 ranking-flip kill-check first** (cheapest decisive test, real
CC-BY data, true cold start). In parallel, protein K2/K3 co-measured+shift
data audit. Whichever passes kill-checks becomes the cold-start RSI pilot;
if both fail, conclusion is cold-start alone does not rescue RSI — publishable
negative with frozen-from-scratch discipline.

## Sources verified in this search
- GRABMyo CC-BY-4.0, 43 users × Days 1/8/29: https://registry.opendata.aws/grabmyo/
- NinaPro DB6 drift/TTA strategies: https://arxiv.org/abs/2601.04181
- Kumar & Ardekani LNP activity+viability: https://arxiv.org/pdf/2411.14293
- LNP Atlas 1,092, CC BY 4.0: https://pubmed.ncbi.nlm.nih.gov/41419756/
- FolDE cold-start benchmark: https://pmc.ncbi.nlm.nih.gov/articles/PMC12636759/
- MODIFY cold-start library: https://www.nature.com/articles/s41467-024-50698-y
- ALEdb catalogue: https://pubmed.ncbi.nlm.nih.gov/30357390/
- Phage sequential vs cocktail: https://pmc.ncbi.nlm.nih.gov/articles/PMC13119524/
- Self-CMA-ES online hyperparameter adaptation precedent: https://ar5iv.labs.arxiv.org/html/1406.2623
