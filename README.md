# Quant Journey

**From my first SMA crossover to the statistics that told me to stop — the complete archive of a retail quant research project.**

I spent two years trying to build something tradeable with a $50 budget, a prop-firm challenge, and more persistence than sense. This repository is the full record of that attempt: the strategy code, the backtests, the data audits, the frozen specifications, and the evidence packs that document the failures as carefully as the work.

Nothing here is a trading recommendation. Every number in these folders is a historical model output under assumed costs, not a realized account return. Start with this README for the story and the map; go to the two detailed archives in [`Quant-Journey/`](Quant-Journey/) when you need the evidence behind it.

---

## The story

### Phase 1 — First steps (EUR/USD, daily bars)

I came to this from discretionary trading and technical analysis, so I began with the simplest thing that can be called a strategy: a 10/50 SMA crossover on five years of EUR/USD daily data from `yfinance`. I wrote the backtest logic myself, computed the metrics, made the charts. It returned **+6.87%** against **−8.50%** for buy-and-hold. For about an hour, I thought I had an edge.

Then I broke it on purpose. Switching the averages to 5/20 produced 39 trades and **−0.74%**. Same data, one small parameter change, opposite result. That lesson — how easily results move with parameters — cost nothing and stayed with me through every later phase. I also split the history into an in-sample period (2020–2024) and a sealed out-of-sample period (2025–2026), and kept my hands off the OOS set.
<br> [Colab Notebook](https://colab.research.google.com/drive/1vzm7qqJX3rMFn7oty0vlECJIDaoAF9Mn)

### Phase 2 — RSI, and learning not to trust a green backtest

Phase 2 was an RSI mean-reversion strategy. Of the configurations I tried, a 7-period RSI with 25/75 thresholds looked best — but this time I didn't stop at the equity curve. I added a Monte Carlo permutation test, out-of-sample checks, a fixed-fractional sizing model, and an expanding-window walk-forward.

The conclusion was about the process, not the strategy: the whole approach still leaned on too many assumptions to justify real money. These first two phases were learning exercises, run alongside the theory — Ernest Chan's *Quantitative Trading* was the book that got me started.
<br> [Colab Notebook](https://colab.research.google.com/drive/1lY3Z6zXQYmADybnruVKrsUht-GcyoVfL)

### Phase 3 — Futures, ORB, and First-Hour Momentum

Phase 3 was a different scale of project (it eventually ran from 3.0 through 3.10). I installed Backtrader and obtained a Kaggle NQ (Nasdaq-100 E-mini) dataset — three years of cleaned one-minute data, about 1.05 million bars across 765 RTH sessions — and implemented three documented Opening Range Breakout variants. Each went through parameter sweeps of 50–200+ combinations, then bootstrap significance tests and a 70/30 walk-forward.

| Variant | Trades | Return | Drawdown | Verdict |
| --- | --- | --- | --- | --- |
| V1 — classic 30-min ORB | 763 | +92% | ~60–67% | untrustworthy |
| V4 — ATR-gated | 748 | +222% | ~60–67% | untrustworthy |
| V3 — VWAP-filtered | 5 | — | 385% | broken |

Raw profitability meant nothing next to those drawdowns, so ORB was parked.

The next candidate was First-Hour Momentum (FHM): at 10:30 New York time, trade in the direction of the first hour's move — 40-point stop, 80-point target, flat by 15:55, never overnight, one trade per day. I pulled 5.5 years of US100 one-minute data from Dukascopy, ran random-signal comparisons, year-by-year checks and sizing experiments, and deliberately left the parameters unoptimized.

The encouraging parts were real: every full year 2021–2025 was profitable, all five chronological folds were positive, and a clean reproduction of the baseline gave 1,412 trades and +136.19R at an assumed 1-point cost. The problems were just as real: the integrated robustness gate failed at a 3-point assumed cost (PF 1.07 against a 1.10 threshold), 2026 came in at −14.75R even at a 2-point assumption, and the whole edge rested on costs I had never actually measured.

I paused for a few months.

### Phase 4 — Auditing everything, including myself

The pause turned into the most educational phase of the project. I stopped asking whether the strategy backtested well and started asking whether I could trust any of the machinery underneath it.

- **Data.** 552,092 one-minute bars audited for session timings, holidays, shortened days and gaps; one audit alone covered 453 simulation cases and roughly 3.08 million simulated paths. Along the way I found and fixed a 10× contract-value mistake in my own sizing.
- **Execution.** I built the trading and logging code, audited order handling and restart safety, and compiled the revised bot with zero errors and zero warnings — at which point I discovered the free trial prohibited Expert Advisors entirely. The plan moved to manual execution. I examined over 2.2 million paired BID/ASK quotes to understand costs, with the constant caveat that quote data is not fill data. Clocks and timezone conventions needed their own investigation.
- **Costs.** Alternative exit assumptions did not destroy the historical edge, but the accounting was sobering: break-even was about 4.87 points per trade, and PF ≥ 1.10 survived only to roughly 2.37 points — exactly the range where real spreads and slippage live.
- **Prop-firm structure.** I worked through how challenge and funded rules could act as optimization variables — R:R, win rate and sizing differ between passing and staying funded — and explored reinvestment, scaling and diversification math.
- **Reality check.** I recorded a short series of manual forward trades. They performed badly.

By the end I had to say it plainly: very thin edge, negative 2026, unmeasured costs. **I dropped FHM.**

### Phase 5 — A disciplined restart, and twenty rejections

I started over with written guardrails: pre-registered configurations, frozen costs, pass/fail criteria fixed before any backtest, and no tweaking after results. At least 20 strategy trials followed — opening breakouts, late-session momentum, opening-gap reversals, turn-of-month effects.

The data got the same discipline: 5.5 years audited into 534,450 clean cash-session bars across 1,375 sessions, 17,642 out-of-session bars removed, holiday and early-close handling corrected. Then realistic transaction-cost modelling, 2× and 3× cost stress, thousands of reshuffled trading paths, delayed entries, missed-trade simulations, noisy prices, and per-year breakdowns.

**None qualified.** Every configuration died somewhere — negative base expectancy, costs eating the edge, failed family gates, or insufficient qualification evidence.

When almost everything gets rejected there are two possible explanations, and I couldn't tell them apart: the strategies are bad, or the testing process is too demanding. So I audited the process itself, running over a million synthetic test cases to check the selection mathematics rather than to manufacture profits. One setup detected genuinely planted edges in only **4.51% of simulated rounds** — a real warning that the filters might be rejecting true edges too.

Later I found a genuine arithmetic bug in the research code. The repair passed 443 regression checks, and replaying 38,472 saved order/scenario records changed 12 exit timings without materially changing any profitability result. The rejections stood.

### Phase 6 — The question that ended the project

A test that catches planted edges 4.51% of the time forces an uncomfortable question: was I testing bad strategies, or demanding a level of certainty that live markets and finite data cannot provide?

I engineered a synthetic meta-test across more than 1,354 sessions to measure the detection power of the selection process itself. Even a simplified selector caught sparse +0.10R net edges only **5.5%** of the time, and reached just **35.3%** with ten years of data.

That reframed the whole project. The bottleneck wasn't a shortage of ideas or sloppy code — it was sample length and the statistics of small edges. Under those conditions, running more trials isn't research; it's gambling with extra steps.

Before closing the direction, I checked the obvious escape routes. An EUR/USD feasibility screen showed no material advantage over the US100 market. The most promising Nasdaq candidate, replayed on fresh pre-2021 data, failed its pre-specified screen. One authorized USDJPY Tokyo-fix trial came back inconclusive. The remaining leads were parked for concrete reasons — costs, limited evidence, account rules, unreliable data.

The last idea was a weekly currency basket. This time I actually gathered the bulk of the historical data — and set it aside anyway: the tests had insufficient power to detect such a small edge, the basket was likely to land inconclusive, and its slow returns could never meet an 8% prop-firm target. For the first time in the project, the data wasn't the blocker; the mathematics was.

### Where it ended

**Status: intentionally stopped, evidence preserved.**

- No qualified, account-ready strategy was ever established. None of the tested configurations survived their frozen criteria.
- FHM remains parked rather than proven dead — thin edge, negative 2026, failed gate at 3-point costs.
- The binding constraint turned out to be statistical: detection power for small edges on this much data is far below what the gate stack demanded.
- The research budget stays untouched; the archive exists so any future decision starts from the record, not from memory.

How to read any number in this repo: "R" is return divided by a fixed reference risk, not compounded account P&L; Sharpe figures are annualized diagnostics computed on development data; cost assumptions are scenarios, not measured broker averages; and even a passing result would still have needed economics, execution feasibility and a genuinely untouched holdout before meaning anything.

The heavy detail lives in two files:

- [`Quant-Journey/Phase 3-4.md`](Quant-Journey/Phase%203-4.md) — the FHM master audit and evidence record.
- [`Quant-Journey/PHASE 5-6.md`](Quant-Journey/PHASE%205-6.md) — the continuation handoff: full trial accounting, frozen cost scenarios, unresolved issues.

---

## Repository layout

```
├── README.md                 This file — the story and the map
├── Quant-Journey/
│   ├── Phase 3-4.md          FHM master audit (evidence, gates, contradictions)
│   └── PHASE 5-6.md          Continuation handoff (trial accounting, costs, open issues)
├── docs/
│   ├── phase-3/              Phase 3.0–3.10 plan, playbooks and session handoffs
│   ├── governance/           Research rules: context, guardrails, backtest & selection guides, prop-firm rules/specs
│   └── data-provenance/      Data import & cleaning notes (Dukascopy US100)
├── backtesting/
│   ├── nq-orb/               Phase 3 ORB research (Backtrader): scripts + data_clean/ + raw NQ 1-min csv
│   ├── us100-fhm/            Phase 3.5–4 US100/FHM pipeline: raw year csvs, cleaned data, FHM backtest, gate validator, forward-test log
│   └── competition/          Discarded competition-trading experiment (kept for history)
└── research/
    ├── phase4_execution_audit/          FHM execution audit package (raw/ + analysis/)
    ├── phase4_prebacktest_data_audit/   Calendar/session data audit (534,450 bars, 1,375 sessions)
    ├── execution_cost_frozen_v1/        Frozen execution-cost model v1 (+ sha256, verifier)
    ├── selection_archive/               Frozen selection spec, mechanical checks, prior synthetic evidence
    ├── selection_research_pack/         Selection-power synthetic pack (code, preregistration, rounds data, chart)
    ├── phase5_handoff/                  Consolidated prop-trading research handoff (4 evidence ZIPs + manifest)
    └── exports/                         Notion-exported evidence: research log, charts, per-topic ZIP archives
```

## Running the code

- **NQ ORB pipeline** — run from `backtesting/nq-orb/`:
  `python step0_data_prep.py` (rebuilds `data_clean/` from `NQ_1min_2022_2025.csv`), then
  `python step4_baseline.py`, `python orb_v1_classic.py / orb_v3_vwap.py / orb_v4_atr.py`,
  `python orb_grid.py`. Requires `backtrader`, `pandas`. The scripts resolve `data_clean/`
  relative to their own location.
- **US100 FHM pipeline** — run from `backtesting/us100-fhm/` (scripts use working-directory paths):
  `python build_rth.py "ndx_*.csv" usa100_rth_only.csv` → `python rth_clean.py` (or `filter.py`) →
  `python fhm_backtest.py` → `python run_all_gates.py`. Requires `pandas`, `numpy`.
- **Audit packages** (`research/phase4_execution_audit/`, `phase4_prebacktest_data_audit/`)
  were built for a `/data`-rooted sandbox; their READMEs describe the expected layout.
- **Self-contained evidence packs** (`execution_cost_frozen_v1`, `selection_archive`,
  `selection_research_pack`, `phase5_handoff`) read and write only inside their own folder.

## Data notes and the holdout rule

- `backtesting/nq-orb/NQ_1min_2022_2025.csv` is the raw Kaggle NQ 1-min input (72 MB); `data_clean/` holds the Backtrader-ready feeds.
- `backtesting/us100-fhm/ndx_2021..2026.csv` are the raw Dukascopy US100 year files; `usa100_clean.csv` is the 552,092-row master (2021-01-04 → 2026-06-25, RTH, bid).
- History through 2026-06-26 is development data; post-June-26 prices are reserved. Before any new test, read `research/phase5_handoff/START_HERE.md` — especially the quarantine rules for October 2026 calibration dates.

## Integrity manifests

- `research/phase5_handoff/SHA256SUMS.txt` — 4 evidence ZIPs + handoff files (verified OK at reorganization).
- `research/execution_cost_frozen_v1/execution_cost_v1.sha256` — frozen cost model (verified OK).
- `research/selection_archive/spec.sha256` — frozen selection spec (verified OK).
- Per-package manifests also exist inside the ZIP archives; archive contents are unmodified.

## Reorganization provenance (old → new names)

| Before | After |
| --- | --- |
| root `phase3.md`, `handoff.md` | `docs/phase-3/Phase 3 — AI Strategy Factory.md`, `Phase 3.5 — Session Handoff.md` |
| `Quant-Journey/README.md` | merged into this README (story section) |
| `Export/` | `research/exports/` (grouped: charts, integrity, dukascopy-cleaning, pre2021-orb-replication, instrument-feasibility, usdjpy-tokyo-fix, fx-weekly-momentum) |
| `phase3_execution_audit/` | `research/phase4_execution_audit/` |
| `prebacktest_audit/` | `research/phase4_prebacktest_data_audit/` |
| `selection_specifications_and_synthetic_verification/` | `research/selection_archive/` |
| `prop_trading_complete_handoff/` | `research/phase5_handoff/` |
| `download/` | `backtesting/us100-fhm/` |
| root `orb_*.py`, `step0_data_prep.py`, `step4_baseline.py`, `NQ_1min_2022_2025.csv`, `data_clean/` | `backtesting/nq-orb/` |
| root `fhm_backtest.py`, `filter.py`, `trades.csv`, `live_FT.txt` | `backtesting/us100-fhm/` |
| `competition/` | `backtesting/competition/` |


*Working tree of [github.com/David27322/quant](https://github.com/David27322/quant). Historical research only — no trading advice, no live performance claims.*
