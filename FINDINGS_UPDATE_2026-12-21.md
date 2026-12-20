# Findings update — 2026-12-21

Post-Stage-12 arena search, hybrid model, and cold-start criterion.
Manuscript not submitted. External AI (ChatGPT/DeepSeek) used as
critique; all numbers below verified locally unless labelled verdict.

## Hybrid model / Stage H1
Regime detector + frozen genome/Pareto Thompson/generator + bounded
online adaptation with rollback. LNP kill-check FAIL (LNPDB: no
viability column, Pareto labels do not co-exist; context shift real).
Toehold fallback pilot null: greedy HV 0.9989 > hybrid 0.9957,
detector fired 90%, generator waste 55/300. See `hybrid_lnp/`.

## EMG ranking-flip (GRABMyo, CC BY 4.0)
Drift real (43.8% → 28.6% day 29), rankings flip (tau ~0.47–0.50),
oracle gap +2.59pp below 3pp gate; frozen recalibration captures
nearly all value. Equal-calibration-budget diagnostic: oracle gap
shrinks to +1.46pp CI [0.00, 3.57], flip rate 18.8%, frozen-best
wins 91% user-days. EMG closed as RSI arena at 3 sessions/16 users.
See `emg_flip/`.

## Cold-start criterion (Apon, 2026-12-21)
RSI belongs where no best/frozen version exists beforehand — genuine
unknowns, cold start, shifting strategy rankings, long horizon.
Applying RSI where greedy/frozen already is the final answer wastes
time. See `COLDSTART_ARENA_SEARCH.md`,
`HYBRID_COLDSTART_REDESIGN.md` (policy genome evolves inside
campaign; detector relative; generator earns budget by yield).

## CSH EMG pilot — closed at G0
Ranking-flip FAIL at equal budget, horizon FAIL (3 sessions).
Pilot not run per kill rule. See `csh_emg/`.

## External verdicts (unverified claims labelled)
- DeepSeek: one provisional survivor — automated ALE
  selection-regime discovery, Stage 0 audit + biofoundry quote only;
  abandon cold-start evolution if audit fails without funded pilot.
- ChatGPT: no arena certified; EPA AQS ozone monitoring-panel
  selection primary pilot, USGS river-level backup. G0–G2
  kill-checks now **complete — arena killed** (see below).

## EPA ozone cold-start — G0/G1 PASS, G2 FAIL, arena killed
EPA AirData daily ozone 2018–2024 (public domain), 37 state
domains, 833 domain-season-year blocks. G0 data/licence/horizon
PASS, G1 leakage audit PASS. G2 strategy-ranking crossover FAIL
(3 of 7 checks): online ridge wins 93.3% of blocks (777/833,
next trailing-7 3.1%), oracle strategy-switching headroom only
0.23% (5.954 vs 5.968 ppb RMSE, gate ≥3%), no phase crossover —
ridge modal everywhere, share rising 85.6% → 97.2% first to last
year. A frozen from-scratch ridge captures nearly all oracle
value; RSI policy-evolution tax cannot be repaid from that
headroom — same closure pattern as EMG. No RSI pilot run.
See `ozone_coldstart/`.

## References
`REFERENCES_VERIFIED.md`: 16/17 references verified; Ref 16 title
corrected, Ref 7 conflation flagged, Ref 15 unverified
(do-not-submit pending direct record check). Manuscript not yet
amended with corrections.

## Overall conclusion (unchanged, strengthened)
Frozen evolved policy + conventional adaptation captures the value
in every arena tested; online recursive self-modification tax never
paid. RSI remains unproven; cold-start arenas are the only place it
could genuinely be the choice, and none has passed kill-checks yet.
