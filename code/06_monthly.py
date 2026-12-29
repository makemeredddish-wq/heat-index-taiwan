"""Step 6. Do deaths rise in the hot months themselves? Township x month panel, 2018-2024. Writes results/monthly.csv."""
import warnings; warnings.filterwarnings("ignore")
import pandas as pd, pyfixest as pf
from common import DERIVED, RESULTS
m = pd.read_csv(f"{DERIVED}/panel_month.csv")
m["tm"], m["ty"], m["cym"] = m.key + m.month.astype(str), m.key + m.year.astype(str), m.county + m.ym.astype(str)
m["hot2"], m["cold2"] = m.h35 + m.h35_lag, m.c15 + m.c15_lag          # this month and last month: deaths are counted when they are registered
rows = []
def fit(name, rhs, data=m, fe="tm + ty + ym"):
    r = pf.fepois(f"deaths ~ {rhs} | {fe}", data=data, offset="lpop", vcov={"CRV1": "key"}); t = r.tidy(); ci = r.confint()
    for v in t.index:
        if v.startswith("h"): rows.append((name, v, t.loc[v, "Estimate"], t.loc[v, "Std. Error"], t.loc[v, "Pr(>|t|)"], ci.loc[v].iloc[0], ci.loc[v].iloc[1], int(r._N)))
no_covid = m[~m.year.isin([2021, 2022])]
for tag, x in (("all months", m), ("without 2021-22", no_covid)):
    fit(f"same month, {tag}", "h35 + c15", x)
    fit(f"two months, {tag}", "hot2 + cold2", x)
    fit(f"placebo next month, {tag}", "h35 + h35_lag + h35_lead + c15 + c15_lag", x)
    fit(f"interactions, {tag}", "hot2 + hot2:inc_c + hot2:age_c + cold2", x)
    fit(f"interactions, no Taipei City, {tag}", "hot2 + hot2:inc_c + hot2:age_c + cold2", x[x.county != "臺北市"])
    fit(f"county x month effects, {tag}", "hot2 + hot2:inc_c + hot2:age_c + cold2", x, fe="tm + ty + cym")
for y in range(2018, 2025): fit(f"same month, without {y}", "h35 + c15", m[m.year != y])
r = pd.DataFrame(rows, columns=["model", "term", "coef", "se", "p", "lo", "hi", "N"]); r.to_csv(f"{RESULTS}/monthly.csv", index=False)
print(r.assign(pct=100 * r.coef, lo=100 * r.lo, hi=100 * r.hi).drop(columns=["coef", "se"]).round(3).to_string())
