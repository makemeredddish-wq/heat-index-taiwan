"""Step 4. Main models, placebo and robustness checks on the township x year panel. Writes results/models.csv and results/effects_by_income.csv."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, pyfixest as pf
from common import DERIVED, RESULTS
d = pd.read_csv(f"{DERIVED}/panel_year.csv")
d["cy"] = d.county + d.year.astype(str); d["yr"] = d.year.astype(str)
d["inc_t"], d["age_t"] = d.inc_c * d.t, d.age_c * d.t
one = d.drop_duplicates("key").set_index("key")
d["rain_c"] = d.rain - d.groupby("key").rain.transform("mean")
BASE = "h35 + h35:age_c + h35:inc_c + c15 + sh65"
TREND = BASE + " + inc_t + age_t"
rows = []
def fit(name, rhs, data=d, fe="key + year", vcov={"CRV1": "key"}):
    m = pf.fepois(f"deaths ~ {rhs} | {fe}", data=data, offset="lpop", vcov=vcov)
    t = m.tidy(); ci = m.confint()
    for v in t.index:
        if v.startswith(("h3", "rain")) or "rain" in v: rows.append((name, v, t.loc[v, "Estimate"], t.loc[v, "Std. Error"], t.loc[v, "Pr(>|t|)"], ci.loc[v].iloc[0], ci.loc[v].iloc[1], int(m._N)))
    return m
def effects(m, name, h="h35"):
    b, V, n, out = m.coef(), np.asarray(m._vcov), list(m.coef().index), []
    for q in (.1, .25, .5, .75, .9):
        x = np.zeros(len(n)); x[n.index(h)] = 1; x[n.index(f"{h}:inc_c")] = one.inc_c.quantile(q)
        e, s = x @ b.values, np.sqrt(x @ V @ x)
        out.append((name, q, one.income2024.quantile(q), 100 * e, 100 * (e - 1.96 * s), 100 * (e + 1.96 * s)))
    return out

if __name__ == "__main__":
    fit("1 average effect", "h35 + c15 + sh65")
    fit("average effect, without Taipei City", "h35 + c15 + sh65", d[d.county != "臺北市"])
    m2 = fit("2 proposal model", BASE)
    m3 = fit("3 with trends", TREND)
    fit("4 county x year", TREND.replace(" + c15", ""), fe="key + cy")
    eff = effects(m2, "proposal") + effects(m3, "trends")
    L = d.dropna(subset=["h35_next"])
    fit("placebo, proposal model", BASE + " + h35_next + h35_next:inc_c + h35_next:age_c", L)
    fit("placebo, with trends", TREND + " + h35_next + h35_next:inc_c + h35_next:age_c", L)
    # checks on the model with trends
    fit("no Taipei City", TREND, d[d.county != "臺北市"])
    fit("no top income tenth", TREND, d[d.income < one.income.quantile(.9)])
    fit("no 38 far townships", TREND, d[d.station_km <= 15]); print("far townships", (one.station_km > 15).sum())
    fit("no 2024", TREND, d[d.year < 2024])
    fit("2007-2019", TREND, d[d.year < 2020])
    fit("no 2009 (Morakot)", TREND, d[d.year != 2009])
    fit("33 C", TREND.replace("h35", "h33"))
    fit("population-weighted hot days", TREND.replace("h35", "h35_pw"))
    fit("age structure 75+, 85+", TREND + " + s75 + s85")
    fit("rainfall", TREND + " + rain_c + rain_c:inc_c + rain_c:age_c")
    fit("income 2024 only", TREND.replace("inc_c", "inc24_c").replace("inc_t", "inc24_t"), d.assign(inc24_t=d.inc24_c * d.t))
    fit("quadratic trends", TREND + " + inc_t2 + age_t2", d.assign(inc_t2=d.inc_t * d.t, age_t2=d.age_t * d.t))
    fit("income x year, age x year", BASE + " + i(yr, inc_c, ref='2007') + i(yr, age_c, ref='2007')")
    fit("clustered by county", TREND, vcov={"CRV1": "county"})
    fit("clustered by township and year", TREND, vcov={"CRV1": "key+year"})
    # income fifths instead of a straight line
    d["iq"] = d.key.map(pd.qcut(one.inc_c, 5, labels=False) + 1)
    f5 = fit("income fifths", "h35:C(iq) + h35:age_c + c15 + sh65 + inc_t + age_t")
    # H4: vulnerability fifths, equal weights of standardised age and income, heat left out
    z = lambda x: (x - x.mean()) / x.std()
    one["vuln"] = z(one.age65) - z(one.inc_c); d["vq"] = d.key.map(pd.qcut(one.vuln, 5, labels=False) + 1)
    d["vuln_c"] = d.key.map(z(one.vuln))
    fit("vulnerability fifths, proposal", "h35:C(vq) + c15 + sh65")
    fit("vulnerability fifths, trends", "h35:C(vq) + c15 + sh65 + inc_t + age_t")
    fit("vulnerability slope, trends", "h35 + h35:vuln_c + c15 + sh65 + inc_t + age_t")
    noT = d[d.county != "臺北市"]
    fit("vulnerability slope, proposal", "h35 + h35:vuln_c + c15 + sh65")
    fit("vulnerability slope, proposal, without Taipei City", "h35 + h35:vuln_c + c15 + sh65", noT)
    fit("vulnerability slope, trends, without Taipei City", "h35 + h35:vuln_c + c15 + sh65 + inc_t + age_t", noT)
    # leave one county out: does a single county carry the result?
    for c in sorted(d.county.unique()):
        fit(f"without {c}, proposal", BASE, d[d.county != c]); fit(f"without {c}, trends", TREND, d[d.county != c])
    fit("county x year without 臺北市", TREND.replace(" + c15", ""), d[d.county != "臺北市"], fe="key + cy")
    r = pd.DataFrame(rows, columns=["model", "term", "coef", "se", "p", "lo", "hi", "N"]); r.to_csv(f"{RESULTS}/models.csv", index=False)
    pd.DataFrame(eff, columns=["model", "quantile", "income2024", "effect", "lo", "hi"]).to_csv(f"{RESULTS}/effects_by_income.csv", index=False)
    pd.set_option("display.width", 200); print(r.round(5).to_string()); print(pd.read_csv(f"{RESULTS}/effects_by_income.csv").round(3).to_string())
