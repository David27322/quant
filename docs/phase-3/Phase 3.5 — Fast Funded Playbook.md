# Phase 3.5 — Fast Funded Playbook

<aside>
🧭

**The one rule that kills the FOMO:** A prop eval is a *survival* test, not a strategy contest. A boring edge sized tiny **passes**; a beautiful backtest that squeezes for max return **breaches the drawdown and fails**. Every decision below serves survival first. Money comes from *passing reliably and stacking accounts* later — not from aggression now.

</aside>

## ✅ Do this first (this week)

- [ ]  Buy **one Apex 50K EOD-trailing evaluation** with a 90%-off coupon (target spend: under $50).
- [ ]  Connect **Tradovate** (free, mobile + desktop) to the eval account.
- [ ]  Trade **MES or MNQ micros only**, **1 contract**, **one trade per day**, target a tiny daily gain.
- [ ]  Place trades as **server-side OCO brackets** (entry + stop + target all live on the broker) so a laptop/Wi-Fi crash can't hurt you.
- [ ]  Build a small profit **buffer** before doing anything clever.

## The decision, locked (stop re-evaluating these)

| Choice | Decision | Why (1 line) |
| --- | --- | --- |
| Firm | **Apex Trader Funding** | Cheapest with coupons; up to 20 accounts = your future compounding engine. |
| Account | **50K, EOD trailing** | EOD drawdown only recalculates at close → far more intraday room than Intraday-trail. Safest for hands-off brackets. |
| Instrument | **MES → MNQ micros** | 1/10 size = granular risk control. The only way the drawdown math works. |
| Execution | **Once-a-day OCO bracket** | Crash-resistant + ~2 min/day + college-compatible. |
| Automation | **Semi-auto to start** | Bot computes levels, you tap-send on mobile. Rule-safe everywhere; upgrade to full-auto later. |
| Strategy v1 | **First-Hour Momentum** (10:30 signal · 40pt stop · 2R) | OOS-validated edge (Sharpe 1.42, positive every year). Replaces ORB — survives *and* sustains. |

## Why Phase 3 ORB is *parked*, not deleted

Your Step 6 analysis was correct and honestly excellent. The blocker was never "ORB is bad" — it's that a **44–64% backtest drawdown cannot fit a prop firm's ~$1,500–2,500 trailing limit.** That wall hits *any* squeeze-for-return strategy, so chasing the next book/paper/reel lands you at the same wall. The fix isn't a new edge — it's **shrinking risk until survival is trivial.** Keep the Phase 3 code; you'll reuse the engine.

## 🔬 Real-data verdict — ORB is confirmed dead for this goal

Rebuilt the backtester in pandas (real commissions + slippage) and ran candidate A on the **full 3-year NQ history (Dec 2022 – Dec 2025, 764 RTH days)** with a strict **out-of-sample split** (trained on older 70%, validated on the unseen newest 30%) plus a historical walk-forward eval simulator.

| Test | Result |
| --- | --- |
| Original range-width stop | Survivable risk can't even enter; risk big enough to hit target → max DD **$4.3k–6k**, breaches the $2.5k limit. |
| Fixed-stop redesign (best in-sample) | **37% pass in-sample → 15% out-of-sample**; OOS breach **67%**. That gap is overfitting, caught live. |
| Across every size tested | **Breach% > Pass%** everywhere — squeezing for target raises blow-up faster than passing. |
| OOS net after costs | Negative to breakeven — **no edge**. |

<aside>
⚰️

**Conclusion:** Candidate A has no durable edge after realistic costs. You *could* pass occasionally on pure variance — but a no-edge strategy can't *keep* funded money, so a variance-pass just gets handed back. **Stop polishing ORB.** Further optimization only manufactures more overfit. Your Step 6 instinct was right, now proven on out-of-sample data.

</aside>

## ✅ The edge that DID survive — First-Hour Momentum

After killing ORB, I let the *data* choose the edge instead of forcing one: explored where return actually lives (in-sample only), found a single tradeable signal, and tested it **once** on untouched 2025.

**The signal — one trade/day, fully intraday, prop-legal:**

- At **10:30 ET**, measure the first hour: direction = sign(price@10:30 − 9:30 open).
- **Enter that direction on the next bar** — long if the first hour was up, short if down.
- **40-point stop, 2R target (80 pts)**, otherwise flat at **15:55**. Never held overnight.

<aside>
🧪

**Why it's a real edge, not a bull-market fluke — every control passed:**

</aside>

| Control | Result |
| --- | --- |
| Out-of-sample 2025 | +$9,306, **Sharpe 1.42**, positive |
| Always-long in 2025 | −$3,698 — the signal beats simple direction bias |
| Shorts in 2025 | +$5,653 (bigger than longs) → **not** bull-beta |
| Random signal | −$4,051 → the signal itself is real |
| Every year 2023–25 | Positive (+$4.1k / +$12.9k / +$8.5k) |
| No look-ahead (enter next bar) | Holds — Sharpe 1.42 |

**The risk dial (Apex 50K: +$3,000 target / $2,500 trailing):**

| Setting | Size | OOS pass | OOS breach | Use when |
| --- | --- | --- | --- | --- |
| **Safe** | 3 micros (~$250 risk) | ~11% | ~0% | Survive first; slower to fund |
| **Balanced** | 4 micros (~$350 risk) | ~30% | ~20% | ~3 evals to fund (~$66 total) |

<aside>
⚠️

**Honest caveats:** one instrument, 3 years; ~40% win rate means you must hold discipline through losing streaks; momentum can go flat for months; full-size drawdown runs ~$4–5k, so micro-sizing is mandatory. On the *funded* account, watch Apex's 30% consistency rule (one big trend day can dominate profits). The thing that matters: unlike ORB, this is **positive expectancy** — it can *pass* the eval **and** *sustain* a funded account.

</aside>

## 🛡️ The crash-resistant architecture (this is the clever part)

<aside>
⚙️

Place **native broker-side bracket orders** (OCO): a stop-entry, a protective stop-loss, and a limit target — all sitting on Tradovate/Rithmic servers, **not** babysat by your bot. Once submitted, if your laptop dies, Wi-Fi drops, or you're in a lecture, the **stop and target still execute on the exchange.** No VPS needed, no always-on machine, no rule violation.

</aside>

Your existing `ORB_Unified` already does this (full-size stop + limit target bracket). The daily flow becomes:

1. At **10:30 ET** the bot reads the first-hour direction and computes the exact entry/stop/target prices.
2. You glance at your phone, tap to **send the bracket** (semi-auto = rule-safe everywhere).
3. Walk away. The broker handles the rest, win or lose. One decision per day.

Later (Phase 4) you swap step 2 for a fully-automated sender on an automation-friendly firm — same architecture, zero rewrite.

## 📏 The eval-survival risk rules (non-negotiable)

- **Micros only, 1 contract** until you have a buffer. Boring on purpose.
- **One trade per day.** No revenge, no "making it back."
- **Risk a tiny fixed dollar per trade** (≈ $50–100 on a 50K, i.e. a fraction of a percent).
- **Build a buffer first.** On Apex EOD, the drawdown trails *up* with your closing balance and **never moves down** — so a steadily growing cushion permanently widens your safety margin. Get ~$500–1,000 ahead before you even think about adding size.
- **Hard daily stop:** after one loss, you're done for the day. The bot should refuse to send a second bracket.

## 💸 Getting funded for under $50

1. Check current Apex coupons (they run **up to 90% off** evals very frequently — codes like `SAVENOW`, `STAR`, `MATCH` rotate). The 50K monthly drops to roughly $15–30.
2. The eval is a **monthly subscription** until you pass — so under $50 covers your first month with room to spare.
3. ⚠️ **Budget reality:** passing triggers a one-time **activation fee (~$99 for EOD)** to turn on the funded account. Plan for that *after* you pass, not now.
4. A failed eval = ~$50 reset (or just buy a fresh discounted eval). Cheap to retry — which is the whole point.

## 🗓️ Your 7-day plan

- [ ]  **Day 1:** Buy the Apex 50K EOD eval with a coupon. Connect Tradovate. Confirm current profit target + min trading days at checkout.
- [ ]  **Day 2:** Code the **First-Hour Momentum** bot (at 10:30 ET pick direction from the first hour; bracket = entry next bar, 40pt stop, 2R target, flat 15:55) and a **fixed $-risk micro sizer** + **one-trade-per-day** + **daily-loss lockout**.
- [ ]  **Day 3:** Add a tiny script that prints the day's bracket levels to your phone (Telegram/Discord webhook or TradingView alert).
- [ ]  **Days 4–N:** Trade it live on the eval, 1 micro, one trade/day. Log every fill.
- [ ]  **Ongoing:** Hit the profit target without breaching → activate funded → repeat the *exact same discipline* on the funded account to first earn back your costs.

## 🚫 What to ignore now (your anti-FOMO list)

You are explicitly **allowed to stop consuming** all of this until you're funded:

- New strategies, indicators, books, papers, reels, "holy grail" setups.
- Higher Sharpe, new parameter grids, walk-forward refinements on ORB.
- Multiple firms, account-size optimization, VPS/colo, latency.
- ML models, regime detection, the multi-agent dream.

<aside>
💡

If a new idea tempts you, ask one question: *"Does this help me survive the next 10 trading days at 1 micro?"* If no → it goes in a parking-lot note, not your brain.

</aside>

## 🔭 Later: the multi-layer agent (Phase 4 — do NOT start yet)

Once you have **one funded account paying out**, the automation dream becomes cheap and obvious:

- Same bracket architecture, but a fully-automated sender on an **automation-friendly firm** (Tradeify, Bulenox, TradeDay) where bots + VPS are explicitly allowed.
- A **risk layer** (daily-loss governor, buffer-aware sizing) wrapping every strategy.
- **Account-stacking** across Apex's 20 accounts = your real compounding/diversification engine — built on *real* trade data, not backtests.

But none of that exists until Step 1 above is done. **First dollar of real payout = permission to build Phase 4.**