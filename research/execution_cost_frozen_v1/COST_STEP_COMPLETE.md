# Execution-cost step complete — provisional research model v1

This addendum freezes execution assumptions without changing the eight strategy candidates, research budget or statistical thresholds. No market backtest, candidate scoring, or new holdout-price download was performed.

## Frozen scenarios
- Commission: $0/lot for indices, based on the user's report that FundedNext confirms this.
- Base: 1.80 index-point spread plus 1.00 adverse point at entry and 1.00 at exit. Reference round-trip friction: 3.80 points.
- 2x stress: 3.60 spread plus 2.00 per fill = 7.60 points.
- 3x stress: 5.40 spread plus 3.00 per fill = 11.40 points.
- Additional cautious-normal spread overlay: 2.10 spread plus 1.00 per fill = 4.10 points. This uses the reported three-day sample p99 as an illustrative spread sensitivity, not a population tail bound.

The 1-point adverse-fill allowance is a conservative provisional POLICY, rounded above the four-observation mean absolute quote deviation of 0.8725 points. It is not an estimate of unbiased signed adverse slippage and is not a worst-case cap. Four observations and three days do not identify execution tails, regime shifts, fill-size impact, slippage distribution or a precise p99 confidence interval.

## No double charging
The supplied journal documents a short sell at 29312.53 and cover at 29321.63. Its actual fill-to-fill price change is -9.10 points, already reflecting spread and realized fill prices. At the supplied $10/full-point/1.00-lot specification and 0.01 lot, that is -$0.91 before any separately charged fee/swap. The three reported point changes sum arithmetically to +3.72; if all three are actual fill differences, spread/fill deviations are embedded, not an additional deduction. A point sum is not a dollar portfolio result unless exposure sizes are also accounted for. No claim of strategy edge is drawn from manual execution tests.

A sell above a synchronized bid can be favorable; a buy below synchronized ask can be favorable. The supplied deviations cannot be averaged as a common signed adverse measure without side, reference-quote basis and synchronized timestamps. Intervening price motion can contribute to the observed deviation. The journal alone supplies no contemporaneous reference quote.

For synthetic BID-series backtests, long entry pays ask plus adverse entry slip and exits bid minus adverse exit slip. Short entry sells bid minus adverse entry slip and exits ask plus adverse exit slip. Under the frozen constant-spread scenarios this subtracts ONE full spread plus two fill allowances from a bid-to-bid round-trip reference. Do not subtract two full spreads or mix this with midpoint accounting. Short stop triggers are evaluated on ask, not bid. A constant scenario spread is only a modeling approximation and cannot recreate true intrabar ask extrema or widening.

## Latency
The shown order durations average 301.524 ms. The user reports 258.8 ms across the broader sample; the remaining individual records were not provided, so this broader average is recorded, not independently verified. No contradiction is implied by a two-order subset having a different mean.

Minute candles cannot locate fills 0.26 seconds after a signal. Record latency as diagnostic; do not fabricate a millisecond-resolved fill or extra latency cash fee. A separate one-full-minute entry-delay robustness check is a coarse adverse stress, not a conversion of measured milliseconds into one minute. The adverse-fill allowance may already encompass quote motion during delay; avoid presenting separately stacked latency/slippage charges as independent calibrated components.

## Sandbox verification
22 checks passed, including 10,000 randomized long/short/size/price cases per scenario, for 30,000 synthetic scenario fill calculations. Independent actual-side fill arithmetic reconciled with the total-friction identity, and increasing stress never improved the same-path result. Also verified: deviation mean, point/dollar conversion, journal P&L, no double spread and ask-side short stops. These are implementation tests, not estimates of market profitability or execution probability. Code, numeric evidence, seed and configuration hash are included.

## Holdout quarantine
October 22, 2026 is now an execution-calibration date with disclosed price levels. Exclude it, and ALL dates used for spread/execution calibration, from untouched final-test observations. The other spread-sampling dates were not supplied; record them before holdout finalization rather than assuming dates. This does not require more samples to wrap up the current provisional cost step. All remaining reserved post-June-26 market data stay unopened. Do not describe the entire post-June-26 period as completely unseen after these disclosures.

## Ready for the next stage—with honest limits
Proceed next to exposed-development backtesting under these frozen PROVISIONAL execution scenarios, the calendar-screened historical file, and the eight-candidate budget. This authorization is not a claim that costs are fully calibrated or that development results can justify account purchase. Larger-size fills, live versus demo, opening/news/closing volatility, source/broker quote differences, gaps and OHLC chronology remain uncertainties. Stops do not cap gap losses; proposed cost stresses do not cap total losses. Keep the original robustness/holdout gates, and label net results by their assumed cost scenario.

Later, collect more time-synchronized quote/fill records across different sessions and sizes to validate or revise the model in a NEW explicitly logged research round, not retrospectively rescue a failed strategy. Do not change model v1 in place after seeing backtest results. The missing old-strategy return series still limit exact history-adjusted DSR independently of this cost work.

No new strategy-selection research is required now. No additional execution samples are required to finish this provisional step.

Reproduce: Python with numpy, then `python verify_cost_model.py`. Check configuration integrity with `sha256sum -c execution_cost_v1.sha256`.
