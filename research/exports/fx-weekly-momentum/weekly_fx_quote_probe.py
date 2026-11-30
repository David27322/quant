#!/usr/bin/env python3
"""Pre-specified infrastructure-only probe: no signals, returns or holdout data."""
import concurrent.futures, hashlib, json, lzma, struct, urllib.request, urllib.error
from pathlib import Path
pairs=['EURUSD','GBPUSD','AUDUSD','NZDUSD','USDCAD','USDCHF','USDJPY','USDNOK','USDSEK']
dates=[(2015,6,3,8),(2025,6,4,8)]
root=Path('/data/raw/fx_weekly_feasibility')
def run(job):
 p,(y,m,d,h)=job; url=f'https://datafeed.dukascopy.com/datafeed/{p}/{y}/{m-1:02d}/{d:02d}/{h:02d}h_ticks.bi5'; rec={'pair':p,'hour_utc':f'{y:04d}-{m:02d}-{d:02d}T{h:02d}:00:00Z','url':url}
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=35) as response: data=response.read(); rec['http_status']=response.status
  path=root/f'{p}_{y}{m:02d}{d:02d}_{h:02d}.bi5'; path.write_bytes(data); rec.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
  if not data: rec['status']='empty'; return rec
  raw=lzma.decompress(data); rec['decoded_bytes']=len(raw)
  if len(raw)%20: rec['status']='invalid_record_length'; return rec
  entries=list(struct.iter_unpack('>IIIff',raw)); rec.update(status='decoded',ticks=len(entries),time_out_of_hour=sum(not 0<=r[0]<3600000 for r in entries),nonpositive_quotes=sum(r[1]<=0 or r[2]<=0 for r in entries),crossed_quotes=sum(r[1]<r[2] for r in entries),time_reversals=sum(entries[i][0]<entries[i-1][0] for i in range(1,len(entries))))
 except Exception as ex: rec.update(status='error',error=f'{type(ex).__name__}: {ex}')
 return rec
jobs=[(p,d) for p in pairs for d in dates]
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool: rows=list(pool.map(run,jobs))
out={'purpose':'Probe raw synchronized bid/ask availability and structural integrity only. No signal, returns, strategy or 2026 holdout.','selection':'All nine non-USD G10 currencies against USD in FundedNext public symbol list; arbitrary fixed Wednesday 08 UTC hours in 2015 and 2025; these are not a selected universe or intended strategy rebalance times.','format':'Dukascopy hourly tick BI5, big-endian >IIIff: offset milliseconds, ask integer, bid integer, ask volume, bid volume. Zero-based month in URL.','limitations':'Two hours cannot establish continuous historical coverage, quote timeliness for any chosen rebalance, historical executable retail costs, or order fills.','results':rows}
Path('/data/analysis/fx_weekly_feasibility/probe.json').write_text(json.dumps(out,indent=2))
for r in rows: print(r['pair'],r['hour_utc'],r['status'],r.get('ticks'),r.get('crossed_quotes'),r.get('error',''))
