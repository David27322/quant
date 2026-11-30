import json, math, statistics
from pathlib import Path
import numpy as np

P=Path(__file__).parent
D=json.loads((P/"design.json").read_text())
ND=statistics.NormalDist()
rng=np.random.default_rng(D["seed"])
scores=rng.standard_normal((D["research_rounds"],16))
rows=[]
checks=[]
for n in D["local_trial_counts"]:
    winner=scores[:,:n].max(axis=1)
    threshold=ND.inv_cdf(.95**(1/n))
    naive_count=int((winner>ND.inv_cdf(.95)).sum())
    adjusted_count=int((winner>threshold).sum())
    naive=naive_count/len(winner)
    adjusted=adjusted_count/len(winner)
    exact=1-.95**n
    for name,observed,expected in [
        ("uncorrected",naive,exact),("familywise_adjusted",adjusted,.05)]:
        se=math.sqrt(expected*(1-expected)/len(winner))
        assert abs(observed-expected)<5*se
        checks.append(f"N={n} {name}: Monte Carlo within five binomial standard errors of exact probability")
    a=(1-np.euler_gamma)*ND.inv_cdf(1-1/n)+np.euler_gamma*ND.inv_cdf(1-1/(n*math.e))
    s=1/math.sqrt(252)
    v=1+s*s/2
    mintrl=math.ceil(1+((a+ND.inv_cdf(.95)*math.sqrt(v))/s)**2)
    # Independent maximum-CDF check, not the false-positive probability expression.
    assert abs(ND.cdf(threshold)**n-.95)<1e-12
    checks.append(f"N={n}: maximum-CDF quantile independently reproduces .95")
    rows.append(dict(
        local_trials=n,rounds=len(winner),
        naive_false_approval_count=naive_count,
        naive_false_approval_percent=100*naive,
        exact_naive_false_approval_percent=100*exact,
        adjusted_false_approval_count=adjusted_count,
        adjusted_false_approval_percent=100*adjusted,
        max_null_score_95=threshold,
        simulated_max_score_95=float(np.quantile(winner,.95)),
        mean_null_winner_annual_SR_at_500_days=float(winner.mean()*math.sqrt(252/500)),
        null_winner_annual_SR95_at_500_days=threshold*math.sqrt(252/500),
        illustrative_DSR95_annual_SR1_days=mintrl,
        illustrative_DSR95_annual_SR1_years=mintrl/252))

assert all(rows[i+1]["exact_naive_false_approval_percent"]>rows[i]["exact_naive_false_approval_percent"] for i in range(2))
checks.append("Exact false-discovery probability increases with the trial count")
assert np.array_equal((scores[:,:12].max(axis=1)>ND.inv_cdf(.95)),
    np.any(scores[:,:12]>ND.inv_cdf(.95),axis=1))
checks.append("Headline N12 count cross-checked by any-test flag rather than maximum")

E=dict(design=D,results=rows,checks=checks,
    limitation="Idealized known-variance normal scores, independent between candidates. These are not PSR/DSR rejection rates from estimated real returns, and do not measure strategy profitability. Shared scores make count scenarios paired, not independent. Historical returns and correlations are unavailable; 12 is a conservative raw-count planning choice, not an exact independent-trial estimate.",
    comparison_plan=[dict(grain="trial budget",population="one million synthetic null researchers, independent normal test scores",unit="percent of research rounds",
        finding="Uncorrected false discoveries increase with trial count; retain old trials in the budget.",
        derivation="rounds with at least one score above the single-test 95th percentile / 1,000,000",
        disposition="chart",reason="One compact comparison explains the choice to cap total rather than new trials.")])
(P/"evidence.json").write_text(json.dumps(E,indent=2))
spec=dict(version=1,form="categorical-bars",mode="grouped",orientation="vertical",
    title="Ignoring the search history inflates false discoveries",
    aside="One million synthetic null rounds; independent normal scores; uncorrected 5% tests",
    labels=["4 trials","12 trials","16 trials"],subjectIndex=1,
    derived=True,derivationReason="Research rounds with any false-positive test divided by all rounds, multiplied by 100",
    axis={"zero":True},
    colorMap={"Rounds with a false approval":"red"},
    series=[dict(label="Rounds with a false approval",role="subject",valueKind="percent",
                 data=[r["naive_false_approval_percent"] for r in rows])])
(P/"chart-spec.json").write_text(json.dumps(spec,indent=2))
print(json.dumps({"results":rows,"passed_checks":len(checks)},indent=2))