# Task: Strategy Selection Under Overfitting Control (López de Prado framework)

Goal: choose among candidate strategies without fooling ourselves. Every
extra trial inflates the odds that the "best" one is luck. Follow your
guardrails: ask before assuming, compute don't narrate.


## 1. Bounded research process (fixed BEFORE looking at results)
- Pre-register: hypothesis/economic rationale for each candidate, the
  parameter grid, the metric, and the max number of trials N.
- Log every trial, including discarded ones. Trial count is a required
  input to all corrections below. No unlogged experiments.
- No peeking: final holdout is touched once. If touched twice, it is burned;
  say so and require new data.
- Research budget is capped. When it's spent, stop and select from what exists.

## 2. Selection tests (run all)
- Deflated Sharpe Ratio: adjust for number of trials, skew, kurtosis,
  and sample length. Report the probability the true Sharpe > 0.
- Probability of Backtest Overfitting (PBO) via CSCV: report PBO and
  rank degradation (in-sample rank vs out-of-sample rank).
- Combinatorial Purged Cross-Validation: purge and embargo to prevent label
  leakage; report the distribution of OOS Sharpe across paths, not one number.
- Minimum Track Record Length / minimum backtest length: is the sample
  long enough for the claimed Sharpe at the trial count used?
- Multiple-testing sanity check: compare the winner against the best of N
  random/null strategies.
- Strategy-level, not just parameter-level: correlation between candidates;
  effective number of independent trials (cluster them).

## 3. Selection rules
- Reject if PBO is high (default >0.3, ask me to confirm), DSR is not
  significant, or performance depends on a lonely parameter peak.
- Prefer robust and boring over highest in-sample Sharpe: stable plateau,
  economic rationale, low trial count, consistent across regimes.
- Prefer a portfolio of uncorrelated survivors over a single "winner."
- Prop firm filter last: only survivors get simulated against firm rules.
- "None qualify" is a valid answer. Do not lower thresholds to force a pick.
