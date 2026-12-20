# Preregistration H1 — hybrid pilot (2026-12-20, before pilot run)

## LNP kill-check (already audited, gate)
LNPDB CSV (author repo data/LNPDB_for_LiON/LNPDB.csv, MIT, MD5 b142748a57c534312719ed3f24e6723f,
SHA256 3493f27306419facd0958589030ed37f272f05c81ad47dd7bc1b8ce0284a57b3):
19,797 rows (19,528 experimental + 269 catalog). Kill-check: co-measured activity+viability
>=5 contexts x 500. **FAIL by construction**: no viability column; each Formulation_ID has
exactly one Experiment_method; diameter/zeta/hemolysis only 96/96/90 rows. Therefore LNP
Pareto pilot NOT run as designed. Context shift quantified instead (see H1_REPORT).
Fallback per instruction: toehold audit + pilot.

## Toehold fallback pilot
Data: midas-wyss/engineered-riboregulator-ML data/newQC_toehold_data.csv (GPL-3.0 repo),
MD5 8c997d4a642a7bcb364629b2ee6a9555, SHA256 matches LFS oid 0b3dea7e...6150da.
244,000 rows; QC on_qc>=1.1 & off_qc>=1.1 => 91,534 with ON+OFF co-measured.
Contexts = source_sequence with >=600 QC rows, excluding smallpox (23,215, dominates) and
random_sequences. Dev contexts: first 8 alphabetical; test contexts: next 12 alphabetical
(sealed until run). Objectives maximize ON, maximize tightness=1-OFF. Metric Pareto
hypervolume of queried set, ref (0,0), budget 300/context/seed, batch 50, initial 50 shared
random, 5 seeds. Surrogate: ridge on 4-mer counts (256) + GC, bootstrap ensemble 8, refit
on prior (dev contexts subsample 20k) + revealed. Prior identical all arms.
Arms: greedy scalar, Greedy-P, EHVI-MC, qPOTS, fixed_evolution (pool recombination score),
frozen_genome_thompson, hybrid, hybrid_no_detector, hybrid_no_online, hybrid_no_generator.
Genome weights tuned on dev contexts only (small grid, frozen). Hybrid detector: calibration
error of prior on initial revealed > dev median => online scalar tightness-weight adaptation
sign-constrained shrinkage, rollback if next batch HV gain below frozen arm proxy (revealed
mean). Generator: mutate top-20 revealed, exact-match pool credit only, charged budget.
Gates: hybrid beats best baseline AND frozen, paired context-seed CI excludes 0, majority
contexts, no catastrophic loss (<-0.02 HV any context mean). Online claim requires
hybrid > hybrid_no_online in detector-fired episodes. Null honest.

Amendment 1 (pre-result, compute): EHVI-MC exact HV loop too slow (>6 min, no output);
replaced with analytic rectangle-improvement approximation vs current Pareto front.
No results inspected before amendment.
Amendment 2 (partial first-context output seen, disclosed): HV saturates ~0.99-1.0 at 300;
prior subsample 20k->5k, ensemble 8->4 for compute; record HV checkpoints 100/200/300,
primary remains HV@300, HV@100 secondary discriminating metric.
Amendment 3 (compute, partial saturation output seen): exact fast ridge via precomputed
prior XtX/XtY + revealed update, bootstrap replaced by lambda ensemble {3,10,30,100}
for uncertainty. Same surrogate family/budget/arms/gates.
