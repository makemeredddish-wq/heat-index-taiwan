"""Step 10. Do the old index and a score with weights from data show where heat illness happens? 20 counties, out of sample.

Old index : township scores averaged over the county, weighted by residents.
New score : heat-illness visits per 100,000 residents and year that weather and age structure predict. For every temperature class
            and age group I take the national visit rate of 2011-2017 and apply it to the days and residents of 2018-2024.
Truth     : reported visits per 100,000 residents and year, 2018-2024.
Writes results/county_check.csv, results/county_check.txt and results/visits_by_temperature.csv.
"""
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from common import ROOT, DERIVED, RESULTS
AGES = ["00-12", "13-18", "19-64", "65-74", "75+"]
BINS = [-9, 24, 26, 28, 30, 31, 32, 33, 34, 35, 36, 45]; LAB = ["<24", "24-26", "26-28", "28-30", "30-31", "31-32", "32-33", "33-34", "34-35", "35-36", "36+"]
h = pd.read_csv(f"{DERIVED}/heat_county_day.csv", parse_dates=["date"]); h["year"] = h.date.dt.year
v = pd.read_csv(f"{ROOT}/data/raw/heat_illness_visits.csv", parse_dates=["date"])
i = pd.read_csv(f"{RESULTS}/index_township.csv"); i["county"] = i.key.str.split("|").str[0]
p = pd.read_csv(f"{DERIVED}/pop_age_township.csv"); p = p[p.key.isin(i.key)].assign(county=lambda x: x.key.str.split("|").str[0])
p = p.groupby(["county", "year"])[AGES].sum().stack().rename("pop").reset_index().rename(columns={"level_2": "age"})
x = h.merge(p, on=["county", "year"]).merge(v, on=["date", "county", "age"], how="left").fillna({"visits": 0})
x["bin"] = pd.cut(x.tmax, BINS, labels=LAB, right=False).astype(str)
t = x.groupby("bin").visits.sum().reindex(LAB); t = pd.DataFrame({"visits": t, "share": t / t.sum(), "cumulated": t.cumsum() / t.sum()}); t.round(4).to_csv(f"{RESULTS}/visits_by_temperature.csv")
early, late = x[x.year <= 2017], x[x.year >= 2018].copy()
r = early.groupby(["bin", "age"])[["visits", "pop"]].sum(); r = (r.visits / r["pop"]).rename("rate").reset_index()
late = late.merge(r, on=["bin", "age"]); late["pred"] = late.rate * late["pop"]
yr = late.drop_duplicates(["county", "year", "age"]).groupby("county")["pop"].sum()          # resident-years
d = pd.DataFrame({"visits": late.groupby("county").visits.sum() / yr * 1e5, "new_score": late.groupby("county").pred.sum() / yr * 1e5})
d["old_index"] = i.groupby("county").apply(lambda q: np.average(q.hvi, weights=q.residents))
d["hot_days"] = h[h.year >= 2018].groupby("county").share35.sum() / 7
d["share65"] = i.groupby("county").apply(lambda q: np.average(q.share65, weights=q.residents)); d["income"] = i.groupby("county").apply(lambda q: np.average(q.income, weights=q.residents))
d["ratio"] = d.visits / d.new_score
e = early.merge(r, on=["bin", "age"]); e["pred"] = e.rate * e["pop"]; e = e.groupby("county")[["visits", "pred"]].sum(); d["ratio_2011_17"] = e.visits / e.pred
d.sort_values("visits", ascending=False).round(4).to_csv(f"{RESULTS}/county_check.csv")
f = lambda a, b, k=d: "rho = %.2f, p = %.3f" % spearmanr(k[a], k[b]); nt = d.drop("臺北市")
L = [f"visits on days with a county maximum of 35 C or more: {t.share[['35-36', '36+']].sum():.3f}; from 31 to 33 C: {t.share[['31-32', '32-33']].sum():.3f}; below 34 C: {t.cumulated['33-34']:.3f}",
     f"visits per 100,000 residents and year 2018-2024: min {d.visits.min():.1f} ({d.visits.idxmin()}), max {d.visits.max():.1f} ({d.visits.idxmax()})",
     f"old index and visits: {f('old_index', 'visits')}; without Taipei {f('old_index', 'visits', nt)}", f"new score and visits: {f('new_score', 'visits')}; without Taipei {f('new_score', 'visits', nt)}",
     f"hot days and visits: {f('hot_days', 'visits')}; share 65+ and visits: {f('share65', 'visits')}; income and visits: {f('income', 'visits')}, without Taipei {f('income', 'visits', nt)}",
     f"observed / predicted visits: min {d.ratio.min():.2f} ({d.ratio.idxmin()}), max {d.ratio.max():.2f} ({d.ratio.idxmax()}); correlation of this ratio 2011-2017 with 2018-2024: {f('ratio_2011_17', 'ratio')}",
     f"this ratio and hot days: {f('hot_days', 'ratio')}; and income: {f('income', 'ratio')}; and the old index: {f('old_index', 'ratio')}"]
open(f"{RESULTS}/county_check.txt", "w").write("\n".join(L)); print("\n".join(L)); print(t.round(3)); print(d.round(2).sort_values("visits").to_string())
