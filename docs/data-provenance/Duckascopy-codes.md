## What is it?:
Cleaned 5.5 years of NDX100 1-min data into usa100_clean.csv (552K RTH weekday rows, 09:30–16:00 NY, holiday flat-prints removed).

## How I imported: 
npx dukascopy-node@latest -i usatechidxusd -from 2021-01-01 -to 2026-06-26 -t m1 -f csv --date-format "YYYY-MM-DD HH:mm" --time-zone America/New_York
> Result:
To date:        Jun 26, 2026, 12:00 AM
Price type:     bid
Volumes:        false
UTC Offset:     0
Include flats:  false
Format:         csv

## For rth only, the script was as:

``` 
import sys, pandas as pd

src = sys.argv[1] if len(sys.argv) > 1 else "usa100.csv"
dst = sys.argv[2] if len(sys.argv) > 2 else "usa100_rth_only.csv"

df = pd.read_csv(src)
ts_col = df.columns[0]

#Parse as NAIVE local time (dukascopy-node already gave us NY time)
ts = pd.to_datetime(df[ts_col])                # no utc=True, no tz_convert
df[ts_col] = ts.dt.strftime("%Y-%m-%d %H:%M")  # keep as NY-local string

mins = ts.dt.hour * 60 + ts.dt.minute
START, END = 960 + 30, 1660                  # 09:30–16:00 NY
mask = (mins >= START) & (mins <= END)

#Also drop weekends defensively (NDX CFD trades Sun-night; we want weekdays only)
mask &= ts.dt.dayofweek < 5

rth = df[mask].copy()
rth.to_csv(dst, index=False)
print(f"{len(df)} rows -> {len(rth)} RTH rows -> {dst}") 
```

## Script to drop any day where the whole session is flat:
```
import pandas as pd
df = pd.read_csv("usa100_rth_only.csv")
df["d"] = df["timestamp"].str[:10]
#keep days that had real intraday movement
good = df.groupby("d").filter(lambda x: x["high"].max() != x["low"].min())
good = good.drop(columns="d")
good.to_csv("usa100_clean.csv", index=False)
print(f"{len(df)} -> {len(good)} rows after dropping flat holiday sessions")
```

# Script to merge:
 > NOTE: dukascopy did not allow 5+ years of download all at once. so, i had merged 6 different csv to get the final (each raw imports in UTC were converted to NY). The script used to stack them, sort, dedupe, then apply the RTH + timezone filter was as follow:

```
import sys, glob, pandas as pd

# Usage: python build_rth.py "ndx_.csv" usa100_rth_only.csv
pattern = sys.argv[1] if len(sys.argv) > 1 else "ndx_.csv"
dst     = sys.argv[2] if len(sys.argv) > 2 else "usa100_rth_only.csv"

files = sorted(glob.glob(pattern))
assert files, f"No files matched {pattern}"
print(f"Combining {len(files)} files: {files}")

# 1) read + stack
frames = [pd.read_csv(f) for f in files]
df = pd.concat(frames, ignore_index=True)
ts_col = df.columns[0]                      # 'timestamp'

# 2) parse as UTC (pulled WITHOUT --time-zone), convert to NY
ts_utc = pd.to_datetime(df[ts_col], utc=True)
ts_ny  = ts_utc.dt.tz_convert("America/New_York")

# 3) sort + drop exact-duplicate timestamps (year-boundary safety)
df["_ny"] = ts_ny
df = df.sort_values("_ny").drop_duplicates(subset="_ny", keep="first")
ts_ny = df["_ny"]

# 4) RTH (09:30–16:00 NY) + weekdays only
mins = ts_ny.dt.hour * 60 + ts_ny.dt.minute
mask = (mins >= 960+30) & (mins <= 1660) & (ts_ny.dt.dayofweek < 5)

out = df[mask].copy()
out[ts_col] = out["_ny"].dt.strftime("%Y-%m-%d %H:%M")  # NY-local string
out = out.drop(columns="_ny")
out.to_csv(dst, index=False)
print(f"{len(df)} combined rows -> {len(out)} RTH rows -> {dst}")
```
