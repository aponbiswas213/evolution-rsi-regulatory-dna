# EMG strategy-ranking-flip precondition test — preregistration
Date: 2026-12-20. Written before bulk download/analysis. Nothing published.
Hypothesis (ChatGPT field search): longitudinal wearable EMG drift changes which
decoder/recalibration strategy works, creating headroom for bandit/online policy
adaptation over a frozen strategy. This test checks the precondition only;
it is not an RSI claim.

## Dataset audit plan
- GRABMyo (PhysioNet 1.1.0, DOI 10.13026/701k-gs64; Sci Data 2022,
  10.1038/s41597-022-01836-y): 43 participants, 3 days (1/8/29), 17 gestures
  incl rest, 7 trials, 28 EMG ch (16 forearm+12 wrist) +4 aux, 2048 Hz.
  Open download via physionet.org/files/grabmyo/1.1.0/ (verified listing);
  licence file to record; NEMAR mirror states CC-BY-4.0.
- NinaPro DB6: 10 subj, 10 sessions/5 days, 14 ch, 7 grasps; portal
  ninapro.hevs.ch, licence terms less explicit, download heavier/gated in
  practice — audit only unless GRABMyo fails.
- CEMHSEY: 13 subj x 11 days, 320 ch, Zenodo 15077957/15070187, CC BY 4.0;
  very large HD data — audit/future, not pilot.
- Kaufmann 120-day single user, GRABMyoFlow extension: future.

## Pilot design (fixed)
- Participants 1-24 deterministic; dev users 1-12, test users 13-24.
- Sessions 1,2,3 chronological. Gestures 1-17, trials 1-7.
- Features: middle 1-4 s, 12 non-overlapping 250 ms windows; per EMG channel
  (28, aux excluded) MAV, RMS, waveform length => 84 features. Log1p.
- Train/calibration trials 1-5, test trials 6-7 every session (common test).
- Classifier: shrinkage LDA (closed-form, numpy; no sklearn on VM).
Strategy portfolio (equal test, calibration label budget disclosed):
 S0 frozen LDA (S1 train only)
 S1 recal LDA current-session trials1-2
 S2 recal LDA current trials1-5
 S3 pooled S1+current trials1-2, shrinkage
 S4 forearm-only (16ch) recal trials1-2
 S5 wrist-only (12ch) recal trials1-2
 S6 unsupervised session z-norm (calibration trials, no labels) + frozen LDA
 S7 nearest-centroid recal trials1-2
- Ranking flip metrics per user-session (S2,S3 primary; S1 reference):
  best-strategy identity, Kendall tau of strategy accuracies S1 vs S2, S1 vs S3,
  S2 vs S3, across users; oracle-best minus dev-frozen-best gap;
  strategy x session interaction (permutation within user).
- Meta arms on test users, episodes ordered all S2 then S3 (chronological):
  frozen-best-on-dev, Thompson bandit over strategies (reward=accuracy,
  revealed after episode), online drift-gated (choose recal if feature drift
  S_current vs S1 above dev median else frozen), oracle per episode.
  Cost-adjusted secondary: accuracy - 0.01*calibration_trials_per_gesture.
## Gates / kill criteria
- FLIP PASS: oracle-frozen gap >=3 pp on test episodes AND (best strategy
  differs across sessions for >=30% users OR mean tau S2-S3 <0.6).
- BANDIT PASS (secondary): Thompson > frozen-best paired, CI excl 0.
- KILL: tau>0.8 all pairs and oracle gap <2 pp => no ranking flip;
  EMG RSI precondition fails on this dataset, stop.
- Report nulls as-is; cluster bootstrap by user; no test-set tuning.

## Compute amendment (2026-12-20, before any analysis/labels inspected)
Download rate ~1000 files/4min at 24 workers made 24 users infeasible in session.
Reduced deterministic subset: participants 1-16, dev 1-8, test 9-16; workers 48,
as-completed collection. All other design/gates unchanged.
Amendment 2: first download timed out (no labels inspected); direct S3 range
requests for middle segment only, checkpointing, retries. Design unchanged.
