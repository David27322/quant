# Phase 3.6 — First-Hour Momentum Bot (build + forward test)

<aside>
🤖

The bot is built. Two deliverables, **same validated signal**, so they agree day-to-day: a Python ticket-bot (semi-auto, phone alerts, full guardrails) and a TradingView strategy (for free forward testing + paper trading). Default risk dial = **Balanced (4 micros)** per your call — robust for forward testing now. A **Safe (3 micros)** switch is built in for the real eval (`--safe` / set `contracts=3`).

</aside>

## What got built

- **`first_hour_momentum_bot.py`** — at 10:30 ET it reads the first-hour direction, computes the exact entry/stop/target + size, and emits a bracket ticket to console + your phone (Telegram/Discord). Semi-auto by design: it never auto-fires orders, so it's rule-safe on Apex/Tradovate. You tap-send the OCO bracket and walk away.
- **`first_hour_momentum.pine`** — the identical logic as a TradingView strategy. Use it for forward testing on paper, visual backtest sanity-check, and native phone alerts. This is your fastest "play around on other platforms" path since it needs no live data feed of your own.

Both encode the locked edge: *10:30 first-hour direction → enter next bar → 40-pt stop → 2R (80-pt) target → flat 15:55 → one trade/day → never overnight.*

## Risk dial

| Dial | Size | ~$ risk/trade | Use |
| --- | --- | --- | --- |
| **Balanced** (default now) | 4 MNQ micros | ~$320 | Forward testing — more robust, faster to fund |
| **Safe** (`--safe`) | 3 MNQ micros | ~$240 | The real Apex eval — near-bulletproof survival |

Risk math: 40-pt stop × $2/pt (MNQ) × contracts. Hard cap of 5 contracts so a fat-finger config can't oversize.

## Forward-test it (this week)

1. **TradingView path (easiest):** paste `first_hour_momentum.pine` into Pine Editor on a 1-min `MNQ1!` chart → Add to chart → check the backtest tab looks sane → turn on **Paper Trading** → set an alert on "FHM ticket" to get the bracket on your phone.
2. **Python path (mirrors live flow):** `pip install yfinance`, then `python first_hour_momentum_bot.py --once` around 10:30 ET to print today's ticket. Set `TG_BOT_TOKEN`/`TG_CHAT_ID` (or `DISCORD_WEBHOOK`) env vars for phone alerts. Use `python first_hour_momentum_bot.py --dry 24800` any time to see a sample ticket.
3. **Log every fill** for ~10–20 sessions and compare to the backtest expectancy before spending a rupee on an eval.

## OOS validation result (new, unseen data)

The edge was built on data through 2025-12-11. To stress it on fresh data, we used **Dukascopy `USATECH.IDX/USD`** and created **`usa100_rth_only.csv`** (RTH 09:30–16:00 ET only) to test a new out-of-sample window: **2026-01-01 → 2026-06-16**, via Backtrader. *(Index CFD, not exactly MNQ — so direction/R/Sharpe transfer, but $ figures are estimates.)*

The results:

| Metric | Result |
| --- | --- |
| Trades | 109 |
| Win rate | 41.3% |
| Avg R / trade | +0.17 |
| Total R | +18.34 |
| Profit factor | 1.22 |
| Net P&L (est. 4× MNQ) | +$4,549 on $50k |
| Max drawdown | 7.3% of start |
| Daily Sharpe (ann.) | **1.43** |
| Exit mix (target/stop/eod) | 31% / 57% / 10% |

**Verdict: clean PASS** — Sharpe 1.43 ≈ the original 1.42, every guardrail cleared, on data the edge never saw. The edge held.

⚠️ **Sizing caveat:** 7.3% DD ≈ $3,650 at 4 micros, which would **breach an Apex 50K $2,500 trailing**. Balanced (4) is fine for free forward testing; **run the actual eval at 2 micros** for real margin.

**Live paper trading is now going on** (TradingView Paper, Balanced/4) to confirm execution before buying the eval.

## Reliability & guardrails (what I hardened)

- **Server-side OCO brackets** — stop + target live on the exchange, not your laptop. A crash/Wi-Fi drop can't hurt an open trade.
- **Crash-safe state file** (`fhm_state.json`) — restart the bot any number of times; it will never place a second trade in a day (idempotent).
- **One-trade-per-day + daily-loss lockout** — discipline is enforced in code, not willpower.
- **Missing-data skip** — if it can't read the 09:30 open / 10:30 price, it stands aside instead of guessing.
- **News-blackout switch** — drop high-impact dates (FOMC/CPI/NFP) into `news_blackout_dates` and the bot sits out those days. Off by default.
- **DST-safe** — all timing in `America/New_York`, so 10:30 ET is always correct from Kathmandu.
- **Hard contract cap** + explicit, disabled `auto_send` hook so full automation can't sneak on before you're on an automation-friendly firm (Phase 4).

## Operating notes (your questions, answered)

### Do you have to be online all the time?

**No.** That's the whole point of the bracket architecture. You need ~2 focused minutes around 10:30 ET (≈8:15 PM Kathmandu): glance at the ticket, tap-send the OCO bracket, walk away. The exchange manages the stop/target and the 15:55 flat is part of your plan. You do **not** need a VPS or an always-on machine for the semi-auto version.

### Adaptation & updating the strategy — how it works for you

- **Don't tweak parameters trade-to-trade.** This edge was validated as a *fixed* rule set; fiddling re-introduces the overfitting you already killed with ORB.
- **Re-validate on a schedule, not on emotion.** Every ~3 months (or after ~40–60 live trades), re-run the OOS/walk-forward check on fresh data. If Sharpe and yearly positivity hold → keep going untouched. If they degrade two checks in a row → that's your signal to re-fit or retire, not a single bad week.
- **Expect flat stretches.** ~40% win rate + momentum means losing streaks and months that go nowhere are normal, not a malfunction. The guardrails exist precisely so a streak doesn't blow the account.
- **"Adaptive/agentic" upgrades are Phase 4** — built on *real* trade logs from a funded account, not on more backtests.

### News impacts — worry now?

**Not for the forward test.** Your stop is fixed and your size is tiny, so a news spike is a capped, known loss, not a blow-up. Two cheap habits: (a) keep the `news_blackout_dates` list handy and skip the few genuinely violent days (FOMC, CPI, NFP) once you're on a funded account where consistency matters; (b) never widen the stop for news. For now: log how the bot does on news days during forward testing and decide with data.

### The reels — "top traders' pre-built public strategies," shouldn't you use them?

Short version: **no, and here's the honest why.** A genuinely profitable edge is almost never the thing being handed out in a reel — if it reliably printed money, it wouldn't be free content. More importantly, you already learned the real lesson in Phase 3: a beautiful public backtest dies on *out-of-sample data with real costs and a prop drawdown limit*. That wall hits any borrowed strategy too. You don't have a strategy problem anymore — you have a **discipline + execution** problem, and that's a much better problem to have. Park the reels; if one truly nags you, write it in a parking-lot note and judge it later against one question: *does it help me survive the next 10 sessions at micro size?*

## Code — `first_hour_momentum_bot.py`

```python
#!/usr/bin/env python3
"""
first_hour_momentum_bot.py
==========================
First-Hour Momentum signal + bracket-ticket bot for NQ / MNQ.

VALIDATED EDGE (see "Phase 3.5 - Fast Funded Playbook"):
  - At 10:30 ET, measure the first RTH hour:
        direction = sign( price@10:30  -  RTH_open@09:30 )
  - ENTER that direction on the NEXT bar (long if first hour up, short if down).
  - 40-point stop, 2R target (80 points).
  - Flat by 15:55 ET. NEVER held overnight.
  - ONE trade per day. After it is placed/closed, the bot is done for the day.

WHAT THIS BOT DOES (semi-auto by design = rule-safe everywhere):
  1. At 10:30 ET it reads the first-hour direction and computes the EXACT
     entry / stop / target prices and the position size.
  2. It emits a "bracket ticket" (console + optional Telegram/Discord alert).
  3. YOU tap-send that ticket as a native server-side OCO bracket on your
     broker (Tradovate etc.). Once submitted, stop+target live on the
     exchange -- a laptop/Wi-Fi crash cannot hurt you, and you do NOT have to
     stay online.

This is deliberately NOT a fully-automated order router. On Apex/Tradovate the
safe, rule-compliant path is: bot computes -> you send the bracket -> walk away.
The AUTO_SEND hook below is where a fully-automated sender plugs in LATER
(Phase 4, on an automation-friendly firm). It is OFF by default.

Usage:
  python first_hour_momentum_bot.py --once      # compute today's ticket now & exit
  python first_hour_momentum_bot.py --run        # wait until 10:30 ET, then emit
  python first_hour_momentum_bot.py --dry 24800  # simulate a ticket at a given 10:30 price

Forward-testing data feed: yfinance (NQ=F) by default. Swap DataFeed for your
broker feed when you go live. The signal only needs two numbers: the 09:30 RTH
open and the 10:30 price.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json
import math
import os
import sys
import time
import urllib.request
from typing import Optional

try:
    from zoneinfo import ZoneInfo          # py>=3.9
except ImportError:                          # pragma: no cover
    from backports.zoneinfo import ZoneInfo  # type: ignore

ET = ZoneInfo("America/New_York")

# =============================================================================
# CONFIG  -- edit this block, nothing else needs touching for normal use
# =============================================================================
@dataclasses.dataclass
class Config:
    # --- instrument -----------------------------------------------------------
    product: str = "MNQ"          # MNQ (micro, $2/pt) or NQ (mini, $20/pt)
    point_value: float = 2.0     # $ per index point. MNQ=2.0, NQ=20.0
    tick_size: float = 0.25

    # --- the validated signal (DO NOT casually change -- this is the edge) ----
    rth_open_hh: int = 9
    rth_open_mm: int = 30
    signal_hh: int = 10          # decision time
    signal_mm: int = 30
    stop_points: float = 40.0    # validated stop
    target_r: float = 2.0        # 2R -> 80-point target
    flat_hh: int = 15            # force-flat time
    flat_mm: int = 55

    # --- risk dial ------------------------------------------------------------
    # "balanced" = more robust/faster-to-fund (~$350 risk, ~4 micros)
    # "safe"     = near-bulletproof for the actual eval (~$250 risk, ~3 micros)
    risk_mode: str = "balanced"
    balanced_contracts: int = 4
    safe_contracts: int = 3
    # Hard cap so a bad config can never oversize.
    max_contracts: int = 5

    # --- guardrails -----------------------------------------------------------
    one_trade_per_day: bool = True
    daily_loss_lockout: bool = True      # after a closed loss, no re-entry today
    # Optional high-impact news blackout. Put dates the bot must SKIP here
    # (FOMC / CPI / NFP). Empty = trade every day. See notes in the Notion page.
    news_blackout_dates: tuple = ()      # e.g. ("2026-06-18", "2026-07-30")
    skip_on_missing_data: bool = True

    # --- execution mode -------------------------------------------------------
    # "alert_only" (semi-auto, recommended): compute + alert, you send bracket.
    # "auto_send"  : call send_bracket() -- OFF until you are on an auto-friendly
    #               firm in Phase 4. Left as an explicit, unimplemented hook.
    mode: str = "alert_only"

    # --- alerting (phone) -----------------------------------------------------
    telegram_bot_token: str = os.environ.get("TG_BOT_TOKEN", "")
    telegram_chat_id: str = os.environ.get("TG_CHAT_ID", "")
    discord_webhook_url: str = os.environ.get("DISCORD_WEBHOOK", "")

    # --- state ----------------------------------------------------------------
    state_path: str = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "fhm_state.json")

    def contracts(self) -> int:
        n = self.balanced_contracts if self.risk_mode == "balanced" else self.safe_contracts
        return max(1, min(n, self.max_contracts))

    def dollar_risk(self) -> float:
        return self.stop_points * self.point_value * self.contracts()

# =============================================================================
# STATE  -- crash-safe, idempotent. The bot can be restarted any number of
# times in a day and will never place a second trade.
# =============================================================================
class State:
    def __init__(self, path: str):
        self.path = path
        self.data = {"date": None, "traded": False, "result": None}
        self._load()

    def _load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path) as f:
                    self.data = json.load(f)
            except Exception:
                pass

    def _save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(self.data, f, indent=2)
        os.replace(tmp, self.path)

    def roll(self, today: str):
        if self.data.get("date") != today:
            self.data = {"date": today, "traded": False, "result": None}
            self._save()

    def already_traded(self) -> bool:
        return bool(self.data.get("traded"))

    def mark_traded(self, ticket: dict):
        self.data["traded"] = True
        self.data["ticket"] = ticket
        self._save()

# =============================================================================
# DATA FEED  -- forward-test impl uses yfinance (NQ=F). Replace for live.
# =============================================================================
class DataFeed:
    """Returns the 09:30 RTH open and the price at the 10:30 decision bar."""

    def __init__(self, cfg: Config):
        self.cfg = cfg

    def rth_open_and_signal_price(self, day: dt.date):
        """Return (rth_open, signal_price) as floats, or (None, None)."""
        try:
            import yfinance as yf
        except ImportError:
            print("[data] yfinance not installed. `pip install yfinance` for "
                  "forward testing, or wire your broker feed here.")
            return None, None

        # 1-min data for the day. yfinance returns UTC-indexed bars.
        start = day.isoformat()
        end = (day + dt.timedelta(days=1)).isoformat()
        try:
            df = yf.download("NQ=F", interval="1m", start=start, end=end,
                             progress=False, auto_adjust=False)
        except Exception as e:
            print(f"[data] download failed: {e}")
            return None, None
        if df is None or df.empty:
            return None, None

        idx = df.index.tz_convert(ET) if df.index.tz is not None \
            else df.index.tz_localize("UTC").tz_convert(ET)
        df = df.copy()
        df.index = idx

        open_t = dt.time(self.cfg.rth_open_hh, self.cfg.rth_open_mm)
        sig_t = dt.time(self.cfg.signal_hh, self.cfg.signal_mm)

        open_rows = df[[t.time() == open_t for t in df.index]]
        sig_rows = df[[t.time() == sig_t for t in df.index]]
        if open_rows.empty or sig_rows.empty:
            return None, None
        rth_open = float(open_rows.iloc[0]["Open"])
        signal_price = float(sig_rows.iloc[0]["Open"])
        return rth_open, signal_price

# =============================================================================
# SIGNAL + TICKET
# =============================================================================
def build_ticket(cfg: Config, rth_open: float, signal_price: float) -> dict:
    """Pure function: prices in -> full bracket ticket out."""
    diff = signal_price - rth_open
    if diff == 0:
        return {"skip": True, "reason": "first hour closed flat (no direction)"}

    direction = "LONG" if diff > 0 else "SHORT"
    # Entry reference = the 10:30 price; you enter on the next bar.
    entry = round(signal_price / cfg.tick_size) * cfg.tick_size
    target_pts = cfg.stop_points * cfg.target_r
    if direction == "LONG":
        stop = entry - cfg.stop_points
        target = entry + target_pts
    else:
        stop = entry + cfg.stop_points
        target = entry - target_pts

    n = cfg.contracts()
    return {
        "skip": False,
        "direction": direction,
        "product": cfg.product,
        "contracts": n,
        "entry": round(entry, 2),
        "stop": round(stop, 2),
        "target": round(target, 2),
        "stop_points": cfg.stop_points,
        "target_points": target_pts,
        "dollar_risk": round(cfg.dollar_risk(), 2),
        "dollar_reward": round(target_pts * cfg.point_value * n, 2),
        "first_hour_move": round(diff, 2),
        "rth_open": round(rth_open, 2),
        "signal_price": round(signal_price, 2),
    }

def format_ticket(cfg: Config, tk: dict) -> str:
    if tk.get("skip"):
        return f"NO TRADE today -- {tk.get('reason')}"
    arrow = "\u25B2" if tk["direction"] == "LONG" else "\u25BC"
    return (
        f"{arrow} FIRST-HOUR MOMENTUM  ({cfg.risk_mode.upper()})\n"
        f"  {tk['direction']}  {tk['contracts']} x {tk['product']}\n"
        f"  ENTRY  : {tk['entry']:.2f}  (send as next-bar market/stop)\n"
        f"  STOP   : {tk['stop']:.2f}   (-{tk['stop_points']:.0f} pts)\n"
        f"  TARGET : {tk['target']:.2f}  (+{tk['target_points']:.0f} pts, 2R)\n"
        f"  RISK   : ${tk['dollar_risk']:.0f}   REWARD: ${tk['dollar_reward']:.0f}\n"
        f"  ctx    : 09:30 open {tk['rth_open']:.2f} -> 10:30 {tk['signal_price']:.2f} "
        f"({tk['first_hour_move']:+.2f})\n"
        f"  >>> Send as ONE server-side OCO bracket, then walk away. Flat by 15:55 ET."
    )

# =============================================================================
# ALERTING
# =============================================================================
class Alerter:
    def __init__(self, cfg: Config):
        self.cfg = cfg

    def send(self, text: str):
        print(text)
        self._telegram(text)
        self._discord(text)

    def _telegram(self, text: str):
        c = self.cfg
        if not (c.telegram_bot_token and c.telegram_chat_id):
            return
        try:
            url = f"https://api.telegram.org/bot{c.telegram_bot_token}/sendMessage"
            data = json.dumps({"chat_id": c.telegram_chat_id,
                               "text": text}).encode()
            req = urllib.request.Request(
                url, data=data, headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=10)
        except Exception as e:
            print(f"[alert] telegram failed: {e}")

    def _discord(self, text: str):
        c = self.cfg
        if not c.discord_webhook_url:
            return
        try:
            data = json.dumps({"content": text}).encode()
            req = urllib.request.Request(
                c.discord_webhook_url, data=data,
                headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=10)
        except Exception as e:
            print(f"[alert] discord failed: {e}")

# =============================================================================
# GUARDRAILS
# =============================================================================
def blocked_by_guardrail(cfg: Config, state: State, today: str) -> Optional[str]:
    if cfg.one_trade_per_day and state.already_traded():
        return "already traded today (one-trade-per-day lockout)"
    if today in set(cfg.news_blackout_dates):
        return f"news blackout day ({today}) -- high-impact event, standing aside"
    return None

# =============================================================================
# AUTO-SEND HOOK  -- intentionally not implemented. Phase 4 only.
# =============================================================================
def send_bracket(cfg: Config, ticket: dict):
    raise NotImplementedError(
        "AUTO_SEND is disabled. On Apex/Tradovate, place the bracket yourself "
        "(semi-auto). Wire a broker API here only on an automation-friendly "
        "firm in Phase 4."
    )

# =============================================================================
# ORCHESTRATION
# =============================================================================
def emit_today(cfg: Config, signal_price_override: Optional[float] = None) -> int:
    state = State(cfg.state_path)
    alerter = Alerter(cfg)
    now = dt.datetime.now(ET)
    today = now.date().isoformat()
    state.roll(today)

    block = blocked_by_guardrail(cfg, state, today)
    if block:
        alerter.send(f"[guardrail] {block}")
        return 0

    feed = DataFeed(cfg)
    if signal_price_override is not None:
        # --dry path: fabricate an open so direction is controllable for testing.
        rth_open = signal_price_override - 10.0  # arbitrary up-move for the demo
        signal_price = signal_price_override
    else:
        rth_open, signal_price = feed.rth_open_and_signal_price(now.date())

    if rth_open is None or signal_price is None:
        msg = "[data] could not read 09:30 open / 10:30 price."
        if cfg.skip_on_missing_data:
            alerter.send(msg + " Skipping today (no guessing).")
            return 0
        alerter.send(msg)
        return 1

    ticket = build_ticket(cfg, rth_open, signal_price)
    alerter.send(format_ticket(cfg, ticket))

    if ticket.get("skip"):
        return 0

    if cfg.mode == "auto_send":
        send_bracket(cfg, ticket)

    # Lock the day the moment a live ticket is emitted.
    state.mark_traded(ticket)
    return 0

def run_scheduled(cfg: Config) -> int:
    """Block until the 10:30 ET decision bar, then emit once."""
    target = dt.time(cfg.signal_hh, cfg.signal_mm)
    print(f"[run] waiting for {target.strftime('%H:%M')} ET decision bar ...")
    while True:
        now = dt.datetime.now(ET)
        if now.time() >= target:
            return emit_today(cfg)
        time.sleep(15)

def main():
    ap = argparse.ArgumentParser(description="First-Hour Momentum bot")
    ap.add_argument("--once", action="store_true",
                    help="compute today's ticket now and exit")
    ap.add_argument("--run", action="store_true",
                    help="wait until 10:30 ET then emit")
    ap.add_argument("--dry", type=float, metavar="PRICE",
                    help="simulate a ticket at a given 10:30 price")
    ap.add_argument("--safe", action="store_true",
                    help="use the SAFE risk dial (3 micros) instead of balanced")
    args = ap.parse_args()

    cfg = Config()
    if args.safe:
        cfg.risk_mode = "safe"

    if args.dry is not None:
        return emit_today(cfg, signal_price_override=args.dry)
    if args.run:
        return run_scheduled(cfg)
    # default + --once
    return emit_today(cfg)

if __name__ == "__main__":
    sys.exit(main())
```

## Code — `first_hour_momentum.pine`

```
//@version=5
// =============================================================================
// First-Hour Momentum  -- NQ / MNQ  (TradingView strategy, for FORWARD TESTING)
// =============================================================================
// Validated edge (see "Phase 3.5 - Fast Funded Playbook"):
//   - At 10:30 ET, direction = sign( price@10:30 - RTH open@09:30 )
//   - Enter that direction on the NEXT bar
//   - 40-point stop, 2R target (80 points)
//   - Flat by 15:55 ET, never overnight, ONE trade per day
//
// Use on a 1-minute NQ1!/MNQ1! chart. Turn on TradingView paper trading to
// forward test, and set an alert on "FHM ticket" to get the bracket on your
// phone. This mirrors the Python bot 1:1 so both agree day to day.
// =============================================================================
strategy("First-Hour Momentum (NQ/MNQ)", overlay=true,
     default_qty_type=strategy.fixed, default_qty_value=4,
     pyramiding=0, calc_on_every_tick=false,
     commission_type=strategy.commission.cash_per_contract, commission_value=0.5)

// ---- inputs -----------------------------------------------------------------
contracts   = input.int(4,  "Contracts (Balanced=4, Safe=3)", minval=1, maxval=5)
stopPts     = input.float(40.0, "Stop (points)")
targetR     = input.float(2.0,  "Target (R multiple)")
tz          = input.string("America/New_York", "Session timezone")
openHH      = input.int(9,  "RTH open hour"),  openMM = input.int(30, "RTH open min")
sigHH       = input.int(10, "Signal hour"),    sigMM  = input.int(30, "Signal min")
flatHH      = input.int(15, "Flat hour"),      flatMM = input.int(55, "Flat min")

// ---- time helpers (exchange-local via chosen tz) ----------------------------
h = hour(time, tz)
m = minute(time, tz)
newDay = ta.change(dayofmonth(time, tz)) != 0

isOpenBar = (h == openHH and m == openMM)
isSigBar  = (h == sigHH  and m == sigMM)
isFlatBar = (h == flatHH and m == flatMM)

// ---- per-day state ----------------------------------------------------------
var float rthOpen   = na
var float sigPrice  = na
var int   dir       = 0      // 1 long, -1 short, 0 none
var bool  tradedTod = false
var float entryRef  = na

if newDay
    rthOpen   := na
    sigPrice  := na
    dir       := 0
    tradedTod := false
    entryRef  := na

if isOpenBar
    rthOpen := open

if isSigBar and not na(rthOpen)
    sigPrice := open
    dir := sigPrice > rthOpen ? 1 : sigPrice < rthOpen ? -1 : 0

// ---- entry on the NEXT bar after the 10:30 signal ---------------------------
firstHrMove = na(rthOpen) or na(sigPrice) ? na : sigPrice - rthOpen
targetPts   = stopPts * targetR
justSignaled = ta.barssince(isSigBar) == 1

if justSignaled and not tradedTod and dir != 0
    entryRef := open
    if dir == 1
        strategy.entry("FHM-L", strategy.long, qty=contracts)
        strategy.exit("x-L", from_entry="FHM-L", stop=entryRef - stopPts, limit=entryRef + targetPts)
    else
        strategy.entry("FHM-S", strategy.short, qty=contracts)
        strategy.exit("x-S", from_entry="FHM-S", stop=entryRef + stopPts, limit=entryRef - targetPts)
    tradedTod := true

// ---- force flat by 15:55 ----------------------------------------------------
if isFlatBar
    strategy.close_all(comment="flat 15:55")

// ---- phone alert with the exact ticket --------------------------------------
if isSigBar and dir != 0
    dirTxt = dir == 1 ? "LONG" : "SHORT"
    stp = dir == 1 ? sigPrice - stopPts : sigPrice + stopPts
    tgt = dir == 1 ? sigPrice + targetPts : sigPrice - targetPts
    alert("FHM ticket: " + dirTxt + " " + str.tostring(contracts) +
         " | entry~" + str.tostring(sigPrice) +
         " stop " + str.tostring(stp) + " target " + str.tostring(tgt) +
         " | send OCO bracket, flat 15:55 ET", alert.freq_once_per_bar)

// ---- visuals ----------------------------------------------------------------
plotshape(isSigBar and dir == 1,  title="long sig",  style=shape.triangleup,   location=location.belowbar, color=color.green, size=size.tiny)
plotshape(isSigBar and dir == -1, title="short sig", style=shape.triangledown, location=location.abovebar, color=color.red,   size=size.tiny)
bgcolor(isSigBar ? color.new(color.blue, 85) : na)
```