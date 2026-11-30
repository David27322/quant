#!/usr/bin/env python3
"""Independent synthetic validation of a prechosen 12-block one-sided t gate, no market data."""
import json, numpy as np
from pathlib import Path
n=623; nblocks=12; seed=20261108; N=20000; batch=1000; sd=40.; critical=1.795884819; rng=np.random.default_rng(seed)
# Use all observations; equal-weighted block means, 11 of length 52, final 51.
bounds=np.r_[0,np.cumsum([len(x) for x in np.array_split(np.arange(n),nblocks)])]; results=[]
for rho,kind in ((0.,'normal'),(.3,'normal'),(.6,'normal'),(.9,'normal'),(.6,'student_t3')):
 counts={str(mu):{'reject_zero':0,'pass_both':0} for mu in (0.,5.,10.)}
 for _ in range(N//batch):
  T=n+300
  z=rng.standard_normal((batch,T)) if kind=='normal' else rng.standard_t(3,size=(batch,T))/np.sqrt(3)
  x=np.empty((batch,T)); x[:,0]=z[:,0]
  for t in range(1,T): x[:,t]=rho*x[:,t-1]+np.sqrt(1-rho*rho)*z[:,t]
  x=x[:,300:]*sd
  b=np.column_stack([x[:,bounds[i]:bounds[i+1]].mean(axis=1) for i in range(nblocks)])
  se=b.std(axis=1,ddof=1)/np.sqrt(nblocks)
  for mu in (0.,5.,10.):
   mean=b.mean(axis=1)+mu; lower=mean-critical*se
   counts[str(mu)]['reject_zero']+=int((lower>0).sum())
   counts[str(mu)]['pass_both']+=int(((lower>0)&(mean>=5)).sum())
 for a in counts.values():
  for key in a: a[key]/=N
 results.append({'rho':rho,'innovation':kind,'results':counts})
out={'purpose':'Independent synthetic model check, not historical strategy','seed':seed,'replications':N,'sample_weeks':n,'blocks':12,'block_lengths':[int(x) for x in np.diff(bounds)],'statistic':'equal-weighted 12 contiguous-block means; one-sided t_11 lower bound > 0 plus mean >= 5 for combined gate','critical_95_t_df11':critical,'marginal_weekly_sd_usd':sd,'burn_in':300,'models':results,'qualification':'Correlation and distributions assumed, not estimated. Block means can be dependent; nonstationarity, tails beyond t3, long-memory, selection and cost error are not validated. Monte Carlo SE near 5% is about 0.00154.'}
Path('/data/analysis/fx_design/independent_validation.json').write_text(json.dumps(out,indent=2)); print(json.dumps(results))
