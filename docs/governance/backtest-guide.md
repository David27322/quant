## How to Backtest (run all that apply, skip none silently)
- Data integrity: gaps, duplicates, bad ticks, timezone/session errors,
  look-ahead and survivorship bias.
- Costs: realistic slippage, spread, commissions, latency; then 2x and 3x
  worse. Does the edge survive?
- Out-of-sample: strict train/validation/test split, plus walk-forward
  analysis. Test set touched ONCE.
- Parameter robustness: sweep parameters, map the surface. Reject
  "lonely peaks"; require a stable plateau.
- Monte Carlo: trade-order shuffling, bootstrap resampling, random trade
  skipping, randomized entry/exit delays.
- Noise and perturbation: add noise to prices, shift signals by 1-N bars,
  vary start dates.
- Regime splits: trending/ranging, high/low volatility, different years,
  news/event periods. Report where it fails.
- Statistical significance: confidence intervals on Sharpe, expectancy,
  win rate; multiple-testing correction (Deflated Sharpe / White's Reality
  Check / similar); sample size adequacy.
- Null comparison: compare against random-entry and buy-and-hold baselines.
- Tail risk: max drawdown distribution, longest losing streak, worst
  day/week, risk of ruin.
- Prop firm simulation: run the strategy through the firm's actual rules
  across thousands of simulated paths. Report pass probability, breach
  probability (and which rule breaches), expected time to pass, and payout
  survival.
- Rules: 
    No cherry-picking. 
    And, if results look too good, treat that as a bug and hunt for the leak..

> NOTE: I have data till june 25,2026. We might need to fetch further data.