# Strategy-selection calibration — synthetic only

Run date: 2026-10-19. The market-data CSV was not opened or backtested.

## Reproduce
Use Python 3 with numpy and pandas:
`OPENBLAS_NUM_THREADS=1 python run.py`

`preregistration.json` was saved before execution. `run.py` generates all artificial returns from the declared seed, computes every statistic and chart input, and checks independent brute-force calculations. The compressed round-level CSVs contain the evidence behind the aggregate results. Null-reference `.npy` files use separate seed streams. Different planted-edge cases share underlying noise deliberately; do not treat them as independent experiments.

## What one round means
One researcher observes 12 synthetic candidate return series over T daily observations, then picks the largest sample Sharpe. Core cases have 250, 500 or 1,000 days; normal or variance-standardized t5 factor shocks; independent candidates or three clusters of four with population within-cluster correlation 0.8. Daily volatility is 1%; all true means are zero, or four candidates have planted annual Sharpe 1.0 (daily mean = 0.01/sqrt(252)). Returns represent hypothetical already-net returns; no real transaction-cost model has been verified.

Each of 24 core cases has 10,000 rounds. Two additional 10,000-round diagnostics at T=500 use (a) only one planted SR1 candidate and (b) zero-mean AR(1) coefficient 0.3 evaluated deliberately against an iid null reference. A separate 120,000 null-reference rounds estimate maxima for the 12 combinations of length, noise and cross-candidate correlation. The 260,000 evaluation rounds and 120,000 reference rounds are artificial research scenarios, not real backtests or trades.

## Statistics and gates
- All inference uses NON-ANNUALIZED mean/sample-SD Sharpe. Reporting multiplies by sqrt(252). Sample length counts daily rows, not trades. Do not apply iid scaling to real dependent observations without correction.
- PSR0 = Phi(SR sqrt(T-1) / sqrt(v)), with v = 1 - skew*SR + (Pearson_kurtosis-1)*SR^2/4. Kurtosis is Pearson (normal=3), not excess. Central-moment skew/kurtosis estimates are used; these are noisy for t5 samples.
- DSR = Phi((SR-SRstar) sqrt(T-1) / sqrt(v)). SRstar = SD(all 12 sample Sharpes) * a_N, where a_N = (1-EulerGamma)*PhiInv(1-1/N) + EulerGamma*PhiInv(1-1/(N*e)). Raw N=12 is used. This is the original plug-in approximation, not an exact familywise p-value or a Bayesian posterior. Correlation diagnostics do NOT authorize reducing the gate's trial count.
- CSCV splits 10 consecutive equal blocks into every possible five/five partition: 252 directed splits including complements. Each split chooses the IS winner and measures its OOS rank. Ascending rank 1 is worst and 12 best; ties receive average rank. PBO is the fraction with rank/(N+1) <= 0.5. Thus IS rank is always 12, not an independently varying result. Splits are dependent. Gate: PBO <= 0.30, a chosen policy, not a universal standard. In the main iid null, expected OOS rank is 6.5 and expected PBO 0.5.
- CPCV uses 6 consecutive groups, all 15 choices of 2 test groups, and 5 paths. Each group occurs once in every path; all 30 test-group occurrences are used once overall. In each split, choose the candidate using training rows only. Each group's successive test occurrences fill successive paths deterministically. Paths share observations/models, so 50,000 pooled path scores per case are NOT 50,000 independent future histories.
- Main labels use half-open daily intervals [t,t+1), so no label overlaps exist between daily train/test rows. Training additionally excludes five days after each test-label interval. An independent unit test also uses genuinely overlapping five-day event intervals and verifies zero overlaps after purge plus embargo. The five-day embargo is illustrative, not a universal rule; real purging must use actual feature/label/horizon information.
- Null sanity check: empirical p=(1+# reference maxima >= winner SR)/(10001). Reference draws have the same T/noise/cross-candidate correlation but independent seeds. Gate: p <= 0.05. AR(1) diagnostic intentionally violates temporal matching. A real-market implementation must preserve dependence, cross-candidate correlation and the full research pipeline, e.g. a suitable block-resampling null; this synthetic reference must NOT be reused as real-market significance.
- Full statistical gate = DSR >= 0.95 AND PBO <= 0.30 AND null p <= 0.05 AND at least 4/5 CPCV path Sharpes > 0. These correlated gates do not confer a guaranteed 5% overall error in unknown markets. Economic rationale, real parameter-neighborhood stability, credible costs and untouched holdout remain separate mandatory checks.
- Rates include Wilson 95% intervals for Monte Carlo sampling error across independent rounds within a case. They do not measure uncertainty about real markets. Both outcomes and failures are retained.

## Minimum sample lengths: different questions, not one magic number
With s=claimed annual Sharpe/sqrt(252), z=PhiInv(.95), normal iid returns, v=1+s^2/2:
- PSR0 minimum = ceil(1+z^2*v/s^2): single preselected strategy, no search correction.
- Expected-null-maximum crossing = ceil(1+(a_N/s)^2): only beats the EXPECTED best null, not its 95th percentile and not DSR95.
- Trial-adjusted DSR95 approximation = ceil(1+((a_N+z*sqrt(v))/s)^2), assuming known null Sharpe SD about 1/sqrt(T-1). This is not the observed cross-trial-SD estimator used in simulated gates, nor an 80%-power requirement.
- FWER5 critical-signal length = ceil(1+(PhiInv(.95^(1/N))/s)^2): independent-normal approximation at which the expected signal meets a 5%-familywise max threshold; NOT 95% power or DSR.
For each simulated winner, fixed-benchmark MinTRL = 1+z^2*v/(observed_SR-SRstar)^2 if observed_SR>SRstar, otherwise infinity. This is conditional on the current estimated benchmark; don't extrapolate it as a guaranteed sufficient future sample size.

## Proposed next research round (not a claim of edge)
Keep US100/Dukascopy provisionally, subject to data/broker mapping verification. Prefer two distinct mechanisms rather than reviving ORB and first-hour momentum after seeing their failures:
1. Late-session continuation: the opening half-hour signal (measured from prior close) forecasts late-session return; original research is mainly SPY/other ETFs, not proof for US100 CFDs. Source: https://www.sciencedirect.com/science/article/abs/pii/S0304405X18301351
2. Opening-gap reversal: fade potential opening overreaction after the initial price-discovery period. Direct old S&P futures research finds reversals, but transaction costs sharply reduce their significance; this is a lower-priority conditional hypothesis, not an endorsed profitable strategy. Source: https://www.sciencedirect.com/science/article/pii/S0378426604000949

Propose at most six predefined configurations per family, for 12 NEW trials. Exact entries, exits, stops, cost assumptions, normalized trigger grids, timestamp/DST mapping, and data-split boundaries must be agreed and frozen before any real-data result. A sensible grid varies at most two economically meaningful knobs, not dozens of indicators. Symmetric long/short rules are one strategy; inspecting each side and then deciding to trade one side is another selection decision and must be counted. Do not make up a third family to exhaust the budget. Portfolios built after inspecting survivor performance count as additional research variants if their returns are evaluated or optimized; any portfolio requires its own reserved validation.

The 12-new-trial budget is NOT a fresh lifetime trial count. Prior ORB/first-hour-momentum experiments that informed decisions on reused data must be included or conservatively bounded; do not call previously inspected 2026 data an untouched holdout. If genuinely new unseen data are unavailable, say so. Holdout is evaluated once after a frozen decision; any adaptive reuse burns it under the user's guide. Stop when budget is exhausted; none qualify is acceptable. No prop-firm rule modeling, account purchase or claim of profitability is part of this exercise.

## Primary methodology sources
- DSR: https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
- PBO/CSCV: https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf
- Minimum backtest length discussion: https://www.ams.org/journals/notices/201405/rnoti-p458.pdf
- CPCV documented interface referencing AFML ch. 12: https://github.com/hudson-and-thames/mlfinlab/blob/master/mlfinlab/cross_validation/combinatorial.py (public bodies are stubs; our implementation was independently written and numerically tested, not claimed to reproduce hidden code).

## What can still go wrong
The synthetic generator is not a market; planted stationary mean shifts aren't economic mechanisms. One AR1 stress does not exhaust dependence, volatility clustering, skew, structural breaks or regime decay. Correlations/clusters vary over time. Original published evidence can be stale, publication-selected or non-transferable. No real spreads, fees, slippage, latency, execution/bar ambiguity, survivorship, broker pricing or prop constraints have been validated. Passing a statistical gate does not establish profitable execution, and rejection in short samples can be a false negative. Real label timestamps and past-only feature construction must be audited separately. No Monte Carlo exercise can repair a previously inspected holdout.
