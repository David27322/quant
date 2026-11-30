# Phase 3.10 — MT5 demo execution gate

<aside>
🎯

**Current conclusion:** the signal is real but execution-sensitive. It survives 1–2 points round-trip cost and fails the conservative 3-point PF threshold. Do not buy the evaluation until five FundedNext demo trades measure the real cost.

</aside>

## Built

- `first_hour_momentum.mq5` — FundedNext NDX100 EA, **0.02 lot**, New York DST-safe.
- `analyze_demo_fills.py` — pairs EA entry/exit events and returns PASS / DEBUG / NO-GO after five completed trades.
- `README.txt` — compile, install, demo, and decision checklist.

## EA invariants

- Signal: 09:30 M1 open vs 10:30 M1 open, New York time.
- Entry: first available tick in the 10:31 M1 bar.
- Stop/target: 40 / 80 index points from the **actual fill**.
- Force-flat: first available quote at/after 15:55 New York time.
- Maximum one entry per New York day, including restart recovery.
- Startup validation: requested 0.02 lot must be valid and point value must equal **$10/index point/lot**; otherwise initialization fails.
- Provisional broker-side SL/TP is sent with entry, then reset to an exact 40/80 bracket from the actual fill. If that modification fails, the EA attempts an emergency close.
- CSV log: `MQL5/Files/fhm_demo_fills.csv`.

## Code QA already completed

- Python analyzer passed `py_compile`.
- Analyzer passed a synthetic five-trade end-to-end test.
- EA passed delimiter/invariant static checks (517 lines).
- **Compile fix (v2):** replaced the invalid `LongToString` (not a real MQL5 function) with `IntegerToString`, which cleared all 6 errors + 2 warnings. Re-verified: delimiters balanced, no invalid identifiers, standard MQL5 API only.
- Package SHA-256 (v2): `bc779712b1e6f296ad475914251ad132dcf4b20ff60032144ead8fe8e19a284b`.

<aside>
⚠️

The EA still must be compiled in **MetaEditor** because this environment does not contain the MT5 compiler. Required result: **0 errors**. Do not silently ignore warnings; send the complete compiler output if any appear.

</aside>

## David's exact actions

1. Extract `first_hour_momentum_mt5_demo.zip`.
2. Put `first_hour_momentum.mq5` in `MT5 Data Folder/MQL5/Experts/`.
3. Open it in MetaEditor and press **F7**.
4. Confirm **0 errors**, then attach it to the exact FundedNext `NDX100` chart.
5. Keep `InpLots=0.02`, `InpAbortOnSpecMismatch=true`, and `InpEnableTrading=true`.
6. Confirm the Experts log prints `point_value=10.0000` and `lot_normalized=0.0200`.
7. Keep MT5 connected from before 09:30 through 15:55 New York time for five completed sessions.
8. Copy `MQL5/Files/fhm_demo_fills.csv` beside the analyzer and run:

```bash
python analyze_demo_fills.py fhm_demo_fills.csv
```

## Final decision rule

- Any entry absolute deviation above **2.0 points** → debug before continuing.
- Fewer than five completed trades → incomplete.
- Mean round-trip adverse cost **≤2.0 points** → insert that measured value into `COST_POINTS_ROUND_TRIP`, rerun all gates, and decide.
- Mean cost **>2.0 points** → no paid evaluation with this implementation.

## One execution mismatch now made explicit

The historical Python backtest treats the 15:55 M1 **close** as the EOD exit. A live account that must be flat by 15:55 cannot wait for that bar to close. The EA therefore closes at the first quote at/after 15:55 for rule safety, and the demo audit measures the resulting execution directly.