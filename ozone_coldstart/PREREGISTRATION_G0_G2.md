# EPA AQS ozone cold-start arena — G0–G2 kill-check preregistration
Date: 2026-12-21. Status: preregistered before download/analysis. Nothing published.
Scope: kill-checks only. No RSI/hybrid pilot in this stage. Stop at first failure.

## Arena hypothesis (ChatGPT cold-start primary arena, operationalised)
A new ozone forecasting domain starts with no domain-specific champion. Sequential
daily decisions over a long horizon, with seasonal/regime shift, may change which
search/forecast strategy is best — the precondition for evolution+RSI to earn its
tax over a frozen-from-scratch policy. This stage tests only whether that
precondition exists in real EPA AQS ozone data.

## Data (fixed before download)
- EPA AirData pre-generated daily summary, parameter 44201 (ozone),
  years 2018–2024 inclusive, files daily_44201_YYYY.zip from
  https://aqs.epa.gov/aqsweb/airdata/download_files.html
- Target: daily maximum 8-hour ozone concentration. In daily summary files this
  is the row with Sample Duration = "8-HR RUN AVG BEGIN HOUR" and
  Pollutant Standard = "Ozone 8-hour 2015" if present; otherwise the 8-hour
  duration row. Units must be Parts per million; convert to ppb (×1000).
  Event Type must contain "Events Included" or be the standard row; if multiple
  rows per monitor-day remain, take POC=1, then median — rule fixed here.
- Domain = State Name. Monitor = State-County-Site-POC.
- Licence: EPA/US federal data; verify EPA terms/public-domain status from EPA
  source during G0 and record URL + wording. If licence/terms cannot be
  verified as reusable with attribution, G0 FAILS.

## G0 — data, licence, domains, horizon (stop if fail)
PASS requires ALL:
1. All 7 yearly files download, unzip, parse; SHA256 recorded.
2. Licence/terms verified from EPA source (recorded verbatim summary + URL).
3. ≥12 domains (states) each with ≥5 monitors passing monitor filter below.
4. Monitor filter: ≥1,500 observed target days in 2018–2024 and ≥70% coverage
   of days in its first-to-last observed span.
5. Horizon: ≥12 domains each spanning ≥2,000 calendar days with ≥1,500
   domain-days having ≥3 monitors reporting (domain daily median series).
6. Target sanity: median ppb in [10,80], 99th percentile <250 ppb, negative
   values <0.1% (dropped and counted).

## G1 — leakage / construction audit (stop if fail)
PASS requires ALL:
1. Domain series = daily median across monitors in state (no monitor selection
   using future performance; filter in G0 uses coverage only, disclosed).
2. Every strategy feature at day t uses only target values with date < t
   (lags, trailing means, expanding climatology from past years only).
   No same-day pollutants, weather, AQI, or neighbouring-domain same-day data.
3. Chronological evaluation only: cold-start burn-in = first 365 domain-days
   (strategies may learn from them sequentially; no future), evaluation =
   remaining days. No random splits.
4. Duplicate monitor-day rows after dedup rule = 0; date parsing failures = 0;
   domains in G2 identical to G0 qualifying set (no post-hoc domain dropping;
   domains failing G2 block completeness are reported, not silently removed —
   if >25% of qualifying domains lack ≥8 complete season-blocks, G1 FAILS).
5. Code assertion: max feature date < prediction date for every prediction.

## G2 — strategy-ranking crossover (the decisive gate)
Portfolio of 6 fixed strategies, all cold-start (no pretrained/external data),
predicting domain daily-median ozone (ppb) one day ahead:
 S1 persistence: y(t-1)
 S2 trailing-7 mean
 S3 trailing-30 mean (mean reversion)
 S4 seasonal-naive: y(t-365) if available else trailing-30
 S5 expanding day-of-year climatology (past years only, ±15-day window;
    fallback trailing-30 until ≥1 past year)
 S6 online ridge on lags [1,2,3,7,14,30] + sin/cos day-of-year, expanding
    training window refit monthly, features standardised on past only,
    lambda=10 fixed. No tuning.
Blocks: domain × season-year (DJF/MAM/JJA/SON × year) in evaluation period,
block complete if ≥60 predicted days. Metric per block: RMSE ppb.
PASS requires ALL:
1. ≥12 domains and ≥8 complete blocks per domain (median).
2. ≥2 strategies each win (lowest block RMSE) ≥20% of all blocks.
3. Oracle headroom: block-oracle RMSE (best strategy per block, reporting only)
   ≥3% relative below best single fixed strategy overall
   (1 − oracle/fixed_best ≥ 0.03).
4. Ranking instability: mean pairwise Kendall tau of strategy rankings between
   blocks < 0.80.
5. Crossover not one-domain artefact: the two most-winning strategies each win
   blocks in ≥4 distinct domains.
6. Phase crossover: winner share differs between first evaluation year and last
   evaluation year OR between summer (JJA) and winter (DJF) such that the
   modal winner differs, OR modal winner share changes by ≥20 percentage points.
FAIL any → arena killed for RSI pilot; report negative. No threshold moving,
no strategy adding/removing after seeing results, no domain redefinition.

## Reporting
Report + figure regardless of outcome, exact gate table, hashes, licence,
coverage, leakage assertions, per-strategy RMSE, win shares, tau, headroom.
Nothing published; no GitHub push without Apon approval.

## Amendment 1 (2026-12-21, after G0 file inspection, before G2 analysis)
Actual Event Type values are blank / "Included" / "Excluded" (not "None" /
"Events Included"). Keep blank + Included, drop Excluded duplicates. No gate,
strategy, domain, or threshold changed.
