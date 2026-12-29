"""Step 3. Township x month panel, 2018-2024.

Input : data/raw/deaths_township_month.csv  MOI open data API, datasets ODRP010 (until August 2020) and ODRP060 (from September 2020),
                                            deaths by month of registration, summed over villages. March 2022 is not in the API.
Output: data/derived/panel_month.csv
"""
import numpy as np, pandas as pd
from common import township_key, clean, ROOT, DERIVED
d = pd.read_csv(f"{ROOT}/data/raw/deaths_township_month.csv")
t = clean(d.town).str.replace(r"^(高雄市)(鳳山|三民)[一二]$", r"\1\2區", regex=True)    # two districts are split into offices before March 2020
d["key"] = township_key(t.str[:3], t.str[3:])
d["year"], d["month"] = d.ym // 100 + 1911, d.ym % 100
d = d.groupby(["key", "year", "month"], as_index=False).deaths.sum()
e = pd.read_csv(f"{DERIVED}/exposure_month.csv").sort_values(["key", "year", "month"])
for k in ("h35", "h33", "c15"):
    e[f"{k}_lag"] = e.groupby("key")[k].shift(1); e[f"{k}_lead"] = e.groupby("key")[k].shift(-1)
p = pd.read_csv(f"{DERIVED}/panel_year.csv")[["key", "county", "year", "pop_mid", "lpop", "sh65", "age_c", "inc_c"]]
m = e.merge(d, on=["key", "year", "month"]).merge(p, on=["key", "year"])
m["ym"] = m.year * 100 + m.month
m["t"] = (m.year - 2021) + (m.month - 6.5) / 12
assert m.ym.nunique() == 83 and len(m) == 358 * 83
m.to_csv(f"{DERIVED}/panel_month.csv", index=False)
y = m.groupby("year").deaths.sum(); print(pd.DataFrame({"month table": y, "year table": pd.read_csv(f"{DERIVED}/panel_year.csv").groupby("year").deaths.sum()}).dropna())
print(m.groupby("month")[["deaths", "h35"]].mean().round(2).T.to_string())
