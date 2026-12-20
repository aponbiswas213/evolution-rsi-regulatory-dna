# CSH cold-start hybrid EMG pilot — G0 closure
Date 2026-12-21. Nothing published. Design: HYBRID_COLDSTART_REDESIGN.md.
G0 kill-checks run first on existing emg_flip GRABMyo data (16 users,
sessions days 1/8/29); pilot NOT run because G0 fails.

## G0 results
| Check | Criterion | Result | Verdict |
|---|---|---|---|
| Strategy-ranking flip | rankings unstable, ≥2 strategies winning ≥20% user-days, oracle headroom ≥3 pp | tau S2–S3 mean 0.51 (unstable), but equal-budget oracle gap **1.46 pp**; pooled_recal2 wins **29/32 user-days (91%)** | **FAIL** |
| Horizon | ≥20 decision rounds | 3 sessions; 10 calibration rounds (5 trials × S1+S2) before future day; ≥20 only by artificial window-splitting | **FAIL** |
| Co-measured objectives | accuracy + calibration cost same recordings | yes | PASS |

Equal-budget recheck (all strategies recal2, removing recal5 budget
confound from EMG flip test): pooled_recal2 S2 .389 / S3 .408 dominates
recal2 .288/.293, znorm .294/.299, forearm/wrist/NC .20–.25. Test oracle
.382 vs dev-frozen-best pooled .368. Earlier flip signal (tau ~0.5,
best differs 50% users) was largely calibration-budget ranking, not
search-strategy ranking. Interaction p=.23 NS (prior report).

## Closure verdict
EMG CSH pilot not run, per redesign kill rule: "If K1 fails, cold-start
does not rescue RSI." A frozen pooled-recalibration policy captures
nearly all oracle value; genome evolution interleaving tax cannot be
repaid from 1.46 pp headroom over 10 rounds. This is the publishable
negative: drift is real, strategy-ranking flip at equal budget is not.

Reopen only with: ≥10-session data (NinaPro DB6 / CEMHSEY 11 days,
licence/size audit pending), equal-budget portfolio where ≥2 strategies
each win ≥20% user-days, oracle gap ≥3 pp.

## Protein audit alternative
- Data: ProteinGym substitution benchmark ~2.7M variants / 217 DMS assays
  (MIT; verified via repo README search 2026-12-21), landscapes as units,
  ≥20 rounds × 16 feasible without pool exhaustion on large assays.
- Fatal crowding: EnzymeRSI (arXiv:2611.06321, Nov 2026) already claims
  dual-loop RSI enzyme design with ProteinGym + wet-lab; FolDE/MODIFY/
  EVOLVEpro occupy cold-start directed evolution. PLM prior breaks pure
  cold-start; banning it weakens baselines vs field practice.
- Co-measured multi-objective (activity+stability same variants) and
  condition-shift (same variants ≥2 conditions) subsets unverified —
  required kill-checks K2/K3 before any pilot; most DMS assays are
  single-objective single-condition, so likely fail like LNP/toehold.
- Recommendation: do not pivot blindly. Protein CSH only if K2/K3 audit
  finds ≥20 landscapes with co-measured objectives or paired conditions
  AND exact-combination novelty vs EnzymeRSI survives formal search.
  Otherwise cold-start RSI programme closes with EMG+LNP+toehold
  negatives; frozen evolved policy (Stages 6–10) remains the result.

Files: code/g0_killcheck.py, results/g0_summary.json,
results/csh_figure.png. Prior: emg_flip/EMG_FLIP_REPORT.md.
