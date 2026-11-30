"""Synthetic candle-rule tests only. Never reads market prices or the holdout."""
import json, math
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd

ROOT=Path(__file__).parent
SPEC=json.loads((ROOT/"frozen_spec.json").read_text())
NY=ZoneInfo("America/New_York")
checks=[]

def ok(name,condition):
    assert condition,name
    checks.append(name)

def fixture(day="2025-01-06",closing="16:00"):
    start=pd.Timestamp(f"{day} 09:30",tz=NY)
    end=pd.Timestamp(f"{day} {closing}",tz=NY)
    idx=pd.date_range(start,end,freq="min",inclusive="left")
    f=pd.DataFrame({"open":95.,"high":96.,"low":94.,"close":95.},index=idx)
    f.loc[f.index<start+pd.Timedelta(minutes=30),["high","low"]]=[100.,90.]
    return f,end

def setbar(f,minute,o,h,l,c):
    ts=pd.Timestamp(f"{f.index[0].date()} {minute}",tz=NY)
    f.loc[ts]=[o,h,l,c]

def validate(f,scheduled_close):
    if len(f)==0 or not f.index.is_unique or not f.index.is_monotonic_increasing:
        return False
    expected=pd.date_range(f.index[0].normalize()+pd.Timedelta(hours=9,minutes=30),
        scheduled_close,freq="min",inclusive="left")
    return f.index.equals(expected) and np.isfinite(f.to_numpy()).all() and \
        (f.high>=f[["open","close"]].max(axis=1)).all() and \
        (f.low<=f[["open","close"]].min(axis=1)).all() and (f.high>=f.low).all()

def finish(f,close,entry,side,stop,target):
    price=float(f.loc[entry,"open"])
    if side*(price-stop)<=0: return {"status":"invalid_entry_skip"}
    risk=side*(price-stop)
    exit_time=close-pd.Timedelta(minutes=5)
    for ts,row in f.loc[entry:exit_time].iterrows():
        # Gaps at the open occur before intrabar extremes or scheduled time exit.
        if side*(row.open-stop)<=0:
            fill=float(row.open);reason="gap_stop"
        elif ts==exit_time:
            fill=float(row.open);reason="time"
        elif (row.low<=stop if side==1 else row.high>=stop):
            fill=stop;reason="stop"
        elif target is not None and (row.high>=target if side==1 else row.low<=target):
            fill=target;reason="target"
        else: continue
        return dict(status="trade",entry_time=str(entry),exit_time=str(ts),
            side=side,entry=price,stop=stop,target=target,exit=fill,
            exit_reason=reason,gross_R=side*(fill-price)/risk)
    raise AssertionError("Missing frozen time exit")

def rule(f,scheduled_close,c,history=None):
    if not validate(f,scheduled_close): return {"status":"data_invalid_skip"}
    start=f.index[0]
    if c["family"]=="ORB":
        end=start+pd.Timedelta(minutes=c["range_minutes"])
        r=f.loc[f.index<end]
        hi,lo=float(r.high.max()),float(r.low.min())
        if hi<=lo:return {"status":"zero_range_skip"}
        for ts,row in f.loc[f.index>=end].iterrows():
            entry=ts+pd.Timedelta(minutes=1)
            if entry.hour>=11: break
            side=1 if row.close>hi else (-1 if row.close<lo else 0)
            if not side:continue
            stop=lo if side==1 else hi
            price=float(f.loc[entry,"open"])
            distance=side*(price-stop)
            if distance<=0:return {"status":"invalid_entry_skip"}
            return finish(f,scheduled_close,entry,side,stop,
                price+side*c["target_R"]*distance)
        return {"status":"no_signal"}
    signal_time=start+pd.Timedelta(minutes=29)
    entry=scheduled_close-pd.Timedelta(minutes=c["entry_minutes_before_close"])
    if entry<=signal_time+pd.Timedelta(minutes=1):return {"status":"short_session_skip"}
    if history is None or len(history)<21:return {"status":"history_skip"}
    if any(t.date()>=start.date() for t in history.index):return {"status":"future_history_rejected"}
    prior=history.iloc[-21:].to_numpy()
    if not np.isfinite(prior).all() or (prior<=0).any():return {"status":"history_skip"}
    vol=np.diff(np.log(prior)).std(ddof=1)
    if not math.isfinite(vol) or vol<=0:return {"status":"volatility_skip"}
    signal=math.log(float(f.loc[signal_time,"close"])/prior[-1])
    if abs(signal)/vol<=c["signal_threshold_daily_vol"]:return {"status":"no_signal"}
    side=1 if signal>0 else -1
    morning=f.iloc[:30]
    distance=float(morning.high.max()-morning.low.min())
    if distance<=0:return {"status":"zero_range_skip"}
    stop=float(f.loc[entry,"open"])-side*distance
    return finish(f,scheduled_close,entry,side,stop,None)

def prior_history(day):
    # Artificial alternating daily log returns, not actual asset prices.
    dates=pd.date_range(end=pd.Timestamp(day,tz=NY)-pd.Timedelta(days=1),periods=21)
    prices=90*np.exp(np.r_[0,np.cumsum(np.tile([.01,-.01],10))])
    return pd.Series(prices,index=dates)

def orb_fixture(c):
    f,close=fixture()
    signal=f.index[0]+pd.Timedelta(minutes=c["range_minutes"])
    f.loc[signal]=[95,102,94,101]
    f.loc[signal+pd.Timedelta(minutes=1)]=[101,102,100,101]
    return f,close,signal

def reflected(f,k=200):
    g=f.copy()
    g.open=k-f.open;g.close=k-f.close
    g.high=k-f.low;g.low=k-f.high
    return g

def run():
    ok("Exactly eight unique candidates",len(SPEC["candidates"])==len({c["id"] for c in SPEC["candidates"]})==8)
    ok("Four historical plus eight new equals raw planning count twelve",
       SPEC["historical_local_trials_at_least"]+SPEC["new_trial_cap"]==SPEC["raw_local_planning_count"]==12)
    examples=[]
    for c in SPEC["candidates"]:
        if c["family"]=="ORB":
            f,close,sig=orb_fixture(c)
            a=rule(f,close,c)
            ok(c["id"]+": first breakout enters next bar, not range or signal bar",
               a["status"]=="trade" and pd.Timestamp(a["entry_time"])==sig+pd.Timedelta(minutes=1))
            ok(c["id"]+": exact predeclared target distance",
               math.isclose(a["target"]-a["entry"],c["target_R"]*(a["entry"]-a["stop"])))
            b=rule(reflected(f),close,c)
            ok(c["id"]+": long/short mirror symmetry",b["side"]==-1 and math.isclose(a["gross_R"],b["gross_R"]))
            z=f.copy();z.iloc[:,:]=z.to_numpy()*10
            scaled=rule(z,close,c)
            ok(c["id"]+": R outcome invariant under price-unit scaling",math.isclose(a["gross_R"],scaled["gross_R"]))
        else:
            f,close=fixture()
            history=prior_history(str(f.index[0].date()))
            a=rule(f,close,c,history)
            ok(c["id"]+": correct close-relative entry",
               a["status"]=="trade" and pd.Timestamp(a["entry_time"])==close-pd.Timedelta(minutes=c["entry_minutes_before_close"]))
            ok(c["id"]+": fixed completed morning-range stop",a["entry"]-a["stop"]==10)
            ok(c["id"]+": time exit five minutes before close",
               a["exit_reason"]=="time" and pd.Timestamp(a["exit_time"])==close-pd.Timedelta(minutes=5))
            early,ec=fixture("2025-11-28","13:00")
            ea=rule(early,ec,c,prior_history("2025-11-28"))
            ok(c["id"]+": early-close entry and exit shift together",
               ea["status"]=="trade" and pd.Timestamp(ea["entry_time"])==ec-pd.Timedelta(minutes=c["entry_minutes_before_close"])
               and pd.Timestamp(ea["exit_time"])==ec-pd.Timedelta(minutes=5))
        examples.append({"candidate":c["id"],"synthetic_logic_example":a})
    c=SPEC["candidates"][0]
    f,close,sig=orb_fixture(c)
    target=112.
    f.loc[sig+pd.Timedelta(minutes=2)]=[101,130,89,101]
    a=rule(f,close,c)
    ok("Ambiguous bar hitting stop and target fills stop first",a["exit_reason"]=="stop" and a["exit"]==90)
    f,close,sig=orb_fixture(c)
    f.loc[sig+pd.Timedelta(minutes=2)]=[89,90,88,89]
    a=rule(f,close,c)
    ok("Gap beyond stop can lose more than 1R",a["exit_reason"]=="gap_stop" and a["exit"]==89 and a["gross_R"]<-1)
    f,close,sig=orb_fixture(c)
    f.loc[sig+pd.Timedelta(minutes=2)]=[125,126,124,125]
    a=rule(f,close,c)
    ok("Gap beyond target receives no optimistic price improvement",a["exit_reason"]=="target" and a["exit"]==112)
    f,close,sig=orb_fixture(c)
    f.loc[sig+pd.Timedelta(minutes=1)]=[89,90,88,89]
    f.loc[sig+pd.Timedelta(minutes=3)]=[95,105,94,104]
    ok("Invalid first entry consumes opportunity; no later retry",rule(f,close,c)["status"]=="invalid_entry_skip")
    f,close=fixture()
    ok("No breakout means no ORB trade",rule(f,close,c)["status"]=="no_signal")
    late=f.copy();setbar(late,"10:59",95,102,94,101)
    ok("ORB signal whose next-bar entry is 11:00 is rejected",rule(late,close,c)["status"]=="no_signal")
    flat=f.copy();flat.loc[flat.index<flat.index[0]+pd.Timedelta(minutes=15)]=95.
    ok("Zero range skips without division by zero",rule(flat,close,c)["status"]=="zero_range_skip")
    f,close,sig=orb_fixture(c)
    missing=f.drop(f.index[2])
    ok("Missing session candle is flagged, not silently filled",rule(missing,close,c)["status"]=="data_invalid_skip")
    malformed=f.copy();malformed.iloc[0,malformed.columns.get_loc("high")]=80
    ok("Impossible OHLC rejected",rule(malformed,close,c)["status"]=="data_invalid_skip")
    lc=SPEC["candidates"][-1]
    f,close=fixture()
    hist=prior_history("2025-01-06")
    ok("Fewer than 21 prior closes rejects late signal",rule(f,close,lc,hist.iloc[1:])["status"]=="history_skip")
    future=hist.copy();future.index=future.index[:-1].append(pd.DatetimeIndex([f.index[0]]))
    ok("Current/future daily close cannot leak into signal history",rule(f,close,lc,future)["status"]=="future_history_rejected")
    flat=hist.copy();flat[:]=90
    ok("Zero historical volatility skips cleanly",rule(f,close,lc,flat)["status"]=="volatility_skip")
    neutral=hist.copy();neutral*=95/neutral.iloc[-1]
    zero=SPEC["candidates"][4]
    ok("Exactly zero late signal does not force a trade",rule(f,close,zero,neutral)["status"]=="no_signal")
    tiny=hist.copy();tiny*=94.99/tiny.iloc[-1]
    ok("Positive threshold suppresses a tiny late signal",rule(f,close,lc,tiny)["status"]=="no_signal")
    # Change only candles after frozen entry: prior decision must not move.
    a=rule(f,close,zero,hist)
    mutated=f.copy()
    cutoff=pd.Timestamp(a["entry_time"])
    mutated.loc[mutated.index>cutoff,["high","low"]]=[1000,1]
    b=rule(mutated,close,zero,hist)
    ok("Future-candle perturbation cannot change late entry/side/initial stop",
       all(a[k]==b[k] for k in ["entry_time","side","stop"]))
    oc=SPEC["candidates"][0];f,close,sig=orb_fixture(oc);a=rule(f,close,oc)
    mutated=f.copy();mutated.loc[mutated.index>pd.Timestamp(a["entry_time"]),["high","low"]]=[1000,1]
    b=rule(mutated,close,oc)
    ok("Future-candle perturbation cannot change ORB entry/side/initial stop",
       all(a[k]==b[k] for k in ["entry_time","side","stop"]))
    # Daily reset: independent sessions must not inherit the previous range/position.
    f1,c1,sig=orb_fixture(oc);f2,c2=fixture("2025-01-07")
    ok("Consecutive-session invocation resets signal/range/position",
       rule(f1,c1,oc)["status"]=="trade" and rule(f2,c2,oc)["status"]=="no_signal")
    for date,expected in [("2025-01-06","14:30"),("2025-07-07","13:30"),
                          ("2026-03-06","14:30"),("2026-03-09","13:30")]:
        t=pd.Timestamp(date+" 09:30",tz=NY).tz_convert("UTC")
        ok("DST-aware 09:30 open on "+date,t.strftime("%H:%M")==expected)
    # P&L arithmetic verifies signs and units, not spreads for any real broker.
    for side,entry,exit,expected in [(1,100,102,2),(-1,100,98,2),(1,100,98,-2),(-1,100,102,-2)]:
        risk=2;units=50/risk
        gross=side*(exit-entry)*units
        net=gross-3-2
        ok(f"Signed P&L/units/cost identity side={side} exit={exit}",
           gross==expected*units and net==gross-5)
    ok("Holdout and market backtest access remain disabled",not SPEC["holdout_access_now"] and not SPEC["market_backtest_now"])
    report={"status":"passed","check_count":len(checks),"checks":checks,
        "examples":examples,"market_data_read":False,
        "limits":["Unit tests exercise synthetic bar rules, not market profitability or execution realism.",
                  "Synthetic session dates/close times are fixture inputs, not a production holiday calendar.",
                  "This minimal rule harness is not a production broker backtester.",
                  "Minute open fills, bid/ask basis, queueing, slippage and latency still require real-data-stage verification.",
                  "One R is planned risk, not a guaranteed maximum loss; tested gap losses can exceed one R."]}
    (ROOT/"mechanical_test_results.json").write_text(json.dumps(report,indent=2))
    print(json.dumps({"status":"passed","checks":len(checks),"market_data_read":False}))

if __name__=="__main__":run()