"""Step 8. Daily heat-illness visits by county and age group, 2011-2024. Writes results/illness.csv, illness_by_temperature.csv, illness_rates.csv, hottest_village.csv."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, pyfixest as pf
from common import ROOT, DERIVED, RESULTS
AGES = ["19-64", "00-12", "13-18", "65-74", "75+"]
h = pd.read_csv(f"{DERIVED}/heat_county_day.csv", parse_dates=["date"])
v = pd.read_csv(f"{ROOT}/data/raw/heat_illness_visits.csv", parse_dates=["date"])
panel = pd.read_csv(f"{DERIVED}/panel_year.csv"); one = panel[panel.year == 2018]
pop = pd.read_csv(f"{DERIVED}/pop_age_township.csv"); pop = pop[pop.key.isin(one.key)].assign(county=lambda x: x.key.str.split("|").str[0])
pop = pop.groupby(["county", "year"])[AGES].sum().stack().rename("pop").reset_index().rename(columns={"level_2": "age"})
h = h.sort_values(["county", "date"]); h["next2w"] = h.groupby("county").share35.shift(-14)
x = h.merge(pd.DataFrame({"age": AGES}), how="cross").merge(v, on=["date", "county", "age"], how="left").fillna({"visits": 0})
x["year"], x["month"] = x.date.dt.year, x.date.dt.month
x = x.merge(pop, on=["county", "year", "age"]); assert len(x) == 20 * 5 * (365 * 14 + 4)
print("visits used:", int(x.visits.sum()), "of", v.visits.sum(), "(rest: Kinmen and Lienchiang)")
w = lambda c: one.groupby("county").apply(lambda q: np.average(q[c], weights=q["pop"]))
inc, age65 = w("inc_c"), w("age65") * 100
x["inc"], x["a65"] = x.county.map(inc - inc.mean()), x.county.map(age65 - age65.mean())
# descriptive rates per million residents and day
b = pd.cut(x.tmax, [-9, 24, 26, 28, 30, 31, 32, 33, 34, 35, 36, 45], labels=["<24", "24-26", "26-28", "28-30", "30-31", "31-32", "32-33", "33-34", "34-35", "35-36", "36+"], right=False)
g = x.assign(bin=b, grp=x.age.map({"00-12": "under 19", "13-18": "under 19"}).fillna(x.age)).groupby(["bin", "grp"])[["visits", "pop"]].sum()
(1e6 * g.visits / g["pop"]).unstack().join(1e6 * x.groupby(b).visits.sum().div(x.groupby(b)["pop"].sum()).rename("all")).to_csv(f"{RESULTS}/illness_by_temperature.csv")
r = x.assign(hot=np.where(x.tmax >= 35, "hot", "other")).groupby(["age", "hot"])[["visits", "pop"]].sum(); r = (1e6 * r.visits / r["pop"]).unstack(); r["ratio"] = r.hot / r.other; r["extra"] = r.hot - r.other
r.to_csv(f"{RESULTS}/illness_rates.csv"); print(r.round(2))
# how hot is the hottest village of a county when the county average has a given value? and how many visits come before any village is hot?
z = x.groupby(["county", "date"]).agg(visits=("visits", "sum"), tmax=("tmax", "first"), top=("tmax_top", "first")).reset_index(); T = z.visits.sum()
k = [("hottest village, mean (C), April to October, county average %d to %d" % (a, a + 1), z.top[z.tmax.ge(a) & z.tmax.lt(a + 1) & z.date.dt.month.between(4, 10)].mean()) for a in range(30, 36)]
k += [("share of visits on days with a county average of %d or more" % a, z.visits[z.tmax >= a].sum() / T) for a in range(31, 37)]
k += [("share of visits on days when at least one village has %d or more" % a, z.visits[z.top >= a].sum() / T) for a in range(31, 37)]
k = pd.DataFrame(k, columns=["measure", "value"]); k.round(4).to_csv(f"{RESULTS}/hottest_village.csv", index=False); print(k.round(3).to_string())
# models: warm season, April to October
s = x[x.month.between(4, 10)].copy(); s["lp"] = np.log(s["pop"]); s["age"] = pd.Categorical(s.age, AGES)
s["ca"], s["cym"], s["am"], s["ay"], s["dow"], s["cd"] = s.county + s.age.astype(str), s.county + s.date.dt.strftime("%y%m"), s.age.astype(str) + s.month.astype(str), s.age.astype(str) + s.year.astype(str), s.date.dt.dayofweek, s.county + s.date.dt.strftime("%y%m%d")
s["over30"] = (s.tmax - 30).clip(lower=0)
FE, rows = "ca + cym + am + ay + dow", []
def fit(name, rhs, data=s, fe=FE, cl="county"):
    m = pf.fepois(f"visits ~ {rhs} | {fe}", data=data, offset="lp", vcov={"CRV1": cl}); t = m.tidy(); ci = m.confint()
    for k in t.index: rows.append((name, k.replace("C(age)", "").replace("[T.", "[").replace(":[", " x ["), t.loc[k, "Estimate"], np.exp(t.loc[k, "Estimate"]), np.exp(ci.loc[k].iloc[0]), np.exp(ci.loc[k].iloc[1]), t.loc[k, "Pr(>|t|)"], int(m._N)))
A, B = "share35 + share35:C(age)", "share35 + share35:inc + share35:a65"
fit("age", A); fit("age, clustered by date", A, cl="date"); fit("age, degrees above 30", "over30 + over30:C(age)")
fit("age, county x day effects", "share35:C(age)", fe="ca + cd + am + ay")
fit("age, 2011-2017", A, s[s.year <= 2017]); fit("age, 2018-2024", A, s[s.year >= 2018])
fit("placebo: heat two weeks later", A + " + next2w + next2w:C(age)", s.dropna(subset=["next2w"]))
fit("county income and age", B); fit("county income and age, degrees above 30", B.replace("share35", "over30"))
hot = h[h.date.dt.year >= 2015].groupby("county").share35.sum() / 10                       # are hotter counties used to the heat?
s["usual"] = s.county.map((hot - hot.mean()) / 10)                                           # per 10 usual hot days
fit("adaptation", "share35 + share35:usual"); fit("adaptation, without Taipei City", "share35 + share35:usual", s[s.county != "臺北市"]); fit("adaptation, degrees above 30", "over30 + over30:usual")
print("usual hot days per county", hot.round(1).sort_values().to_dict())
for c in sorted(s.county.unique()):
    fit(f"age, without {c}", A, s[s.county != c]); fit(f"county income, without {c}", B, s[s.county != c]); fit(f"county income, degrees, without {c}", B.replace("share35", "over30"), s[s.county != c])
q = pd.DataFrame(rows, columns=["model", "term", "coef", "rr", "lo", "hi", "p", "N"]); q.to_csv(f"{RESULTS}/illness.csv", index=False)
pd.set_option("display.width", 200); print(q[~q.model.str.contains("without")].round(4).to_string())
for t, k in (("age, without", "share35 x [75+]"), ("age, without", "share35 x [65-74]"), ("county income, without", "share35:inc"), ("county income, degrees", "over30:inc")):
    z = q[q.model.str.startswith(t) & q.term.eq(k)]; print(t, k, "RR from %.2f to %.2f, largest p %.4f (%s)" % (z.rr.min(), z.rr.max(), z.p.max(), z.loc[z.p.idxmax(), "model"]))
