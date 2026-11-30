# Phase 3.8 — Reliable-Firm Pivot ($50 one-shot, US100 on MT5)

<aside>
🧭

**The locked decision.** Apex isn't available in Nepal and MNQ isn't on the reliable CFD firms — but Phase 3.6's OOS test was already run on USATECH (= US100 CFD), so the strategy is *already* validated on the instrument you'll actually trade. Your $50/one-shot constraint kills FTMO ($155) and kills any subscription model (Topstep $49/mo). The right answer is **FundedNext Stellar Lite $5K @ $32**, on **US100 CFD**, via **MT5**, with **The5ers Hyper Growth $5K @ $39** as the conservative-track-record backup. The bot logic from Phase 3.6 ports over with three config changes and zero strategy hunting.

</aside>

## ✅ Do this first (this week)

- [ ]  Install **MetaTrader 5** (free, desktop + mobile) and create a FundedNext demo to learn the order ticket UI.
- [ ]  Pull **5+ years of US100 1-min data** from Dukascopy, RTH-filtered (09:30–16:00 ET).
- [ ]  Re-run the Phase 3.6 backtest on that longer US100 window — **this is Gate 1, free.**
- [ ]  Run the Monte-Carlo eval-pass simulator (Gate 3) with FundedNext's exact rules.
- [ ]  **Only after gates 1–3 pass:** buy the FundedNext Stellar Lite $5K Challenge ($32).

## The decision, locked

| Choice | Decision | Why (1 line) |
| --- | --- | --- |
| Firm | **FundedNext Stellar Lite** | $32 entry, refundable on payout, balance-based DD (not trailing), Nepal accepted, EAs allowed. |
| Account | **$5K Stellar Lite** | Cheapest reliable account anywhere. 8% then 4% target, 4% daily / 8% overall DD, *balance-based*. |
| Instrument | **US100 (NAS100 / USTEC)** | NASDAQ-100 CFD — same underlying as MNQ. Phase 3.6 OOS already cleared it at Sharpe 1.43. |
| Platform | **MetaTrader 5** | Universal (works on every reliable firm). Free. Mobile + desktop. Server-side OCO native. |
| Execution | **Semi-auto OCO bracket** | Same architecture as Phase 3.6: bot computes, you tap-send on phone, walk away. |
| Strategy | **First-Hour Momentum (unchanged)** | 10:30 ET signal, 40-pt stop, 2R target, flat 15:55 — same validated edge. |
| Sizing | **0.3 lot US100 (Safe)** | Keeps a 40-pt loss at ~$12, well inside the $200 daily DD. Validate before locking. |
| Backup firm | **The5ers Hyper Growth $5K @ $39** | If FundedNext rules tighten or you fail validation, switch — older firm, no news restriction. |

## Why not the other firms — explicitly

You asked me to consider Funding Pips, Topstep, etc. Here's why each lost to FundedNext Stellar Lite *for your specific $50-one-shot constraint*:

| Firm | Cheapest fit | Why it lost |
| --- | --- | --- |
| **FTMO** | $155 for $10K | Cheapest plan is 3× your budget. Refund is great *if* you pass, but a single fail wipes out the budget 3×. |
| **Topstep** | ~$49/mo for $50K Combine | Subscription. If month 1 fails, month 2 = another $49 you don't have. *But:* offers real MNQ — keep as a future option once you're funded elsewhere.[[1]](https://help.topstep.com/en/articles/8284116-am-i-eligible-to-trade-with-topstep) |
| **Funding Pips** | ~$25 for $5K Zero | Cheapest, but recent execution & support complaints (slippage during normal hours, copy-paste denials).[[2]](https://www.reddit.com/r/Forex/comments/1od65gd/my_honest_experience_with_fundingpips_please_read/) Too much execution risk for a one-shot. |
| **The5ers Hyper Growth** | $39 for $5K | **Closest competitor.** Older firm (2016), no news restriction, 1-step. Loses on: no fee refund + $7 more. Use as backup if FundedNext rules change.[[3]](https://help.the5ers.com/how-does-the-hyper-growth-program-work/) |
| **FundedNext Stellar Lite** | **$32 for $5K** | Winner. Refundable on payout (effectively $0 if successful), balance-based DD, Nepal accepted, EAs allowed.[[4]](https://help.fundednext.com/en/articles/9428098-when-do-i-get-the-refundable-fee-in-the-stellar-lite-fundednext-account-at-fundednext-cfd) |

## FundedNext Stellar Lite — the exact rules you'll trade against

| Rule | $5K Stellar Lite | What it means for the bot |
| --- | --- | --- |
| Phase 1 target | +8% = **+$400** | ~10–14 winning trades at 0.3 lot, given +0.17 avg R |
| Phase 2 target | +4% = **+$200** | Half-target second phase — easier, same edge |
| Max daily DD | **4% = $200** | Hard daily lockout at $150 cumulative loss |
| Max overall DD | **8% = $400** | Balance-based, **does NOT trail up** — fixed floor, huge advantage |
| Min trading days | 5 each phase | Can be fulfilled easily |
| Time limit | Unlimited | You have all the time in the world |
| EAs / bots | Allowed | Semi-auto and full-auto both legal |
| News trading | Allowed in challenge, restricted on funded | Use `news_blackout_dates` only after funding |
| Weekend hold | allowed in both eval and funded | You're not flat by 15:55 ET |
| Profit split | 80% (90% after scale-up) | $400 phase-1 profit → $320 to you on the *funded* version of those trades |
| Fee refund | $32 returned with 3rd payout cycle | Effective cost = $0 if you make it to payout #3 |

<aside>
⚠️

**Verify these numbers on FundedNext's official challenge page before paying.** Prop firms tweak rules frequently. The numbers above were correct as of mid-2026 from FundedNext's docs, but I'm not infallible and they change. **Screenshot the rules page on the day you buy** so you have a record of what you agreed to.

</aside>

## What changes in the bot vs Phase 3.6 (small)

Three config edits — that's it. The signal, validation, and guardrails are unchanged.

```python
# Phase 3.6 -> Phase 3.8 config diff in first_hour_momentum_bot.py
@dataclasses.dataclass
class Config:
    # --- instrument (CHANGED for FundedNext / MT5 / US100 CFD) -------------
    product: str = "US100"        # was "MNQ"
    point_value: float = 1.0       # was 2.0   -- VERIFY on FundedNext's MT5
                                   # symbol spec; on most MT5 brokers US100
                                   # = $1/pt per 1 standard lot. If yours is
                                   # $10/pt set this to 10.0 instead.
    tick_size: float = 0.1         # was 0.25

    # --- risk dial (CHANGED for $5K / 4% daily DD) -------------------------
    # 40-pt stop * 1.0 $/pt * 0.3 lot = $12 risk/trade  (0.24% of $5K).
    # 40-pt stop * 1.0 $/pt * 0.5 lot = $20 risk/trade  (0.4% of $5K).
    risk_mode: str = "safe"        # default to safe on a $5K account
    balanced_contracts: int = 5    # 0.5 lot expressed as 5 micro-lots
    safe_contracts: int = 3        # 0.3 lot expressed as 3 micro-lots
    max_contracts: int = 5         # hard cap (= 0.5 lot)

    # --- daily-loss lockout in $ (NEW field, hard floor below FN's $200) ---
    daily_loss_cap_usd: float = 150.0   # bot refuses new trades after -$150
```

**That's the whole port.** The signal, the OCO bracket logic, the guardrails, the state file, the Telegram alerts — all unchanged. The reason this is so clean: you wrote it generically in Phase 3.6.

## What's still TODO before paying $32 — the 4 gates

<aside>
🚦

**Do not pay the $32 until all four gates pass.** Each gate burns $0; they exist precisely so the $32 is spent only when the math says it's *much* better than a coin flip.

</aside>

### Gate 0 — Free FundedNext demo (this week, $0)

1. Sign up for a free FundedNext demo account (no card required).
2. Place 5 manual trades in MT5 to learn the order ticket: market entry + SL + TP as a single bracket. Confirm the SL/TP stay live even if you close the platform.
3. **Pass criterion:** you can place a clean OCO bracket from your phone in under 60 seconds.

### Gate 1 — Re-validate on long US100 history ($0)

Phase 3.6's USATECH OOS was Jan–Jun 2026 (small window). With Dukascopy you can now pull 2021–2026.

```python
# pseudocode for the re-validation
import pandas as pd
from backtester_phase36 import run_first_hour_momentum   # already exists

df = pd.read_csv("us100_1m_2021_2026_rth.csv")            # Dukascopy export
results = run_first_hour_momentum(
    df,
    stop_points=40, target_r=2.0,
    point_value=1.0, lot=0.3,
    flat_time="15:55",
)
print(results.summary())
# expected: Sharpe ~1.3-1.5, every year positive, profit factor > 1.15
```

**Pass criteria (ALL must hold):**

- Sharpe (annualized daily) ≥ 1.2
- Every calendar year 2021–2025 net positive after costs
- Max drawdown at 0.3 lot ≤ $250 (i.e. ≤ 5% of $5K — leaves a margin under the 8% overall cap)
- Profit factor ≥ 1.15
- Random-signal control on the same period is materially worse (negative or near-zero)

### Gate 2 — Walk-forward (no leakage) ($0)

Run 5-fold walk-forward with a 30-day embargo on the same dataset. The strategy is fixed-parameter (no fitting), so this is mostly a stability check, not a selection step.

- **Pass:** OOS Sharpe ≥ 1.0 in ≥ 4 of 5 folds, no fold catastrophic.

### Gate 3 — Monte-Carlo eval-pass simulation ($0)

Use `competition_engine.py::competition_mc` (already written in Phase 3.7) with FundedNext's exact rules plugged in:

```python
from competition_engine import competition_mc, bootstrap_ci
import numpy as np

# OOS R-multiples from Gate 1
oos_R = np.array(results.trade_R_list)

# FundedNext Stellar Lite Phase 1: +8% target, $200 daily DD, $400 overall DD
# At 0.3 lot, one trade = 0.4% of account. Target = 8% / 0.4% = 20 R needed.
T      = 0.08     # +8% phase-1 target
H      = 60       # ~3 months of weekday trading, one trade/day
dd_cap = 0.08     # 8% overall DD
fixed  = 0.004    # 0.4% per trade (0.3 lot fixed-fractional)

p_pass = competition_mc(
    oos_R, T=T, H=H, fixed_f=fixed, dd_floor=dd_cap, n=20000,
)
mean, lo, hi = bootstrap_ci(oos_R, T, H, f_star=None, dd_floor=dd_cap, reps=200)
print(f"P(pass phase 1) = {p_pass:.2f}   90% CI [{lo:.2f}, {hi:.2f}]")

# null check
null = competition_mc(np.random.permutation(oos_R), T, H, fixed_f=fixed, dd_floor=dd_cap)
print(f"P(pass | null)  = {null:.2f}")
```

**Pass criterion:** `lo` (the 5th-percentile bootstrap CI bound) **≥ 0.55** AND clearly above the null. If the lower CI is below 0.5, the math is saying "better than coin flip but not by enough to bet your $32 on one shot."

<aside>
💡

**Why 0.55 and not 0.9?** Because the *real* number that matters isn't P(pass phase 1) — it's P(pass phase 1) × P(pass phase 2) × E[lifetime payouts on funded]. A 55% phase-1 pass with a refundable fee and unlimited time still has positive EV. A 90% threshold would be unrealistic — no honest backtest of any strategy produces that on out-of-sample data.

</aside>

## Sizing math — locked

**Why 0.3 lot is the right starting size:**

- US100 typical contract: 1 standard lot = $1 per index point (verify on FundedNext spec).
- 40-pt stop × $1/pt × 0.3 lot = **$12 risk per trade** (0.24% of $5K).
- $200 daily DD lets you take ~16 max-stop losses before lockout (you won't — you trade once a day).
- $400 overall DD lets you take ~33 max-stop losses across the whole challenge.
- At ~40% win rate, expected losing streak over 60 trades ≈ 6–8 consecutive losses. That's $72–$96, well inside the daily cap and far inside the overall cap.
- 8% target = $400. At avg R of +0.17 and $12 risk, expected return per trade = +$2.04. Over 60 trades = +$122 expected. Median outcome won't pass phase 1 in 60 trades, but the *distribution* has enough mass above $400 to make P(pass) positive — *this is exactly what Gate 3 measures.* If the distribution doesn't, you size up to 0.5 lot in phase 2 *only* after phase 1 cleared.

<aside>
⚠️

**The point-value number is the one thing you must verify directly with FundedNext.** Some MT5 brokers spec US100 as $1/pt per lot; some as $10/pt; some as $5/pt. Open the FundedNext demo, right-click the US100 symbol → *Specification*, and read the **Contract size** and **Tick value** fields. Plug the real number into `point_value` before running Gate 1. Getting this wrong is the single biggest "misinterpret a rule" risk in this whole plan.

</aside>

## Rule-misinterpretation defense — your specific fear, addressed

1. **Encode every rule in the bot, not in your head.** Hard caps for: daily $-loss, total $-loss, contract size, one-trade-per-day, news-blackout. If the bot literally cannot send a rule-breaking order, you cannot fail by misreading.
2. **Write your own one-page rule summary before paying.** Copy FundedNext's rules page, paste it into me, and I'll extract every numeric threshold + edge case into a checklist your bot can encode. We'll do this together as Phase 3.8a.
3. **Email FundedNext support these exact questions and save the reply:**
    - "Is the 8%/4% drawdown calculated on equity (open + closed) or on closing balance only?"
    - "What's the contract specification (contract size, point value, tick size) for US100 on your MT5 server?"
    - "Are EAs allowed for the entire Stellar Lite Challenge AND on the funded account?"
    - "Confirm fee refund eligibility for residents of Nepal receiving payouts via bank wire."
4. **Screenshot the rules page on the day of purchase.** This is your evidence if a rule "changes" mid-challenge.
5. **Run the bot in FundedNext demo for 10 sessions before going live.** If anything trips unexpectedly, you debug on $0.

## Operating notes (your specific worries, answered)

### "Bank wire to Nepal"

FundedNext supports bank wire as a payout method, but international wires to Nepal banks can take 3–7 business days and incur both sender and receiver fees. **Two practical notes:**

- Confirm your Nepal bank accepts inbound USD wires *before* the challenge (some require a foreign-currency account or a remittance partner).
- **Crypto (USDT-TRC20) is the standard fallback** every Nepali prop trader uses — faster, cheaper, no banking-side rejection risk. You don't have to use it, but have a wallet ready as backup. This is a separate "after first payout" problem; don't let it block the start.

### "What if I miss-interpret a rule and get beaten by the system?"

The defense is layered (above) but the honest worst case is: *you'll lose $32 and learn what the rule actually meant.* That's a $32 tuition fee on a real-money education, not a catastrophic loss. The reason we're picking the cheapest reliable firm is precisely so that *if* you misread something, the lesson costs $32, not $155 (FTMO) or $49+$49+$49 (Topstep subscription compounding).

### "What if I look stupid for relying on an AI?"

A few honest things:

- **I am not infallible.** I can mis-remember a fee. I can read a rule page that's been updated. I can do math that's almost right but off by a factor. This is why every gate above is *executable* — the bot, the backtest, the Monte-Carlo all produce numbers *you* read and check. The decision rests on *those* numbers, not on my conviction.
- **The thing I'm most likely to be wrong about** is a contract spec or fee that the firm has quietly changed. That's why you screenshot the rules page on the day you pay and email support for written confirmation of the trickiest items.
- **What you can't blame me for:** market regime shift mid-challenge. That's a strategy/risk problem, not an information problem, and it's why we have the daily-loss cap and the small starting size. If the edge degrades, the bot can't lose more than ~$150/day even at worst.
- **The decision is yours, the framework is mine.** That's the honest split. You won't look stupid for running an explicit, auditable validation gauntlet before risking $32. You *would* look stupid for skipping it because the model sounded confident.

## The 7-day plan

- [ ]  **Day 1:** Install MT5. Create a FundedNext demo account. Practice the OCO bracket UI on the demo until it's muscle memory. *(Gate 0)*
- [ ]  **Day 2:** Pull Dukascopy US100 1-min data, 2021–2026, RTH-filtered. Save as `us100_1m_2021_2026_rth.csv`.
- [ ]  **Day 3:** Run the Phase 3.6 backtester on that file. Check the 5 pass-criteria. *(Gate 1)*
- [ ]  **Day 4:** Walk-forward + Monte-Carlo eval-pass simulation. Read the bootstrap CI. *(Gates 2 & 3)*
- [ ]  **Day 5:** Email FundedNext support the 4 verification questions. Wait for written replies.
- [ ]  **Day 6:** If all gates passed AND support replies are clean → buy the Stellar Lite $5K Challenge ($32). Connect the bot's MT5 alert to your phone.
- [ ]  **Day 7+:** Forward-test for 5 sessions on the live challenge account at 0.3 lot, one trade per day. Log every fill against the backtest.

## Parking lot (do not touch until phase 1 cleared)

- Phase 4: full MT5 EA auto-sender (`first_hour_momentum.mq5`) — you can stay semi-auto through phase 1; convert to auto only after first payout, when you have data on real fills.
- Scaling: FundedNext Stellar Lite has a scale-up plan; The5ers Hyper Growth doubles every 10%. Pick after you have one funded account paying out.
- The Topstep MNQ path: revisit once you have a non-MNQ funded account paying. Real MNQ is still the cleaner instrument for this strategy if you can afford the subscription.
- The Phase 3.7 competition engine is *not dead* — it's a parallel free-EV stream you can run alongside this once Phase 3.8 is funded. Don't run it now; it will distract.

<aside>
🎯

**The one thing to internalize:** the $32 is not a bet on the strategy — the *gates* are the bet on the strategy, and they cost $0. The $32 only gets spent once the gates have already returned a *number* (P(pass) lower-CI ≥ 0.55) that justifies it. That's what "survival kind, compound slowly" looks like in practice.

</aside>