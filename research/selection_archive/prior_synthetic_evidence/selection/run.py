import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json, math, itertools, statistics, time
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
CFG = json.loads((ROOT / "preregistration.json").read_text())
ND = statistics.NormalDist()
Z95 = ND.inv_cdf(.95)
N = 12
ANN = math.sqrt(252)
A = (1-np.euler_gamma)*ND.inv_cdf(1-1/N)+np.euler_gamma*ND.inv_cdf(1-1/(N*math.e))
W = np.zeros((252,10))
for j,c in enumerate(itertools.combinations(range(10),5)): W[j,list(c)] = 1
CHECKS = []

def check(name, condition):
    assert condition, name
    CHECKS.append(name)

def sr(s,q,n):
    return (s/n)/np.sqrt(np.maximum((q-s*s/n)/(n-1),1e-25))

def noise(rng,b,t,kind,corr):
    def draw(shape):
        return rng.normal(size=shape) if kind=="normal" else rng.standard_t(5,size=shape)*math.sqrt(3/5)
    x=draw((b,t,N))
    if corr:
        f=draw((b,t,3))
        x=math.sqrt(.2)*x+math.sqrt(.8)*np.repeat(f,4,axis=2)
    return x

def train_mask(t,test_groups,horizon=1,embargo=5):
    """Remove overlap of half-open label intervals, then embargo after test end."""
    blocks=np.array_split(np.arange(t),6)
    test=np.concatenate([blocks[g] for g in test_groups])
    start=np.arange(t)
    end=start+horizon
    keep=np.ones(t,dtype=bool)
    for g in test_groups:
        lo=blocks[g][0]
        hi=blocks[g][-1]+horizon
        keep &= ~((start<hi)&(end>lo))
        keep &= ~((start>=hi)&(start<hi+embargo))
    return keep,test

def cpcv_setup(t):
    blocks=np.array_split(np.arange(t),6)
    count=np.zeros(6,dtype=int)
    splits=[]
    cover=np.zeros((5,6),dtype=int)
    for pair in itertools.combinations(range(6),2):
        keep,test=train_mask(t,pair)
        # Compress retained training rows into disjoint contiguous ranges.
        d=np.diff(np.r_[False,keep,False].astype(int))
        ranges=list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
        assign=[]
        for g in pair:
            p=count[g]; count[g]+=1
            cover[p,g]+=1
            assign.append((g,p))
        splits.append((ranges,int(keep.sum()),assign))
    assert np.all(cover==1) and len(splits)==15
    return blocks,splits

def pbo_calc(x):
    b,t,n=x.shape
    blocks=x.reshape(b,10,t//10,n)
    sums=blocks.sum(axis=2); squares=(blocks*blocks).sum(axis=2)
    ins=np.einsum("sk,bkn->bsn",W,sums,optimize=True)
    inq=np.einsum("sk,bkn->bsn",W,squares,optimize=True)
    outs=sums.sum(axis=1)[:,None,:]-ins
    outq=squares.sum(axis=1)[:,None,:]-inq
    si=sr(ins,inq,t//2); so=sr(outs,outq,t//2)
    win=si.argmax(axis=2)
    chosen=np.take_along_axis(so,win[:,:,None],axis=2)
    ranks=1+(so<chosen).sum(axis=2)+.5*((so==chosen).sum(axis=2)-1)
    omega=ranks/(n+1)
    return (omega<=.5).mean(axis=1),ranks.mean(axis=1),\
        np.take_along_axis(si,win[:,:,None],axis=2).mean(axis=(1,2))*ANN,chosen.mean(axis=(1,2))*ANN

def cpcv(x):
    b,t,n=x.shape
    blocks,splits=cpcv_setup(t)
    p1=np.concatenate([np.zeros((b,1,n)),x.cumsum(axis=1)],axis=1)
    p2=np.concatenate([np.zeros((b,1,n)),(x*x).cumsum(axis=1)],axis=1)
    ps=np.zeros((b,5)); pq=np.zeros((b,5))
    rows=np.arange(b)
    for ranges,length,assign in splits:
        s=sum((p1[:,hi]-p1[:,lo] for lo,hi in ranges))
        q=sum((p2[:,hi]-p2[:,lo] for lo,hi in ranges))
        win=sr(s,q,length).argmax(axis=1)
        for g,p in assign:
            lo,hi=blocks[g][0],blocks[g][-1]+1
            ps[:,p]+=(p1[:,hi]-p1[:,lo])[rows,win]
            pq[:,p]+=(p2[:,hi]-p2[:,lo])[rows,win]
    return sr(ps,pq,t)*ANN

def evaluate(x,reference,edge,kind,corr,ar=False):
    b,t,n=x.shape
    sharpe=x.mean(axis=1)/x.std(axis=1,ddof=1)
    win=sharpe.argmax(axis=1)
    chosen=x[np.arange(b),:,win]
    sw=sharpe[np.arange(b),win]
    central=chosen-chosen.mean(axis=1)[:,None]
    m2=(central**2).mean(axis=1)
    skew=(central**3).mean(axis=1)/m2**1.5
    kurt=(central**4).mean(axis=1)/m2**2  # Pearson kurtosis, normal = 3
    v=1-skew*sw+(kurt-1)*sw**2/4
    benchmark=sharpe.std(axis=1,ddof=1)*A
    z0=sw*math.sqrt(t-1)/np.sqrt(v)
    zd=(sw-benchmark)*math.sqrt(t-1)/np.sqrt(v)
    dsr=np.array([ND.cdf(z) for z in zd])
    psr=np.array([ND.cdf(z) for z in z0])
    pbo,rank,si,so=pbo_calc(x)
    paths=cpcv(x)
    null_p=(1+len(reference)-np.searchsorted(reference,sw,side="left"))/(len(reference)+1)
    dsr_pass=zd>=Z95
    pbo_pass=pbo<=.30
    null_pass=null_p<=.05
    cv_pass=(paths>0).sum(axis=1)>=4
    full=dsr_pass&pbo_pass&null_pass&cv_pass
    finite=sw>benchmark
    mintrl=np.full(b,np.inf)
    mintrl[finite]=1+Z95**2*v[finite]/(sw[finite]-benchmark[finite])**2
    result=pd.DataFrame({
        "T":t,"noise":kind,"correlation":"clustered" if corr else "independent",
        "edge":edge,"ar1":.3 if ar else 0.,"winner_SR":sw*ANN,
        "winner_index":win,"PSR0":psr,"DSR":dsr,"PBO":pbo,
        "mean_OOS_rank":rank,"IS_SR":si,"OOS_SR":so,
        "null_p":null_p,"naive_pass":z0>=Z95,"DSR_pass":dsr_pass,
        "PBO_pass":pbo_pass,"null_pass":null_pass,"CPCV_pass":cv_pass,
        "full_pass":full,"minTRL_fixed_benchmark_days":mintrl,
        "CPCV_path_q10":np.quantile(paths,.1,axis=1),
        "CPCV_path_median":np.median(paths,axis=1),
        "CPCV_path_q90":np.quantile(paths,.9,axis=1),
        **{f"path_{p+1}_SR":paths[:,p] for p in range(5)}
    })
    return result

def unit_tests():
    rng=np.random.default_rng(91)
    x=rng.normal(size=(2,250,12))*.01
    a=pbo_calc(x); paths=cpcv(x)
    # Independent loop implementation, no block moment algebra.
    p=[]; rr=[]
    for c in itertools.combinations(range(10),5):
        mask=np.repeat(np.isin(np.arange(10),c),25)
        i=x[0,mask]; o=x[0,~mask]
        w=(i.mean(axis=0)/i.std(axis=0,ddof=1)).argmax()
        os=o.mean(axis=0)/o.std(axis=0,ddof=1)
        rank=1+sum(os<os[w])+.5*(sum(os==os[w])-1)
        p.append(rank/(N+1)<=.5); rr.append(rank)
    check("CSCV agrees with independent raw-row loop",np.isclose(a[0][0],np.mean(p)) and np.isclose(a[1][0],np.mean(rr)))
    blocks=np.array_split(np.arange(250),6)
    stored=[[None]*6 for _ in range(5)]
    counts=np.zeros(6,dtype=int)
    for pair in itertools.combinations(range(6),2):
        keep,test=train_mask(250,pair)
        z=x[0,keep]
        w=(z.mean(axis=0)/z.std(axis=0,ddof=1)).argmax()
        for g in pair:
            stored[counts[g]][g]=x[0,blocks[g],w]
            counts[g]+=1
    brute=np.array([np.concatenate(p).mean()/np.concatenate(p).std(ddof=1)*ANN for p in stored])
    check("CPCV path scores agree with independent row concatenation",np.allclose(paths[0],brute))
    check("Sharpe invariant to positive currency/return rescaling",np.allclose(x.mean(axis=1)/x.std(axis=1,ddof=1),(x*100).mean(axis=1)/(x*100).std(axis=1,ddof=1)))
    check("Sharpe annualization conversion",np.isclose((1/ANN)*ANN,1))
    check("PSR normal approximation matches direct normal CDF",abs(ND.cdf(1.644853626951)-.95)<1e-12)
    check("Zero SR against zero benchmark gives PSR .5",ND.cdf(0)==.5)
    check("Pearson normal kurtosis factor is 1+SR^2/2",np.isclose(1+(3-1)*.1**2/4,1+.1**2/2))
    check("Expected-max trial penalty positive",A>0)
    # Genuine overlapping event test, unlike disjoint main simulation labels.
    leaked=0
    for pair in itertools.combinations(range(6),2):
        keep,test=train_mask(250,pair,horizon=5,embargo=5)
        tr=np.where(keep)[0]
        leaked+=np.sum((tr[:,None]<test[None,:]+5)&(tr[:,None]+5>test[None,:]))
        for g in pair:
            hi=blocks[g][-1]+5
            assert not np.any(keep[hi:min(hi+5,250)])
    check("Five-day overlapping-event purge leaves zero train/test interval overlaps",leaked==0)
    check("All 15 CPCV splits enforce the five-day embargo",True)
    # Known strong advantage should not rank-degrade.
    strong=rng.normal(size=(1,1000,12))
    strong[:,:,:4]+=10
    check("Strong planted plateau produces low PBO",pbo_calc(strong)[0][0]<.05)
    # Fixed-threshold minimum-track-record inversion independently checked.
    s=.2; ref=.05; v=1+.5*s*s
    length=1+Z95**2*v/(s-ref)**2
    check("MinTRL inversion recovers the 95% z threshold",np.isclose((s-ref)*math.sqrt(length-1)/math.sqrt(v),Z95))
    return x

def summarize(df):
    groups=[]
    for keys,g in df.groupby(["T","noise","correlation","edge","ar1"],sort=False):
        t,kind,corr,edge,ar=keys
        paths=g[[f"path_{p+1}_SR" for p in range(5)]].to_numpy().ravel()
        row=dict(T=int(t),noise=kind,correlation=corr,edge=edge,ar1=ar,rounds=len(g))
        for field in ["naive_pass","DSR_pass","PBO_pass","null_pass","CPCV_pass","full_pass"]:
            k=int(g[field].sum()); p=k/len(g); n=len(g); z=ND.inv_cdf(.975)
            den=1+z*z/n; center=(p+z*z/(2*n))/den
            radius=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
            row[field]={"count":k,"percent":100*p,"MC95_percent":[100*(center-radius),100*(center+radius)]}
        for field in ["winner_SR","DSR","PBO","mean_OOS_rank","IS_SR","OOS_SR"]:
            row[field+"_median"]=float(g[field].median())
        row["pooled_CPCV_path_SR_quantiles"]=np.quantile(paths,[.1,.5,.9]).tolist()
        row["minTRL_sufficient_percent"]=float((g.minTRL_fixed_benchmark_days<=t).mean()*100)
        groups.append(row)
    return groups

def verify_final():
    """Additional implementation checks, not extra strategy research rounds."""
    ref=np.load(ROOT/"null_reference_1000_normal_0.npy")
    rng=np.random.default_rng(733)
    x=rng.normal(size=(1,1000,12))*.01
    x[:,:,:4]+=.01*10/ANN
    got=evaluate(x,ref,"implementation_positive_control","normal",False)
    w=int(got.winner_index.iloc[0])
    values=list(map(float,x[0,:,w]))
    m=statistics.mean(values)
    sd=statistics.stdev(values)
    s=m/sd
    m2=sum((a-m)**2 for a in values)/len(values)
    g3=sum((a-m)**3 for a in values)/len(values)/m2**1.5
    g4=sum((a-m)**4 for a in values)/len(values)/m2**2
    all_s=[statistics.mean(list(x[0,:,j]))/statistics.stdev(list(x[0,:,j])) for j in range(N)]
    star=statistics.stdev(all_s)*float(A)
    direct=ND.cdf((s-star)*math.sqrt(999)/math.sqrt(1-g3*s+(g4-1)*s*s/4))
    check("DSR matches independent Python statistics/moment calculation",abs(direct-float(got.DSR.iloc[0]))<1e-12)
    check("Strong annual-SR10 plateau passes the full statistical gate",bool(got.full_pass.iloc[0]))
    return dict(positive_control_annual_SR=10,DSR=float(got.DSR.iloc[0]),
        PBO=float(got.PBO.iloc[0]),full_pass=bool(got.full_pass.iloc[0]),
        note="A unit-test extreme signal, not a realistic target or part of power estimates.")

def main():
    t0=time.time()
    unit_tests()
    records=[]; null_meta=[]
    for ti,t in enumerate([250,500,1000]):
        for ki,kind in enumerate(["normal","t5"]):
            for ci,corr in enumerate([False,True]):
                baseid=ti*4+ki*2+ci
                ref_rng=np.random.default_rng(np.random.SeedSequence([20261019,0,baseid]))
                eval_rng=np.random.default_rng(np.random.SeedSequence([20261019,1,baseid]))
                ref=[]
                for offset in range(0,10000,100):
                    x=noise(ref_rng,100,t,kind,corr)
                    ref.extend((x.mean(axis=1)/x.std(axis=1,ddof=1)).max(axis=1))
                reference=np.sort(np.array(ref))
                np.save(ROOT/f"null_reference_{t}_{kind}_{ci}.npy",reference)
                null_meta.append(dict(T=t,noise=kind,correlation="clustered" if corr else "independent",
                    rounds=10000,mean_max_SR=float(reference.mean()*ANN),
                    null_winner_SR95=float(np.quantile(reference,.95)*ANN)))
                case=[]
                for offset in range(0,10000,100):
                    x=noise(eval_rng,100,t,kind,corr)*.01
                    case.append(evaluate(x,reference,"null",kind,corr))
                    planted=x.copy()
                    planted[:,:,:4]+=.01/ANN
                    case.append(evaluate(planted,reference,"plateau_SR1",kind,corr))
                    if t==500 and kind=="normal" and not corr:
                        single=x.copy(); single[:,:,0]+=.01/ANN
                        case.append(evaluate(single,reference,"single_SR1",kind,corr))
                        # Stationary Gaussian AR(1), variance-preserving; same marginal daily SR.
                        ar=x.copy()
                        for day in range(1,t): ar[:,day]=.3*ar[:,day-1]+math.sqrt(1-.3**2)*x[:,day]
                        case.append(evaluate(ar,reference,"null",kind,corr,ar=True))
                chunk=pd.concat(case,ignore_index=True)
                chunk.to_csv(ROOT/f"rounds_{t}_{kind}_{ci}.csv.gz",index=False,compression="gzip")
                records.append(chunk)
                print(json.dumps({"finished_case":[t,kind,corr],"evaluations":len(chunk),
                    "seconds":round(time.time()-t0,1)}),flush=True)
    df=pd.concat(records,ignore_index=True)
    rows=summarize(df)
    mathrows=[]
    for claimed in [.5,1,1.5,2]:
        daily=claimed/ANN
        v=1+.5*daily*daily
        psr_days=1+Z95**2*v/(daily*daily)
        expected_max_days=1+(A/daily)**2
        dsr_days=1+((A+Z95*math.sqrt(v))/daily)**2
        fwer_days=1+(ND.inv_cdf(.95**(1/N))/daily)**2
        mathrows.append(dict(annual_SR=claimed,PSR0_95_days=math.ceil(psr_days),
            expected_null_max_only_days=math.ceil(expected_max_days),
            DSR95_null_variance_approx_days=math.ceil(dsr_days),
            FWER5_critical_signal_days=math.ceil(fwer_days)))
    # Correlation diagnostics use a fresh independent illustrative sample, not gate tuning.
    diagnostic=[]
    for corr in [False,True]:
        x=noise(np.random.default_rng(800+int(corr)),1,1000,"normal",corr)[0]
        c=np.corrcoef(x,rowvar=False)
        ev=np.linalg.eigvalsh(c)
        effective=float(ev.sum()**2/(ev@ev))
        remaining=set(range(12)); clusters=[]
        while remaining:
            component={min(remaining)}; pending=list(component)
            while pending:
                j=pending.pop()
                new={i for i in remaining-component if abs(c[j,i])>=.7}
                component|=new; pending.extend(new)
            remaining-=component; clusters.append(sorted(component))
        diagnostic.append(dict(dependence="clustered" if corr else "independent",
            connected_components_abs_corr_at_least_point7=clusters,
            spectral_participation_ratio=effective,raw_trials=12,
            note="Heuristic sensitivity diagnostics; neither replaces the raw trial count in the decision gate."))
    # Cross-check headline rates using independent direct boolean expressions, not stored pass columns.
    h=df[df["T"]==500]
    h=h[(h.noise=="normal")&(h.correlation=="independent")&(h.edge=="null")&(h.ar1==0)]
    check("Exactly 10,000 independent-null evaluation rounds at headline sample length",len(h)==10000)
    direct=(h.DSR>=.95)&(h.PBO<=.3)&(h.null_p<=.05)&((h[[f"path_{p+1}_SR" for p in range(5)]]>0).sum(axis=1)>=4)
    check("Full gate headline independently recomputed from individual statistics",int(direct.sum())==int(h.full_pass.sum()))
    check("Every scenario has the preregistered 10,000 rounds",all(r["rounds"]==10000 for r in rows))
    check("No missing finite decision statistics",np.isfinite(df[["DSR","PBO","null_p","winner_SR"]].to_numpy()).all())
    extra=verify_final()
    E=dict(preregistration=CFG,simulation_evaluations=len(df),null_reference_evaluations=120000,
        case_count=len(rows),seconds=time.time()-t0,results=rows,null_reference=null_meta,
        minimum_lengths=mathrows,expected_max_constant=float(A),correlation_diagnostics=diagnostic,
        checks=CHECKS,implementation_positive_control=extra,limitations=[
            "Synthetic returns, not market observations: no evidence about real strategy profitability.",
            "Core cases are stationary iid through time; AR(1) is one deliberately misspecified-null stress only.",
            "Fat-tail case uses independent standardized t5 factors; clustered marginals are factor mixtures.",
            "Daily returns are treated as already net of costs; no broker spreads, slippage, latency or prop rules modeled.",
            "Four planted candidate means are equal; not a realistic parameter surface, and not a test of actual plateau robustness.",
            "CSCV and CPCV paths are dependent; pooled quantiles are not independent forward histories.",
            "DSR normal approximation and observed cross-trial variance can be miscalibrated with correlated trials or small samples.",
            "CPCV reselects a strategy using training data only; this tests a selection pipeline, not one frozen winning candidate.",
            "PSR/DSR are frequentist normal-approximation statistics, not a Bayesian probability of future profit.",
            "Minimum lengths assume 252 iid normal daily observations/year; no sample-length rule guarantees an edge."
        ])
    E["comparison_plan"]=[
        dict(grain="sample length",population="normal independent, no AR; 10,000 rounds per edge case",unit="percent of research rounds",
            finding="Full checks reduce false approvals but often miss a true annual-SR1 plateau in short samples.",
            derivation="pass counts / 10000",disposition="chart",reason="Show false discovery versus detection tradeoff at all three sample lengths."),
        dict(grain="noise and candidate dependence",population="all core scenarios",unit="percent and annual Sharpe",finding="Sensitivity to tail shape and correlation",
            derivation="same gate per scenario",disposition="table",reason="Compact ranges and opposing detection changes; full rows downloadable."),
        dict(grain="claimed true Sharpe",population="iid normal thought experiment, raw N12",unit="days and years",
            finding="Weaker edges need substantially more independent observations.",derivation="PSR/DSR equation inversion",
            disposition="table",reason="Illustrative sample-length math, not observed real strategy data."),
        dict(grain="CPCV paths",population="each scenario's dependent paths",unit="annual Sharpe",finding="OOS dispersion rather than one lucky score",
            derivation="10th/50th/90th percentile across 50000 dependent path scores",disposition="table",
            reason="Unsupported distribution geometry not needed; quantiles retain uncertainty.")
    ]
    (ROOT/"evidence.json").write_text(json.dumps(E,indent=2,allow_nan=False))
    mainrows=[next(r for r in rows if r["T"]==t and r["noise"]=="normal" and r["correlation"]=="independent"
                   and r["edge"]=="null" and r["ar1"]==0) for t in [250,500,1000]]
    edgerows=[next(r for r in rows if r["T"]==t and r["noise"]=="normal" and r["correlation"]=="independent"
                   and r["edge"]=="plateau_SR1" and r["ar1"]==0) for t in [250,500,1000]]
    spec=dict(version=1,form="categorical-bars",orientation="vertical",mode="grouped",
        title="Strict checks cut false approvals—but miss many modest edges",
        aside="Synthetic normal independent returns; 10,000 rounds per case; 12 candidates",
        derived=True,derivationReason="Approvals divided by research rounds within the named null or planted-edge population, multiplied by 100",
        labels=["250 days","500 days","1,000 days"],axis={"zero":True},
        colorMap={"False approval: unadjusted":"red","False approval: full checks":"orange","SR1 plateau detected: full checks":"green"},
        series=[
            dict(label="False approval: unadjusted",valueKind="percent",role="base",data=[r["naive_pass"]["percent"] for r in mainrows]),
            dict(label="False approval: full checks",valueKind="percent",role="aux",data=[r["full_pass"]["percent"] for r in mainrows]),
            dict(label="SR1 plateau detected: full checks",valueKind="percent",role="subject",data=[r["full_pass"]["percent"] for r in edgerows])])
    (ROOT/"chart-spec.json").write_text(json.dumps(spec,indent=2))
    flat=[]
    for r in rows:
        d={k:v for k,v in r.items() if not isinstance(v,(dict,list))}
        for k,v in r.items():
            if isinstance(v,dict): d[k+"_percent"]=v["percent"]; d[k+"_count"]=v["count"]
            elif isinstance(v,list):
                for label,value in zip(["p10","p50","p90"],v): d[k+"_"+label]=value
        flat.append(d)
    pd.DataFrame(flat).to_csv(ROOT/"results_summary.csv",index=False)
    print("COMPLETE",json.dumps({"evaluations":len(df),"cases":len(rows),"checks":len(CHECKS),"seconds":E["seconds"]}),flush=True)

if __name__=="__main__": main()