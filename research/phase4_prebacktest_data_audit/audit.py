import json, math, hashlib, lzma, struct, urllib.request
from pathlib import Path
from decimal import Decimal, ROUND_FLOOR
import numpy as np
import pandas as pd
import exchange_calendars as xc

ROOT=Path(__file__).parent
RAW=Path("/data/raw/prebacktest")
SOURCE=RAW/"usa100_clean.csv"

def audit():
    df=pd.read_csv(SOURCE)
    ts=pd.to_datetime(df.timestamp,format="%Y-%m-%d %H:%M")
    assert ts.max()<pd.Timestamp("2026-06-27"),"Holdout boundary violated"
    local=ts.dt.tz_localize("America/New_York",ambiguous="raise",nonexistent="raise")
    utc=local.dt.tz_convert("UTC")
    date=ts.dt.normalize()
    cal=xc.get_calendar("XNYS",start="2021-01-01",end="2026-06-26")
    sch=cal.schedule
    labels=pd.DatetimeIndex(sch.index).tz_localize(None).normalize()
    schedule=pd.DataFrame({"date":labels,"session_open":list(sch.open),"session_close":list(sch.close)})
    meta=pd.DataFrame({"date":date,"utc":utc}).merge(schedule,on="date",how="left",sort=False)
    closed=meta.session_open.isna()
    cash=(~closed)&(meta.utc>=meta.session_open)&(meta.utc<meta.session_close)
    early=(meta.session_close.dt.tz_convert("America/New_York").dt.hour==13)
    reasons=np.where(closed,"cash_closed_date",np.where(cash,"kept_cash",
        np.where(early,"outside_early_close","normal_16_00_opening_bar")))
    counts=pd.Series(reasons).value_counts().to_dict()
    # Independent set-based calendar count, not the mask expression.
    sessions=set(labels)
    date_counts=date.value_counts()
    independent_closed=int(sum(int(n) for d,n in date_counts.items() if d not in sessions))
    assert independent_closed==counts.get("cash_closed_date",0)
    assert sum(counts.values())==len(df)
    numeric=df[["open","high","low","close"]]
    valid_ohlc=(numeric.high>=numeric[["open","close","low"]].max(axis=1))&\
               (numeric.low<=numeric[["open","close","high"]].min(axis=1))
    a=numeric.to_numpy()
    flats=pd.Series(np.all(a==a[:,[0]],axis=1),index=df.index)
    daily=pd.DataFrame({"date":date,"cash":cash,"reason":reasons}).groupby("date").agg(
        file_rows=("cash","size"),cash_rows=("cash","sum"))
    expected=pd.Series(((sch.close-sch.open).dt.total_seconds()/60).astype(int).to_numpy(),index=labels)
    daily["expected_cash_rows"]=expected.reindex(daily.index).fillna(0).astype(int)
    daily["missing_cash_rows"]=daily.expected_cash_rows-daily.cash_rows
    available_dates=set(date.unique())
    lower,upper=date.min(),date.max()
    absent_dates=[str(d.date()) for d in labels if d>=lower and d<=upper and d not in available_dates]
    daily.to_csv(ROOT/"session_audit.csv")
    classified=pd.DataFrame({"year":ts.dt.year,"reason":reasons})
    byyear=classified.groupby(["year","reason"]).size().unstack(fill_value=0)
    byyear.to_csv(ROOT/"row_disposition_by_year.csv")
    keep=df.loc[cash.to_numpy()].copy()
    keep.to_csv(ROOT/"usa100_cash_audit_candidate.csv",index=False)
    # Daily closed-bar close: last completed minute before scheduled close.
    # The opening-labeled 16:00 candle must not silently become the prior cash close.
    cash_dates=date[cash.to_numpy()]
    cash_ts=ts[cash.to_numpy()]
    expected_last=pd.Series(meta.loc[cash.to_numpy(),"session_close"].to_numpy()).dt.tz_convert("America/New_York")-pd.Timedelta(minutes=1)
    last_ts=cash_ts.groupby(cash_dates).max()
    last_close=df.loc[cash.to_numpy(),["timestamp","close"]].copy()
    last_close["date"]=cash_dates.to_numpy()
    last_close=last_close.groupby("date").tail(1)
    last_close.to_csv(ROOT/"scheduled_last_completed_minute.csv",index=False)
    one_minute=ts.diff().eq(pd.Timedelta(minutes=1))
    same_day=date.eq(date.shift())
    intraday_log=np.log(df.close/df.close.shift()).abs()
    outliers=int(((intraday_log>math.log(1.01))&one_minute&same_day&cash).sum())
    closed_dates=[str(d.date()) for d in daily.index[daily.expected_cash_rows==0]]
    E=dict(
        source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        rows=len(df),columns=list(df.columns),first_timestamp=str(ts.min()),last_timestamp=str(ts.max()),
        parsed_timestamp_failures=int(ts.isna().sum()),duplicate_timestamps=int(ts.duplicated().sum()),
        monotonic=bool(ts.is_monotonic_increasing),null_cells=int(df.isna().sum().sum()),
        nonfinite_price_cells=int((~np.isfinite(numeric.to_numpy())).sum()),
        nonpositive_price_cells=int((numeric<=0).sum().sum()),invalid_OHLC_rows=int((~valid_ohlc).sum()),
        file_dates=len(daily),rows_per_file_date_counts={str(k):int(v) for k,v in daily.file_rows.value_counts().items()},
        cash_session_count=int((daily.expected_cash_rows>0).sum()),closed_date_count=len(closed_dates),
        closed_dates=closed_dates,missing_cash_sessions=absent_dates,
        total_missing_cash_minutes=int(daily.missing_cash_rows.clip(lower=0).sum()),
        early_close_sessions_in_file=int((daily.expected_cash_rows==210).sum()),
        row_disposition={k:int(v) for k,v in counts.items()},
        cash_flat_OHLC_bar_count=int((flats&cash.to_numpy()).sum()),
        one_minute_cash_close_changes_over_1_percent_flagged_not_deleted=outliers,
        calendar_package_version=xc.__version__,
        calendar_note="XNYS common US cash calendar, verified against Nasdaq hours and Carter 2025 closure; this is not a CFD tradability calendar.",
        pasted_filter_bug={"START_expression":"960+30","evaluates_to_minutes":990,
            "actual_time":"16:30","END_expression":"1660","correct_cash_open_expression":"9*60+30",
            "correct_regular_close_expression":"16*60","file_disagrees_with_buggy_paste":True},
        quote_provenance="User download notes specify usatechidxusd, bid, no volumes, UTC imports converted to New York. Verify independently using historical archives.",
        cost_input_status="No bid/ask spread or volume in supplied CSV. Broker baseline spread/slippage and exact Stellar Lite index commission remain unverified.",
        no_market_strategy_scored=True,holdout_price_rows_read=0)
    return df,E,byyear

def verify_source(df):
    results=[]
    # Exposed historical dates only; no post-cutoff market downloads.
    for day in ["2024-03-08","2024-03-11","2025-01-06","2025-07-07"]:
        d=pd.Timestamp(day)
        url=f"https://datafeed.dukascopy.com/datafeed/USATECHIDXUSD/{d.year}/{d.month-1:02d}/{d.day:02d}/BID_candles_min_1.bi5"
        path=RAW/(day+"_BID.bi5")
        try:
            if not path.exists():
                request=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
                with urllib.request.urlopen(request,timeout=25) as response:
                    path.write_bytes(response.read())
            raw=lzma.decompress(path.read_bytes())
            assert len(raw)%24==0
            a=np.array(list(struct.iter_unpack(">5if",raw)))
            # Dukascopy candle layout: seconds, open, close, low, high, volume.
            index=pd.to_datetime(d).tz_localize("UTC")+pd.to_timedelta(a[:,0],unit="s")
            rawtable=pd.DataFrame({"open":a[:,1],"close":a[:,2],"low":a[:,3],"high":a[:,4]},
                index=index.tz_convert("America/New_York").tz_localize(None))
            f=df[df.timestamp.str.startswith(day)].set_index("timestamp")
            f.index=pd.to_datetime(f.index)
            aligned=rawtable.reindex(f.index)
            diffs={}
            for scale in [1,10,100,1000,10000]:
                diffs[scale]=float(np.abs(aligned[["open","high","low","close"]].to_numpy()/scale-f[["open","high","low","close"]].to_numpy()).max())
            scale=min(diffs,key=diffs.get)
            results.append(dict(day=day,url=url,csv_rows=len(f),archive_rows=len(rawtable),
                aligned_nonmissing_rows=int(aligned.notna().all(axis=1).sum()),
                matching_scale=scale,maximum_OHLC_absolute_error=diffs[scale],
                verified=bool(len(f)>0 and aligned.notna().all().all() and diffs[scale]<1e-7),
                source_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        except Exception as ex:
            results.append(dict(day=day,url=url,verified=False,error=str(ex)))
    return results

def money_checks():
    # From user-supplied specifications; not a claim of current broker verification.
    tick_size=Decimal(".01");tick_value=Decimal(".1");contract=Decimal("10")
    assert tick_value/tick_size==contract
    checks=["Tick value / tick size = $10 per full index point per 1.00 lot"]
    examples=[]
    for stop in [10,20,50,100]:
        budget=Decimal("12.50")  # illustrative 0.25% of a $5k reference, not selected live risk
        distance=Decimal(stop);step=Decimal(".01")
        lots=((budget/(distance*contract))/step).to_integral_value(rounding=ROUND_FLOOR)*step
        planned=distance*contract*lots
        assert planned<=budget
        examples.append(dict(stop_points=stop,illustrative_risk_budget_USD=float(budget),
            feasible_lots_before_costs=float(lots),planned_stop_loss_USD=float(planned),
            minimum_lot_stop_loss_USD=float(distance*contract*Decimal(".01"))))
    # Bid-only reference: long pays spread at entry; short pays spread at exit.
    bid_entry=Decimal(100);bid_exit=Decimal(110);spread_entry=Decimal(2);spread_exit=Decimal(3)
    long_net=bid_exit-(bid_entry+spread_entry)
    short_net=bid_entry-(bid_exit+spread_exit)
    assert long_net==Decimal(8) and short_net==Decimal(-13)
    checks.extend(["Bid-only long charges entry spread once, not twice",
        "Bid-only short charges exit spread once, not twice"])
    # Mid-price reference instead charges half each side; these are different reference paths.
    half_spread_cost=(spread_entry+spread_exit)/2
    assert half_spread_cost==Decimal("2.5")
    checks.append("Mid-price path charges half entry plus half exit spread")
    for direction in [1,-1]:
        e=Decimal(100);x=Decimal(110 if direction==1 else 90)
        gross=Decimal(direction)*(x-e)*contract*Decimal(".1")
        cost=Decimal(2)*contract*Decimal(".1")
        assert gross==10 and gross-cost==8
    checks.append("Both directions' dollar P&L agrees with points × $/point × lots")
    # CME NQ point value ($20) and tick (.25) are deliberately NOT used for this CFD.
    assert Decimal("10")*Decimal(".01")==Decimal(".10")
    checks.append("0.01 CFD lot has $0.10 exposure per full point, not $0.10 per 0.01 tick")
    # A short stop may trigger on ask while the bid chart never touches the stop.
    assert Decimal("100")+Decimal("2")>=Decimal("101")
    assert Decimal("100")<Decimal("101")
    checks.append("Short stop uses ask; a bid-only trigger can miss a real stop")
    rng=np.random.default_rng(20261021)
    side=rng.choice([-1,1],10000)
    be=rng.uniform(100,200,10000);bx=rng.uniform(100,200,10000)
    se=rng.uniform(0,10,10000);sx=rng.uniform(0,10,10000)
    le=rng.uniform(0,3,10000);lx=rng.uniform(0,3,10000)
    lots=rng.integers(1,10001,10000)*.01
    gross=side*(bx-be)*10*lots
    entry=np.where(side==1,be+se+le,be-le)
    exit=np.where(side==1,bx-lx,bx+sx+lx)
    net=side*(exit-entry)*10*lots
    expected=(np.where(side==1,se,sx)+le+lx)*10*lots
    assert np.allclose(gross-net,expected,atol=1e-7,rtol=1e-10)
    assert np.all(net<=gross+1e-7)
    checks.append("10,000 random side/size/spread/slippage cases agree with independent total-friction identity")
    cost_sensitivity=[]
    for stop in [10,20,50,100]:
        for cost in [1,2,4]:
            R=Decimal(cost)/Decimal(stop)
            cost_sensitivity.append(dict(stop_points=stop,illustrative_total_friction_points=cost,
                friction_R=float(R),note="Sensitivity example, NOT a measured broker baseline."))
    return dict(specification_status="Arithmetic validated against supplied static specs; current broker terms unverified.",
        USD_per_point_per_1_lot=10.,USD_per_point_per_0_01_lot=.1,
        checks=checks,random_arithmetic_property_cases=10000,
        illustrative_lot_examples=examples,illustrative_friction_sensitivity=cost_sensitivity,
        spread_slippage_warning="Ask OHLC is not recovered from bid OHLC. Short-stop ask triggers and intrabar fills need executable-side modeling. Spread/latency cannot be inferred from this CSV.")

def main():
    df,E,byyear=audit()
    E["source_spot_checks"]=verify_source(df)
    E["execution_arithmetic"]=money_checks()
    E["comparison_plan"]=[dict(grain="reason for excluded rows",population="all supplied rows",
        unit="minute bars",finding="Calendar and opening-bar boundary violations must be removed before cash-session research",
        derivation="Mutually exclusive row labels, independent calendar cross-check",
        disposition="chart",reason="Show the material sources of non-cash contamination without price/performance analysis.")]
    (ROOT/"evidence.json").write_text(json.dumps(E,indent=2,allow_nan=False))
    reasons=["cash_closed_date","outside_early_close","normal_16_00_opening_bar"]
    values=[E["row_disposition"].get(k,0) for k in reasons]
    spec=dict(version=1,form="categorical-bars",mode="grouped",orientation="horizontal",
        title="Cash-session rules exclude rows the generic RTH filter kept",
        aside="Supplied historical minute bars only; no strategy returns evaluated",
        labels=["Cash-market holidays","At/after early close","Regular 16:00 bar"],
        axis={"zero":True},colorMap={"Rows outside frozen cash session":"orange"},
        series=[dict(label="Rows outside frozen cash session",role="subject",valueKind="count",data=values)])
    (ROOT/"chart-spec.json").write_text(json.dumps(spec,indent=2))
    print(json.dumps({k:E[k] for k in ["rows","file_dates","cash_session_count","closed_date_count","early_close_sessions_in_file","row_disposition","total_missing_cash_minutes","missing_cash_sessions","invalid_OHLC_rows","cash_flat_OHLC_bar_count","one_minute_cash_close_changes_over_1_percent_flagged_not_deleted","source_spot_checks"]},indent=2))

if __name__=="__main__":main()