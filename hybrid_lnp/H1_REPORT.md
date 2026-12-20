# Stage H1 — Hybrid LNP pilot: kill-check FAIL, toehold fallback null

Date 2026-12-20. Nothing submitted/published. GitHub update prepared locally only.

## LNPDB audit
- Source: author repo `evancollins1/LNPDB`, `data/LNPDB_for_LiON/LNPDB.csv`, MIT licence
  (repo; paper CC BY, DOI 10.1038/s41467-026-68818-1). 19,797 rows x 66 cols
  (19,528 experimental + 269 catalog), MD5 `b142748a57c534312719ed3f24e6723f`,
  SHA256 `3493f27306419facd0958589030ed37f272f05c81ad47dd7bc1b8ce0284a57b3` (matches mirror).
- **Kill-check FAIL**: co-measured activity+viability >=5 contexts x 500 is impossible in
  this table — no viability column exists; every Formulation_ID has exactly one
  Experiment_method (luminescence 14,630; discretized 3,058; protein abundance 766;
  uptake 479; diameter 96; zeta 96; hemolysis 90). LNP Pareto pilot not run as designed.
  The 6,454-formulation activity+viability dataset (Kumar & Ardekani 2025) is a different
  curation, not LNPDB; obtaining it is the LNP rescue path.
- Context shift is real: contexts HeLa 7,783 / A549 2,569 / HepG2 2,000 / DC2.4 1,703 /
  RAW264.7 1,200 etc.; same-IL activity correlation HeLa-RAW 0.43, HeLa-Mouse_B6 0.14,
  HepG2-Mouse_B6 0.41, A549-Mouse_B6 -0.05. Only 539/12,233 luminescence formulations
  measured in >1 context. Shift exists, co-measured Pareto labels do not.

## Toehold fallback audit
- `midas-wyss/engineered-riboregulator-ML` `data/newQC_toehold_data.csv`, GPL-3.0 repo,
  MD5 `8c997d4a642a7bcb364629b2ee6a9555`, SHA256 = LFS oid `0b3dea7e...6150da`.
  244,000 rows; QC>=1.1 => **91,534 ON+OFF co-measured**, 930 sources, log ON/OFF corr 0.29.
  Audit PASS. Contexts >=600 QC excl. smallpox/random: 16 (8 dev / 8 test).

## Pilot (preregistered, 3 disclosed compute amendments)
10 arms x 8 held-out source contexts x 5 seeds, budget 300, Pareto HV (ON, tightness=1-OFF).
- **HV saturates**: greedy 0.9989 > qPOTS 0.9981 > Greedy-P 0.9975 > hybrid_no_online
  0.9959 > frozen 0.9958 > **hybrid 0.9957** > EHVI 0.9949 > fixed_evolution 0.9945.
  HV@100 also greedy-led (0.9961 vs hybrid 0.9787).
- Hybrid vs frozen -0.00013 CI [-0.00105,+0.00077]; vs greedy -0.00319 CI excludes 0
  (hybrid worse); vs qPOTS -0.00239 CI excludes 0. **All gates FAIL.**
- Detector fired 90% (threshold too loose / calibration always poor cross-context);
  hybrid vs no-online -0.00016 CI excludes 0 — online slightly harmful again.
- Generator waste 55/300 queries (exact-match mutants almost never in pool) — Stage 5
  lesson repeats. Hybrid_no_generator ≈ frozen, confirming generator is pure tax here.
- Mean ON greedy 0.565 vs hybrid 0.455: scalar greedy exploits ON, HV ceiling hides it.

## Verdict
Hybrid does not beat greedy/frozen in toehold arena; HV metric saturated at this budget/
pool richness — greedy-favourable regime again. LNP arena blocked by missing viability,
not by method. Next: (1) obtain Kumar 6,454 activity+viability data or LNP Atlas for true
Pareto; (2) toehold discriminating metric (budget 50, HV ref stricter, worst-context,
crosstalk panel) before any hybrid claim; (3) detector threshold recalibration on dev.
No RSI/hybrid claim. Files: PREREGISTRATION_H1.md, code/h1_pilot.py,
results/h1_results.csv, results/h1_summary.json, results/h1_figure.png.
