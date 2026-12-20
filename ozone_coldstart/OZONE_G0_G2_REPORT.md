# EPA AQS ozone cold-start — G0–G2 kill-check report
Date: 2026-12-21. Preregistration: PREREGISTRATION_G0_G2.md (+ disclosed Amendment 1
on Event Type values, before G2 analysis). Nothing published. Kill-checks only;
no RSI pilot run.

## Verdict: G0 PASS, G1 PASS, G2 FAIL — arena killed
Online ridge dominates every domain/season/phase. Strategy-ranking crossover
precondition does not exist at equal budget in this formulation; a frozen
from-scratch ridge captures nearly all oracle value (headroom 0.23%).

## G0 — data/licence/domains/horizon: PASS
- EPA AirData daily_44201 2018–2024, 7 files, SHA256 in results/g0_g2_summary.json.
- Licence: EPA data public domain by default, 17 U.S.C. §105
  (https://pasteur.epa.gov/license/sciencehub-license.html).
- Raw rows 2,748,524; target rows 2,745,626 (daily max 8-hr ozone, ppb).
- Median 41 ppb, p99 72 ppb, negatives 0.
- Monitors 1,455 total, 968 kept (≥1,500 days, ≥70% coverage).
- 37 state domains ≥5 kept monitors, all 37 pass horizon
  (≥2,000-day span, ≥1,500 domain-days with ≥3 monitors). Gate was ≥12.

## G1 — leakage audit: PASS
- Domain series = daily median across kept monitors; coverage-only filter.
- Features lag ≥1 day / past-year climatology / ridge train-before-test-month
  by construction; no same-day pollutants/weather/AQI/neighbours.
- Chronological only, 365-day cold-start burn-in, then evaluation.
- Date parse failures 0, duplicate monitor-days after dedup 0.
- 833 complete domain-season-year blocks, median 23/domain, all 37 domains ≥18.

## G2 — strategy-ranking crossover: FAIL (3 of 7 checks)
Portfolio: persistence, trailing-7, trailing-30, seasonal-365, climatology,
online ridge (lags+seasonal, monthly refit, λ=10, no tuning).
| Check | Gate | Result | Verdict |
|---|---|---|---|
| Domains | ≥12 | 37 | PASS |
| Median blocks/domain | ≥8 | 23 | PASS |
| ≥2 strategies win ≥20% blocks | yes | ridge 93.3%, next trailing-7 3.1% | FAIL |
| Oracle headroom | ≥3% rel. | 0.23% (oracle 5.954 vs ridge 5.968 ppb) | FAIL |
| Mean pairwise Kendall tau | <0.80 | 0.664 | PASS |
| Top-2 each win ≥4 domains | yes | ridge 37, trailing-7 19 | PASS |
| Phase crossover | modal flips or ≥20pp share change | ridge modal everywhere; first-year 85.6% → last-year 97.2% (11.6pp), JJA 92.3% vs DJF 94.6% | FAIL |

Overall RMSE ppb: ridge 5.97, persistence 6.65, trailing-7 7.28,
trailing-30 7.49, climatology 7.73, seasonal-365 10.46.
Wins/833 blocks: ridge 777, trailing-7 26, persistence 20, climatology 6,
trailing-30 4, seasonal-365 0.

## Interpretation
Drift/seasonality is real (tau 0.66, rankings move below the top), but the
top strategy never flips: a simple online ridge learned from cold start is
the champion in 93% of blocks and oracle strategy-switching buys 0.23%.
RSI policy evolution tax cannot be repaid from that headroom — same closure
pattern as EMG (pooled recalibration 91% wins, 1.46pp headroom).
Reopen only with a formulation where ridge-class frozen policy is structurally
weak (e.g. extreme-event/exceedance classification with rare positives,
sensor-placement decisions, or multi-pollutant Pareto) — new preregistration,
not threshold moving on this result.

Files: code/g0_g2_killcheck.py, results/g0_g2_summary.json,
results/g2_blocks.csv, results/ozone_g0_g2_figure.png. Data in data/ (32 MB,
public domain, not redistributed here).
