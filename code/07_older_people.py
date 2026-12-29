"""Step 7. Yearly deaths of people aged 70+ and deaths from heart and lung disease, township x year, 2008-2024. Writes results/older.csv."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, pyfixest as pf
from common import township_key, ROOT, DERIVED, RESULTS
m = pd.read_csv(f"{ROOT}/data/raw/deaths_township_age_cause.csv")
m["key"] = township_key(m.town.str[:3], m.town.str[3:])
m = m.groupby(["key", "year"], as_index=False)[["deaths_all", "deaths_70", "heart_lung_all", "heart_lung_70"]].sum()
a = pd.read_csv(f"{DERIVED}/pop_age_township.csv").sort_values(["key", "year"])
for new, old in (("p70", "70+"), ("pu70", "0-69")): a[new] = a.groupby("key")[old].transform(lambda s: s.rolling(2).mean())
d = pd.read_csv(f"{DERIVED}/panel_year.csv").merge(m, on=["key", "year"]).merge(a[["key", "year", "p70", "pu70", "75+", "70+"]], on=["key", "year"])
assert len(d) == 358 * 17
print("correlation with the MOI deaths:", round(np.corrcoef(d.deaths, d.deaths_all)[0, 1], 5))
d["under70"], d["l70"], d["lu70"], d["old_old"] = d.deaths_all - d.deaths_70, np.log(d.p70), np.log(d.pu70), d["75+"] / d["70+"]
d["inc_t"], d["age_t"] = d.inc_c * d.t, d.age_c * d.t
rows = []
for tag, x in (("all", d), ("no Taipei City", d[d.county != "臺北市"])):
    for y, off, lab in (("deaths_70", "l70", "70+, all causes"), ("heart_lung_70", "l70", "70+, heart and lung"), ("under70", "lu70", "under 70, all causes")):
        for spec, rhs in (("average", "h35 + c15 + old_old"), ("interactions", "h35 + h35:inc_c + h35:age_c + c15 + old_old + inc_t + age_t")):
            r = pf.fepois(f"{y} ~ {rhs} | key + year", data=x, offset=off, vcov={"CRV1": "key"}); t = r.tidy(); ci = r.confint()
            for v in t.index:
                if v.startswith("h35"): rows.append((lab, tag, spec, v, t.loc[v, "Estimate"], t.loc[v, "Pr(>|t|)"], ci.loc[v].iloc[0], ci.loc[v].iloc[1], int(r._N)))
r = pd.DataFrame(rows, columns=["outcome", "sample", "spec", "term", "coef", "p", "lo", "hi", "N"]); r.to_csv(f"{RESULTS}/older.csv", index=False)
print(r.assign(coef=100 * r.coef, lo=100 * r.lo, hi=100 * r.hi).round(3).to_string())
