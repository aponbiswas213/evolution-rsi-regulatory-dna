# EMG strategy-ranking-flip precondition test
Date 2026-12-20. Nothing published. Preregistered (PREREGISTRATION_EMG_FLIP.md,
2 disclosed compute amendments before analysis).

## Dataset audit
| Dataset | Scale | Access/licence | Verdict |
|---|---|---|---|
| GRABMyo | 43 users, days 1/8/29, 17 gestures, 7 trials, 28 EMG ch, 2048 Hz | PhysioNet 1.1.0 open download, CC BY 4.0 (LICENSE.txt verified); DOI 10.13026/701k-gs64 | **Used** |
| NinaPro DB6 | 10 users, 10 sessions/5 days, 14 ch, 7 grasps | ninapro.hevs.ch portal; licence terms not explicit CC; cite Palermo et al. | Audit only; exact access: register/download DB6 .mat from portal, confirm terms before redistribution |
| CEMHSEY | 13 users x 11 days, 320 ch, 7 grasps/11 gestures | Zenodo 15077957/15070187, CC BY 4.0 | Future; HD size infeasible for pilot |
| GRABMyoFlow / Kaufmann | +20 users 3 days / 1 user 120 days | PhysioNet extension | Future long-horizon |

## Run
GRABMyo participants 1-16 (dev 1-8, test 9-16), sessions 1-3 chronological,
5,712 trial files range-downloaded (middle 1-4 s), 0 failures, features
12 windows x 84 (MAV/RMS/WL x 28 ch). Train/calibration trials 1-5,
test trials 6-7. 8-strategy portfolio (frozen/recal2/recal5/pooled/
forearm/wrist/znorm/nearest-centroid), shrinkage LDA.

## Results (accuracy, all 16 users)
| strategy | S1 | S2 | S3 |
|---|---|---|---|
| frozen_lda | .438 | .298 | .286 |
| recal2 | .289 | .288 | .293 |
| recal5 | .438 | .419 | .477 |
| pooled_recal2 | .431 | .389 | .408 |
| forearm_recal2 | .212 | .210 | .247 |
| wrist_recal2 | .236 | .202 | .222 |
| znorm_frozen | .438 | .294 | .299 |
| nc_recal2 | .212 | .214 | .208 |

- Drift real: frozen .438 -> .286 by day 29; feature drift S1 .040, S2 .095, S3 .123.
- Ranking instability real: Kendall tau S1-S2 .47, S1-S3 .42, S2-S3 .50;
  best strategy differs S2 vs S3 for 50% of users.
- But oracle headroom small: test oracle .459 vs dev-frozen-best (recal5) .433,
  gap **+2.59 pp** CI [0.38, 6.25] — below preregistered 3 pp gate.
- Strategy x session interaction permutation p=.23 (NS, 16 users).
- Meta arms test: frozen-best .433 > Thompson bandit .412 > online drift-gated
  .282; oracle .459. Bandit/online do not beat frozen.
- Dominant effect is calibration budget: recal5 >> recal2/pooled >> frozen
  cross-session; cost-adjusted (1 pp/trial) recal5 still best (.383).
  Conventional recalibration with enough labels solves most of the problem —
  exactly ChatGPT's named central risk.

## Gates
- FLIP PASS: **FAIL** (tau/best-diff criteria met, oracle gap 2.59 < 3 pp).
- BANDIT PASS: FAIL. KILL criterion (tau>.8 and gap<2) not triggered either:
  intermediate zone — rankings flip, headroom over best frozen strategy small.
## Verdict
Precondition partially present: drift changes rankings (tau~0.5), but a single
strong frozen strategy (recalibrate with 5 trials) captures nearly all oracle
value; bandit/online selection adds nothing at 3 sessions/16 users.
EMG RSI claim not supported yet. Next discriminating test needs: equal
calibration-budget portfolio (remove recal5 budget confound), more sessions
(DB6 10 sessions / CEMHSEY 11 days), hardware-cost objectives, and
strategy = search operator not just recalibration amount.
Files: PREREGISTRATION_EMG_FLIP.md, code/download_features2.py, code/analyse.py,
results/summary.json, results/emg_flip_figure.png, data/features.npz (19 MB, not redistributed).
