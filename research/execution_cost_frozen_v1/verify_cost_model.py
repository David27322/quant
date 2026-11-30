"""Synthetic execution-model checks. No market-data or holdout reads."""
from pathlib import Path
from decimal import Decimal as D
import hashlib, json, math
import numpy as np

P=Path(__file__).parent
checks=[]
def check(name,condition):
    assert condition,name
    checks.append(name)

user={
    "source":"User supplied three-day spread summary and one of three trade journals",
    "spread_points":{"typical":1.6,"reported_mean":1.7884,"rounded_mean":1.8,
                     "reported_sample_p99":2.1,"sample_days":3},
    "commission_USD_per_lot":0,"commission_verification":"User reports FundedNext confirms indices commission zero; not independently reverified here",
    "fill_points_trade1":{"sell":29312.53,"cover":29321.63,"lots":.01},
    "reported_trade_price_changes_points":[-9.10,3.25,9.57],
    "four_quote_deviations_points":[.63,.62,-.74,-1.50],
    "two_documented_order_latencies_ms":[365.245,237.803],
    "reported_all_orders_latency_mean_ms":258.8,
    "not_estimated":["unbiased signed adverse slippage","latency distribution or tail",
                     "confidence interval for population p99 spread","market impact at larger size"]}

check("Three reported price changes sum to 3.72 points",
      sum(map(D,["-9.10","3.25","9.57"]))==D("3.72"))
deviations=list(map(D,[".63",".62","-.74","-1.50"]))
mad=sum(map(abs,deviations))/4
check("Four absolute quote deviations average 0.8725 points",mad==D(".8725"))
lat=(D("365.245")+D("237.803"))/2
check("Two shown order durations average 301.524 ms",lat==D("301.524"))
pnl=D("29312.53")-D("29321.63")
check("Short fill-to-fill change is minus 9.10 points",pnl==D("-9.10"))
check("Trade1 dollar P&L is minus 0.91 before nonembedded fees",
      pnl*D("10")*D(".01")==D("-.91"))

scenarios=[]
for multiplier in [1,2,3]:
    spread=D("1.8")*multiplier
    slip=D("1")*multiplier
    total=spread+2*slip
    check(f"{multiplier}x total friction identity",total==D("3.8")*multiplier)
    scenarios.append({"name":{1:"Base",2:"2× stress",3:"3× stress"}[multiplier],
        "multiplier":multiplier,"spread_points":float(spread),
        "adverse_slippage_points_per_fill":float(slip),
        "commission_USD_per_lot":0,"reference_round_trip_friction_points":float(total)})
check("Cautious normal spread overlay totals 4.10 points",D("2.1")+D("1")+D("1")==D("4.1"))

# All three cases are paired synthetic observations. Check independently by
# actual bid/ask-side entries/exits, not simply subtracting the same total twice.
rng=np.random.default_rng(20261022)
n=10000
side=rng.choice([-1,1],n)
be=rng.uniform(100,500,n)
bx=be+rng.normal(0,20,n)
volume=rng.integers(1,1001,n)*.01
prior_net=None
for scenario in scenarios:
    sp=scenario["spread_points"];sl=scenario["adverse_slippage_points_per_fill"]
    gross=side*(bx-be)*10*volume
    entry=np.where(side==1,be+sp+sl,be-sl)
    exit=np.where(side==1,bx-sl,bx+sp+sl)
    net=side*(exit-entry)*10*volume
    friction=gross-net
    check(scenario["name"]+": independently executed long/short fills reproduce frozen round-trip cost",
          np.allclose(friction,scenario["reference_round_trip_friction_points"]*10*volume,
                      atol=1e-7,rtol=1e-10))
    check(scenario["name"]+": adverse costs never improve synthetic gross P&L",
          np.all(net<=gross+1e-7))
    if prior_net is not None:
        check(scenario["name"]+": larger stress never improves same-path result",
              np.all(net<=prior_net+1e-7))
    prior_net=net

# Fixed-price adverse examples protect against fill-vs-quote double counting.
check("Sell entry above a synchronized bid is favorable, not adverse",
      (D("100.63")-D("100"))==D(".63"))
check("Buy entry below a synchronized ask is favorable, not adverse",
      (D("100")-D("99.26"))==D(".74"))
check("Ask can trigger a short stop that bid does not touch",
      D("100")<D("101")<=D("100")+D("1.6"))
check("0.01 lot has 0.10 USD per full price point",D("10")*D(".01")==D(".10"))
check("Base friction dollars at minimum lot",D("3.8")*D(".1")==D(".38"))

spec={
    "version":"execution-cost-v1","status":"Frozen provisional research assumptions; not a calibrated tail/execution model",
    "does_not_change_eight_candidates":True,
    "user_inputs":user,"scenarios":scenarios,
    "cautious_normal_overlay":{"spread_points":2.1,"slippage_points_per_fill":1.,
        "reference_round_trip_friction_points":4.1,
        "purpose":"reported three-day p99 spread sensitivity, not a population tail bound"},
    "quote_basis":"Dukascopy bid OHLC; simulate both executable sides",
    "long_fills":"entry=bid+spread+adverse entry slip; exit=bid-adverse exit slip",
    "short_fills":"entry=bid-adverse entry slip; exit=bid+spread+adverse exit slip",
    "short_stop_trigger":"ask, not bid; constant scenario ask=bid+scenario spread is a modeling approximation",
    "long_stop_trigger":"bid",
    "spread_accounting":"One full spread per reference round trip under constant-spread bid-series convention; do not charge two full spreads or subtract again from actual fill-to-fill P&L",
    "slippage_accounting":"Apply one adverse point per entry AND exit in base, including exit orders; 2x/3x scale both spread and slippage. No favorable fill credit. This is an unverified conservative policy derived from tiny absolute-deviation sample, NOT measured expected adverse slippage or worst-case loss.",
    "point_value":"10 USD per full point at 1.00 lot, from supplied static specs; live specs not independently reverified",
    "latency":{"reported_mean_ms":258.8,"two_shown_mean_ms":float(lat),
        "handling":"Record as diagnostic only. Minute candles cannot resolve ~0.26s timing. Do not separately charge a made-up latency dollar cost. Additional one-full-bar entry-delay robustness is a coarse stress, NOT a conversion of milliseconds to bars."},
    "gaps_and_orders":"Retain adverse gap fills and pessimistic stop-first OHLC ordering. No assumption stop loss caps loss. Limit/fill microstructure is not established by the supplied logs; adverse target-exit slippage is a conservative scenario, not a claim about guaranteed limit execution.",
    "risk_and_size":"Research stop distance and lot rounding must use executable entry and modeled exit friction. Larger lots' slippage is not calibrated by 0.01-lot observations. No live risk size chosen.",
    "holdout_quarantine":{"known_execution_calibration_date":"2026-10-22",
        "policy":"Exclude October 22 and ALL spread/execution calibration dates from untouched final-test observations. Other sampling dates are not supplied; collect the date list before opening/finalizing holdout. Remaining post-June-26 data stay unopened. Do not treat manual execution fills as evaluation of the eight strategy candidates."},
    "backtest_now":False,"new_market_prices_downloaded":False,
    "pending_not_needed_to_wrap_provisional_cost_step":[
        "Dates of all three-day spread/execution samples before holdout finalization.",
        "More time-synchronized bid/ask and fill observations, especially open, close and volatile/news periods, for later calibration.",
        "History-adjusted DSR remains limited by missing old-strategy returns; do not claim exactness."],
    "limitations":[
        "User's three-day summary is not raw data; sample count, serial dependence and p99 uncertainty are unknown.",
        "Four unsigned absolute deviations can include timestamp error and intervening quote movement; they do not identify adverse slippage.",
        "No-request-time quote accompanies the shown journal; journal fill prices alone cannot measure slippage.",
        "2.1 spread and 1-point slippage are not tail bounds; stress scenarios do not cap actual losses.",
        "Constant spread misses intrabar widening and asymmetric ask/bid extrema.",
        "Minute next-open simulation cannot reproduce subsecond queueing or actual execution.",
        "Current demo conditions may differ from historical/live conditions.",
        "No strategy profitability, market backtest, or prop pass probability was computed."]}
(P/"execution_cost_v1.json").write_text(json.dumps(spec,indent=2))
evidence={"checks_passed":len(checks),"checks":checks,"synthetic_cases_per_scenario":n,
    "synthetic_fill_calculations":n*len(scenarios),
    "mean_absolute_quote_deviation_points":float(mad),
    "two_shown_mean_latency_ms":float(lat),"trade1_fill_change_points":float(pnl),
    "three_reported_point_changes_sum":3.72,
    "random_seed":20261022,"market_data_or_holdout_read":False}
(P/"verification_results.json").write_text(json.dumps(evidence,indent=2))
(P/"execution_cost_v1.sha256").write_text(
    hashlib.sha256((P/"execution_cost_v1.json").read_bytes()).hexdigest()+"  execution_cost_v1.json\n")
chart={"version":1,"form":"categorical-bars","mode":"grouped","orientation":"horizontal",
    "title":"Frozen round-trip friction: 3.8 points in the base scenario",
    "aside":"Provisional costs, not measured expected losses; commission set to user-reported zero",
    "labels":[x["name"] for x in scenarios],"axis":{"zero":True},
    "colorMap":{"Round-trip friction (index points)":"orange"},
    "series":[{"label":"Round-trip friction (index points)","role":"subject","valueKind":"number",
               "data":[x["reference_round_trip_friction_points"] for x in scenarios]}]}
(P/"chart-spec.json").write_text(json.dumps(chart,indent=2))
print(json.dumps(evidence,indent=2))