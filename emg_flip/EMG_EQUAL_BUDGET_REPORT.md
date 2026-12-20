# EMG equal-budget diagnostic — recal5 confound removed

Date: 2026-12-20 (evening, after EMG_FLIP_REPORT.md). Post-hoc exploratory
diagnostic, not a preregistered gate. Nothing published.

## Question
The EMG flip test failed its gates, but its best frozen strategy (recal5)
used 5 calibration trials while most rivals used 2. Was real oracle
headroom masked by that budget confound? This was the first next test
named in EMG_FLIP_REPORT.md.

## Method (fixed before running)
- Exact accuracy computation reused from `emg_flip/code/analyse.py`
  (GRABMyo participants 1–16, sessions day 1/8/29, shrinkage LDA portfolio).
- Portfolio restricted to calibration cost ≤2 trials: frozen_lda, recal2,
  pooled_recal2, forearm_recal2, wrist_recal2, znorm_frozen, nc_recal2.
  Only recal5 excluded. No new strategies, no tuning.
- Dev users 1–8 select the frozen-best strategy on sessions 2+3;
  test users 9–16, sessions 2+3 (16 episodes). Oracle gap with
  user-cluster bootstrap (2,000 resamples); Thompson bandit with the
  original prior/update, 50 seeds.

## Results
- Dev-best and test-best are the same strategy: **pooled_recal2**
  (dev 42.9%, test **36.8%**).
- Test oracle **38.2%**; oracle gap over frozen-best **+1.46 pp**,
  95% CI **[0.00, 3.57]** — smaller than the original +2.59 pp and
  consistent with zero.
- pooled_recal2 is the per-episode oracle winner in **14 of 16** test
  episodes (recal2 once, forearm_recal2 once).
- Thompson bandit **35.9%** — still below frozen-best 36.8%.
- Ranking instability remains (mean Kendall tau S1–S2 0.40, S1–S3 0.36,
  S2–S3 0.41), but best-strategy differs S2 vs S3 for only **18.8%**
  of users (was 50% with recal5 in the portfolio).

## Verdict
Removing the budget confound does not reveal hidden headroom — it
removes it. At equal calibration budget, one frozen conventional
strategy (pool session-1 data with 2 recalibration trials) captures
nearly all oracle value, and online/bandit selection still adds
nothing. EMG at 3 sessions / 16 users is closed as an RSI arena for
now; reviving it needs more sessions (NinaPro DB6 10 sessions or
CEMHSEY 11 days) and strategies that are search operators, not
recalibration amounts. This does not overturn the preregistered
FLIP FAIL; it closes its main loophole.

Files: PLAN.md, equal_budget.py, summary.json in this folder.
