# Selection complete — handoff to backtesting

## Decision
Carry exactly two families into the market-data development stage: simple ORB and late-session momentum. Four configurations per family, eight new trials maximum. This selects hypotheses to test; no profitable strategy has been established or bought. Stop if none qualify. No market-data CSV or post-June-26 prices were read in this step.

## Frozen candidate list
| ID | Opening range / signal | Target / entry time |
|---|---|---|
| ORB-15-1R | 09:30–09:45 completed range | 1R target |
| ORB-15-2R | 09:30–09:45 completed range | 2R target |
| ORB-30-1R | 09:30–10:00 completed range | 1R target |
| ORB-30-2R | 09:30–10:00 completed range | 2R target |
| LATE-60-0 | Prior RTH close to 10:00 signal; threshold 0 daily-vol units | 60 minutes before scheduled close |
| LATE-60-0.25 | Same signal; threshold 0.25 daily-vol units | 60 minutes before scheduled close |
| LATE-30-0 | Same signal; threshold 0 daily-vol units | 30 minutes before scheduled close |
| LATE-30-0.25 | Same signal; threshold 0.25 daily-vol units | 30 minutes before scheduled close |

All times America/New_York. ORB: first completed minute close outside the completed range, following-bar open before 11:00, stop at opposite range boundary. The first signal consumes that day's opportunity even if its planned next-open entry is invalid. Late momentum: signal includes overnight return; volatility uses only 21 prior daily closes (20 log returns, sample SD). Stop distance is the completed 09:30–10:00 range; no profit target. Both families: symmetric directions, at most one trade/session/candidate, no compounding/side-selection/re-entry/trailing rules, exit five minutes before the scheduled cash close. Normal late entries are 15:00/15:30, exit 15:55; on a 13:00 close, entries 12:00/12:30 and exit 12:55.

These are deliberately new baseline rules, not reconstructions of the three old ORB variants or verbatim academic strategies. They are frozen for the upcoming round, not retrospectively justified by profitable synthetic results. Stop losses are planned risk, not guaranteed maximum loss. Same-bar stop/target conflicts are pessimistically stop-first; stop gaps fill at worse open; target gaps receive no favorable improvement. Required missing/invalid candles are flagged rather than silently imputed. The mechanical harness is not a production execution simulator.

## Research accounting and holdout
At least four local historical trials: three ORBs and one FHM. Planning count twelve = four old plus eight new. No fresh reset. Unknown author-level/published searches are not measured by this count. If more local variants are discovered, increase the count rather than changing the record to fit the budget.

All user-reviewed history through 2026-06-26 remains development/validation. The user confirms no testing after that date; reserve 2026-06-27 onward and leave it unopened now. The attached data note says June 25 whereas the reported backtest exposure ends June 26: retain June 26 conservatively as the boundary without asserting which prices exist in the CSV. Calendar dates do not prove a sufficient number of observations/trades; the short reserve can be inconclusive. Do not infer it has enough power for modest Sharpe just because it is called a holdout.

## Selection gates and fixed validation defaults
- Net DAILY Sharpe at common fixed reference risk; include zero-trade eligible sessions and verify expectancy/trade count. No guess about annual trades or leverage.
- DSR >= 0.95, PBO <= 0.30, familywise null p <= 0.05, and at least 4/5 positive CPCV selection paths are provisional development gates. These are policy thresholds, not independent probabilities to multiply. Path distribution matters, not only its sign count. The two momentum families may be highly correlated.
- Coarse robustness: at least 3/4 configurations within a family positive base-cost net expectancy. A 2x2 grid does NOT establish a smooth plateau; reject economically isolated success. A chosen survivor must retain positive net expectancy at 2x costs; report 3x stress without adapting rules to it. This additional stress gate is an explicitly proposed conservative policy, not a universal literature threshold.
- Among a qualifying family's configurations that individually clear all gates, choose the highest development net daily Sharpe, provided it is not an isolated peak. Ties at 0.01 annual-Sharpe display precision follow the listed candidate order. No holdout ranking. No portfolio fitting in this round.
- Walk-forward: rolling 24 calendar months training / next 6 months validation, step 6 months; first validation January–June 2023; final partial validation through June 26, 2026. These folds reuse historically exposed data; do not describe them as a new untouched test.
- CSCV: ten consecutive blocks, 252 directed five/five partitions. CPCV: six groups, two test groups per split, fifteen splits, five dependent paths. Purge actual overlap; choose a horizon-justified embargo. No silent dropped weak years or folds.
- Null: 10,000 synchronized block-resampling rounds of centered daily candidate P&L, five-session default block and twenty-session sensitivity. Preserve cross-candidate dependence and audit temporal dependence. This does not guarantee adequate block length in every market. Exact implementation must be frozen before computing performance.
- Final independent mean-return check: freeze one candidate before opening reserve; require positive base and 2x net expectancy and a positive one-sided 95% block-bootstrap lower bound on mean net daily P&L before declaring this check passed. If too short/wide, report inconclusive; do not relax the standard or adapt and re-test the same holdout. The lower-bound check does not prove regime robustness or funded-account survival.

## Honest unresolved inputs for the next stage
1. Data and execution audit: quote basis, timestamp convention/DST, actual coverage, calendars, gaps/duplicates, bid/ask availability, executable spread/slippage/commission assumptions, margin and feasible sizing. Broker UTC+3 from a note is not a verified historical mapping. No fabricated cost baseline. Freeze cost and execution conventions before any performance run.
2. The old trials' return series are unavailable. Raw count twelve does NOT supply their cross-trial Sharpe variance or independent-trial count. Real DSR is incomplete without recovery or a clearly labeled, defensible sensitivity treatment; do not print a supposedly exact history-adjusted DSR. Likewise a bootstrap over only eight new candidates does not reconstruct the full historical search. This is not a reason to reset history to eight.
3. Verify applicability of every item in backtest-guide.md. Trade-order shuffles alone do not preserve dependent regimes; use appropriate block/residual tests, delay/skip/perturbation tests, year/regime breakdowns and uncertainty. Diagnostics used to change the strategy count as research variants. Full prop-rule simulations remain deferred until survivors.

These are prerequisites for trustworthy backtesting, not unanswered choices needed to finish candidate selection. No further strategy families or research-budget expansion is authorized by this handoff.

## Completed sandbox evidence
- Earlier calibration: 260,000 synthetic evaluation scenarios plus 120,000 independent reference scenarios; 18 implementation checks. Strict joint gates were conservative and had low power for annual-Sharpe-1 planted edges in short samples. No change to thresholds to force passage.
- Historical-count sensitivity: one million shared synthetic null score vectors comparing four/twelve/sixteen trials; 11 exact/Monte-Carlo consistency checks. This is an idealized known-variance independent-normal-score demonstration, not the actual historical DSR.
- Final mechanical suite: 60 assertions passed across all eight configurations, including next-bar entries, target distances, mirrored directions, price-unit scaling, early close timing, zero/missing/invalid data handling, no retry, adverse gaps, stop-first ambiguity, past-only history, future-candle perturbations, daily reset, DST, and signed P&L/cost arithmetic. No real-price source is imported by the suite.

Run: `python mechanical_checks.py` (requires numpy and pandas). The frozen specification's SHA256 is in spec.sha256. Historical simulations' code/evidence are included in the package; they are not rerun merely to enlarge the round count. The test harness validates the specified rule mechanics, not economic profitability, correct real-broker fills, or the production holiday calendar. Genuine execution/data problems can still appear in the next audit.

## Primary sources
- Nasdaq cash hours and early closes: https://www.nasdaq.com/stock-market-trading-hours-for-nasdaq
- ORB motivation and time/regime limitations: https://www.sciencedirect.com/science/article/abs/pii/S1544612312000438 (crude oil, different ORB definition, not direct US100 evidence).
- Late-session momentum: https://www.sciencedirect.com/science/article/abs/pii/S0304405X18301351 (mainly SPY/other ETFs, not proof for a CFD).
- DSR and missing-history inputs: https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
- PBO/CSCV: https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf

## Bottom line
Selection is finished: eight frozen candidates, a finite budget and explicit rejection rules. Edge verification is not finished because market-data backtesting has intentionally not begun. Do the data-and-cost audit next, then development backtesting. Leave the reserved test sealed until a final candidate is frozen.
