#!/usr/bin/env python3
"""Infrastructure and synthetic inference ONLY: no financial strategy signal/return calculations."""
import concurrent.futures, datetime as dt, hashlib, json, lzma, struct, urllib.request
from pathlib import Path
from statistics import NormalDist
import numpy as np
pairs=('EURUSD','GBPUSD','AUDUSD','NZDUSD','USDCAD','USDCHF','USDJPY','USDNOK','USDSEK')
dates=('2014-03-05','2018-03-07','2022-03-02','2025-03-05'); root=Path('/data/raw/fx_design_probe')
def fetch(job):
 p,date,h=job; y,m,d=map(int,date.split('-')); url=f'https://datafeed.dukascopy.com/datafeed/{p}/{y}/{m-1:02}/{d:02}/{h:02}h_ticks.bi5'; o={'pair':p,'date':date,'hour_utc':h,'url':url}
 try:
  path=root/f'{p}_{date}_{h:02}.bi5'
  if path.exists(): raw=path.read_bytes(); o['status_code']='cached_200'
  else:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as f: raw=f.read(); o['status_code']=f.status
   path.write_bytes(raw)
  o['sha256']=hashlib.sha256(raw).hexdigest();o['bytes']=len(raw)
  if not raw: o['status']='empty'; return o
  b=lzma.decompress(raw)
  if len(b)%20: o['status']='bad_length';return o
  r=list(struct.iter_unpack('>IIIff',b)); o.update(status='ok',rows=len(r),bad_time=sum(x[0]>=3600000 for x in r),bad_prices=sum(x[1]<=0 or x[2]<=0 or x[1]<x[2] for x in r),nonmonotone=sum(r[i][0]<r[i-1][0] for i in range(1,len(r))))
  # Merely count simultaneous ticks in signal/execution windows, do not calculate prices or returns.
  o['window_ticks']=sum(3480000<=x[0]<3600000 for x in r) if h==7 else sum(5000<=x[0]<=120000 for x in r)
 except Exception as e: o.update(status='error',error=f'{type(e).__name__}: {e}')
 return o
jobs=[(p,date,h) for date in dates for p in pairs for h in (7,8)]
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex: q=list(ex.map(fetch,jobs))
first=dt.date(2014,1,15); end=dt.date(2025,12,17); n=(end-first).days//7+1
# Fixed eight-week circular block, basic one-sided 95% lower bound.
# Independent synthetic replications. Assumed weekly net P&L N(mean,40^2) or AR(1) with same marginal variance.
rng=np.random.default_rng(20261107); nd=NormalDist(); reps=1000; B=600; block=8; sig=40.; mu=5.; sims=[]
for rho in (0.,0.3,0.6):
 result={}
 for mean in (0.,mu,10.):
  reject=0; both=0
  for i in range(reps):
   z=rng.standard_normal(n); x=np.empty(n); x[0]=z[0]
   for j in range(1,n): x[j]=rho*x[j-1]+np.sqrt(1-rho*rho)*z[j]
   x=mean+sig*x
   starts=rng.integers(0,n,size=(B,(n+block-1)//block)); idx=(starts[:,:,None]+np.arange(block))%n
   bm=x[idx.reshape(B,-1)[:,:n]].mean(axis=1); lo=2*x.mean()-np.quantile(bm,.95)
   reject+=lo>0; both+=lo>0 and x.mean()>=5
  result['mean_'+str(mean)]={'reject_zero':reject/reps,'pass_both':both/reps,'simulation_mc_se_max':(0.25/reps)**0.5}
 # independent exact stationary-AR normal benchmark for probability of lower bound >0, known rho, sigma
 fac=1+2*sum((1-k/n)*rho**k for k in range(1,n)); se=sig*(fac/n)**0.5
 result['analytic_known_variance_se']=se; result['analytic_mde_80pct_1sided_5pct']=(nd.inv_cdf(.95)+nd.inv_cdf(.8))*se; result['analytic_power_mu5']=1-nd.cdf(nd.inv_cdf(.95)-mu/se)
 sims.append({'rho':rho,**result})
# Independent closed-form geometric autocorrelation sum cross-check.
for r in sims:
 rho=r['rho']; L=(1+rho)/(1-rho)-2*rho*(1-rho**n)/(n*(1-rho)**2); assert abs(r['analytic_known_variance_se']-sig*(L/n)**.5)<1e-10
summary={'requested_hours':len(q),'decoded':sum(r['status']=='ok' for r in q),'with_window_tick':sum(r.get('window_ticks',0)>0 for r in q),'bad_time':sum(r.get('bad_time',0) for r in q),'bad_prices':sum(r.get('bad_prices',0) for r in q),'nonmonotone':sum(r.get('nonmonotone',0) for r in q),'errors':[{'pair':r['pair'],'date':r['date'],'hour_utc':r['hour_utc'],'status':r['status'],'error':r.get('error')} for r in q if r['status']!='ok']}
out={'purpose':'No-backtest FX infrastructure probe and synthetic test calibration only; no historical signals, prices or returns inspected.','comparison_plan':'Sample timestamp and quote integrity at fixed dates; synthetic calibration is a diagnostic, not observed strategy performance.','quote_probe_design':'All nine G10-vs-USD pairs, four first March Wednesdays, each 07 and 08 UTC. 07:58–07:59:59.999 signal quote; 08:00:05–08:02 execution quote. UTC; sample not full coverage.','quote_probe_summary':summary,'quote_probe_files':q,'sample_schedule':{'first_decision':str(first),'last_decision':str(end),'last_mark_and_close':'2025-12-24','weeks':n},'synthetic_design':{'n':n,'replications_each':reps,'bootstrap_samples':B,'circular_block_length':block,'seed':20261107,'stationary_marginal_weekly_sd_usd':sig,'alternative_mean_usd':mu,'familywise_note':'one preselected test only; cannot correct unknown past correlated trials','test':'basic 95% one-sided block bootstrap lower bound > 0, with separate >=$5 observed-mean condition','limitation':'stationary Gaussian AR(1), constant known model parameters for generation, ignores fat tails, structural breaks, selection, real quotes, execution and cost error; no proof of actual coverage or power'},'synthetic_results':sims}
Path('/data/analysis/fx_design/feasibility.json').write_text(json.dumps(out,indent=2));print('PROBE',json.dumps(summary)); print('WEEKS',n); print('SYNTHETIC',json.dumps(sims))
