# Pre-backtest audit — historical data ready after calendar screening; costs still blocked

No strategy returns, Sharpe ratios, entries, winners or prop-firm pass probabilities were calculated. No post-June-26 prices were opened or downloaded. The four external price-reference downloads are historical dates within previously exposed development history.

## Data findings
- Supplied file: 552,092 rows, five fields (timestamp/open/high/low/close), January 4, 2021 09:30 through June 25, 2026 16:00. Timestamp is unique, parsed, monotonic and represented as New York local wall time. All prices are finite and positive, no nulls, no structurally impossible OHLC rows.
- Each of 1,412 file dates contains exactly 391 opening-labeled bars, 09:30 through 16:00 inclusive. A 09:30–16:00 cash-session interval requires 390 one-minute OPEN-labeled bars, not 391. The 16:00 bar includes time after the scheduled close.
- Common US cash-session calendar screening retains 534,450 bars across 1,375 cash sessions. Ten sessions close early. There are zero missing expected cash minutes and zero absent expected cash sessions within the file's first/last dates under the chosen calendar.
- Exclude 14,467 rows on 37 cash-closed dates, 1,810 rows at/after early closes, and 1,365 regular-day 16:00 opening bars: 17,642 exclusions in total. These are not necessarily erroneous CFD quotes; they are outside the frozen cash-session hypothesis. On early-close days the excluded count includes the 13:00 opening bar.
- Independent arithmetic: 1,375 x 390 - 10 x 180 = 534,450. Exclusions: 37 x 391 + 10 x 181 + 1,365 = 17,642. Retained + excluded equals original rows. Retained OHLC prices exactly equal original prices; no price repair, interpolation or signal tuning was performed. Original file is preserved.
- There are 283 flat OHLC bars within retained sessions. Flat quotes can be legitimate and were not removed automatically. Seventeen within-session one-minute close changes exceeding 1% are flagged for review, not deleted or labeled bad ticks. Structural validity does not rule out erroneous source quotes, broker mismatch or artificially carried-forward prints.

## Provenance and timestamp checks
The pasted extraction scripts contain START = 960+30, which is 990 minutes = 16:30, NOT 09:30. END=1660 is not 16:00 either. Correct ordinary cash bounds are 9*60+30 and 16*60; with opening-labeled candles use < scheduled close, not <=. The actual CSV is 09:30–16:00 and therefore was not produced literally by that erroneous pasted mask. Do not run that paste to rebuild data.

To avoid guessing the file's timezone/quote basis, audit.py downloaded BID_candles_min_1.bi5 from Dukascopy's USATECHIDXUSD historical archive on 2024-03-08, 2024-03-11, 2025-01-06 and 2025-07-07. After UTC-to-America/New_York conversion and integer-price scale 1,000, all 1,564 compared CSV candles matched all four OHLC fields exactly (maximum absolute error 0). These spot checks corroborate bid pricing, opening-minute timestamps and winter/summer/DST alignment; they do not prove every historical observation is error-free or guarantee FundedNext quotes match Dukascopy.

The original command is usatechidxusd, the USA 100 Technical Index; do not substitute a superficially similar instrument code or CME NQ contract. The user used an unpinned @latest downloader; exact original version/build lineage is unknown. Source hashes and reference archive URLs are recorded in evidence.json.

Calendar software is exchange_calendars 4.13.2, XNYS common US cash-session schedule. Nasdaq official cash hours and the special January 9, 2025 closure were checked. This is a cash-session research calendar, not FundedNext CFD trading availability. Any genuine venue-calendar discrepancy must be resolved before performance tests, not silently optimized away.

For the late-momentum signal, the prior scheduled cash close is the close of the final completed pre-close minute (normally the 15:59 opening bar), not the close of the after-hours 16:00 opening bar. Early-close sessions use their actual scheduled close. No additional candidate was introduced by enforcing the already frozen cash-session convention.

## Executable-cost math
Supplied static MT5 specification: tick size 0.01, tick value $0.10 per 1.00 lot, contract size 10. These agree: $0.10/0.01 = $10 per full index point per 1.00 lot. At 0.01 lot, a full point is $0.10; a 20-point price stop therefore risks $2 BEFORE spread, slippage, fees and gaps. This validates arithmetic against the supplied values, not current live broker terms. CME NQ/other futures point values must not be substituted for a CFD.

Eight named execution identities passed, including 10,000 randomized side/size/spread/slippage cases. The random cases are implementation property tests, NOT a calibrated market-execution distribution. They check signed P&L, adverse fills, size conversion and no accidental double spread charge. Ten independent final data-reconciliation checks also passed.

For a BID-price reference path with entry bid bE and exit bid bX:
- Long actual gross points = bX - (bE + entry spread), before slippage. Relative to bid-to-bid reference this charges the ENTRY spread once.
- Short actual gross points = bE - (bX + exit spread), before slippage. Relative to bid-to-bid reference this charges the EXIT spread once.
- Adverse entry and exit slippage are additional, each once. A mid-price reference instead needs half the entry spread plus half the exit spread. Do not mix these conventions or charge two full spreads against a bid-to-bid gross reference.
- A short stop is triggered on ASK, not BID. If bid high is 100 and spread 2, ask can touch a stop at 101 even when the bid chart never does. Subtracting a cost from bid-only P&L does not fix that trigger error. Ask history or a frozen, transparently estimated spread path is required for executable-side modeling.
- Gaps can exceed planned stop risk. Lot rounding and fees must enter the risk budget; illustrative rounding examples in evidence.json omit costs deliberately and are not selected live risk levels.

## What the internet verified—and did not
- FundedNext lists NDX100 as a CFD instrument and provides account-model commission/leverage documentation. The loaded general-rules page did not explicitly establish Stellar Lite index commission numerically; do not import the Instant account's zero-index-fee statement into Lite by assumption.
- FundedNext's spread Help page directs readers to live platform observations rather than supplying an evidence-based NDX100 spread distribution. A headline "from 0.0 pips" is not a usable historical cost baseline.
- The supplied CSV has BID OHLC only: no ask quotes, spread, volume, fill latency or slippage. It cannot establish FundedNext-specific costs. A four-day source match also cannot establish a multi-year broker spread or basis relationship.
- Consequently base/2x/3x costs cannot honestly be called calibrated yet. No zero-cost baseline was assumed. The 1/2/4-point friction examples in evidence.json are explicitly illustrations of cost/stop sensitivity, not measured spreads.

## One practical input needed before cost-aware backtesting
Please provide a current FundedNext NDX100 Symbol Specification/commission screenshot and SPREAD-ONLY observations (timestamp plus spread in index points) covering the opening/early session and the late-entry/exit window from a demo account. Several sessions are preferable to one screenshot; no login credentials or account identifiers are needed. No underlying bid/ask price levels are needed for this initial cost calibration, which avoids unnecessarily exposing reserved-period price paths. If a standard export includes prices, derive a spread-only version first rather than sending holdout price histories.

Slippage cannot be calibrated from spread alone. It must be supported by execution evidence or explicitly approved as an unverified conservative sensitivity assumption before performance tests. A demo quote sample does not prove real-fill quality or the spread distribution in 2021–2026. Source-broker mismatch, holiday liquidity, opening/news spikes and regime changes must be stressed, not hidden.

If this evidence cannot be obtained, ask the user to approve explicitly labeled provisional friction scenarios; do not silently present them as realistic net performance. This unresolved input is why the cost-ready backtest gate is still closed.

## Next stage, without expanding research
Candidate families and eight-new-trial cap remain unchanged. Use the derived calendar-screened file after the above limitations are accepted and the cost model is frozen. Start with data/cost and executable-side validation, then development backtests and the predeclared selection checks. No macro/news filter was added: doing so would expand the frozen search. FRED/ALFRED and official release calendars are useful only if a later predeclared test needs them; Forex Factory impact labels are not point-in-time economic-release data. Prop-firm optimization remains deferred.

The post-2026-06-26 holdout remains reserved. Do not fetch it until one final strategy and its acceptance rules are frozen. The old trials' missing returns still limit exact history-adjusted DSR; the raw count alone does not supply missing trial variance/correlation.

## Package and reproduction
- audit.py: audit, reference checks and execution arithmetic.
- evidence.json: reconciled metrics, hashes, reference checks and limitations.
- usa100_cash_audit_candidate.csv: derived cash-session minute data (not a profitable-strategy result).
- session_audit.csv, row_disposition_by_year.csv: complete calendar disposition.
- large_minute_changes_review_not_removed.csv: the seventeen flagged but retained observations.
- profile.txt: generic source profile (date-text warning resolved by explicit timestamp parsing).
- historical_reference/: four exposed-history BID archive files.

Dependencies: Python, numpy, pandas, exchange_calendars==4.13.2. audit.py expects the original supplied file at /data/raw/prebacktest/usa100_clean.csv and writes outputs under its own folder. Place the original there or change SOURCE/RAW paths. The original 32MB CSV is not duplicated in this package; compare its SHA256 to evidence.json. The generic data profiler belongs to the agent environment and is not required to reproduce audit.py. Original prices and the frozen strategy specification have not been changed.

## Sources
- https://www.nasdaq.com/stock-market-trading-hours-for-nasdaq
- https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2025-1
- https://www.dukascopy-node.app/instrument/usatechidxusd
- https://www.dukascopy.com/trading-tools/api/documentation/quotes
- https://fundednext.com/general-rules/cfds/symbols-and-conditions
- https://help.fundednext.com/en/articles/8224118-what-is-the-spread-of-the-trading-account
- Exact historical archive URLs are in evidence.json, all dated before the reserved period.
