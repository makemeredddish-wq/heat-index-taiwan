"""Step 2. Build the township x year panel, 2007-2024: deaths, population by age, income, hot days, rainfall.

Input : data/raw/ris_township_births_deaths.xls   MOI, births and deaths by township (one sheet per ROC year)
        data/raw/ris_township_pop_by_age.xls      MOI, population by single year of age and township
        data/raw/income_village_2024.csv          FIA, income tax statistics by village, income year 2024
        data/raw/income_township_2012_2023.csv    FIA, same series, already averaged over villages when I downloaded it
        data/raw/rain_power.csv                   NASA POWER (MERRA-2), monthly rainfall on a 0.5 x 0.625 degree grid
        data/derived/exposure_year.csv, township_centre.csv   steps 1 and 0
Output: data/derived/panel_year.csv
"""
import re
import numpy as np, pandas as pd
from common import township_key, clean, ROOT, DERIVED
RAW = f"{ROOT}/data/raw"
COUNTIES = {"新北市","臺北市","桃園市","臺中市","臺南市","高雄市","基隆市","新竹市","嘉義市","臺北縣","臺中縣","臺南縣","高雄縣","桃園縣",
            "宜蘭縣","新竹縣","苗栗縣","彰化縣","南投縣","雲林縣","嘉義縣","屏東縣","臺東縣","花蓮縣","澎湖縣","金門縣","連江縣"}

def walk(names):
    """Yield (row, county, township) for the nested county / township layout of the MOI sheets."""
    county = None
    for i, n in names.items():
        if not isinstance(n, str): continue
        n = clean(pd.Series([n]))[0]
        if not n or re.search("總計|地區|省$|^說明|^註|^資料|自108年", n): continue
        if n in COUNTIES and not (n == "桃園市" and county == "桃園縣"):   # before 2014 桃園市 is a township of 桃園縣
            county = n; continue
        if county: yield i, county, n

def deaths():
    out = []
    for roc, d in pd.read_excel(f"{RAW}/ris_township_births_deaths.xls", sheet_name=None, header=None).items():
        total = None
        for i, r in d.iterrows():
            if isinstance(r[10], str) and clean(pd.Series([r[10]]))[0] == "總計": total = float(r[14]); break
        s = 0
        for i, c, t in walk(d[10]):
            x = pd.to_numeric(d.iat[i, 14], errors="coerce")
            if np.isnan(x): continue
            out.append((int(roc) + 1911, c, t, x)); s += x
        assert s == total, (roc, s, total)              # townships must add up to the national total
    d = pd.DataFrame(out, columns=["year", "county", "town", "deaths"])
    d["key"] = township_key(d.county, d.town)
    return d[["year", "key", "deaths"]]

def population():
    out = []
    for roc, e in pd.read_excel(f"{RAW}/ris_township_pop_by_age.xls", sheet_name=None, header=None).items():
        nc = 2 if "代碼" in str(e.iloc[3, 1]) else 1     # later years have an extra code column
        ages = {c: float(e.iat[4, c]) for c in range(nc + 2, e.shape[1] - 1) if pd.notna(e.iat[4, c])}
        num = e.apply(pd.to_numeric, errors="coerce")
        grp = lambda lo, hi: [c for c, a in ages.items() if lo <= a < hi]
        a65, a75, a85 = grp(65, 75), grp(75, 85), grp(85, 200) + [e.shape[1] - 1]
        for i, c, t in walk(e[nc]):                      # rows repeat for men and women and are summed below
            out.append((int(roc) + 1911, c, t, num.iat[i, nc + 1], num.iloc[i][a65].sum(), num.iloc[i][a75].sum(), num.iloc[i][a85].sum()))
    p = pd.DataFrame(out, columns=["year", "county", "town", "pop", "p65", "p75", "p85"])
    p["key"] = township_key(p.county, p.town)
    p = p.groupby(["key", "year"], as_index=False)[["pop", "p65", "p75", "p85"]].sum().sort_values(["key", "year"])
    p["pop_mid"] = p.groupby("key")["pop"].transform(lambda x: x.rolling(2).mean()).fillna(p["pop"])   # tables are year-end
    p["sh65"] = (p.p65 + p.p75 + p.p85) / p["pop"]
    p["s75"], p["s85"] = p.p75 / p["pop"], p.p85 / p["pop"]
    return p

def income():
    """Median income per tax filer; township value = mean of village medians weighted by filers. Thousand NT$."""
    a = pd.read_csv(f"{RAW}/income_village_2024.csv").iloc[1:]
    a["u"], a["m"] = pd.to_numeric(a.FLD01, errors="coerce"), pd.to_numeric(a.FLD04, errors="coerce")
    a = a.dropna(subset=["u", "m"]); a["key"] = township_key(a.COUNTY, a.TOWN)
    a = (a.u * a.m).groupby(a.key).sum() / a.u.groupby(a.key).sum()
    b = pd.read_csv(f"{RAW}/income_township_2012_2023.csv")
    b["key"] = township_key(b.town.str[:3], b.town.str[3:])
    b = pd.concat([b.rename(columns={"median_w": "inc"})[["key", "year", "inc"]], a.rename("inc").reset_index().assign(year=2024)])
    return b

def rain(keys):
    r = pd.read_csv(f"{RAW}/rain_power.csv"); r = r[r.ym % 100 == 13].assign(year=lambda x: x.ym // 100)
    grid = r[["lon", "lat"]].drop_duplicates().to_numpy()
    c = pd.read_csv(f"{DERIVED}/township_centre.csv").set_index("key").loc[keys]
    d = np.hypot((c.lon.to_numpy()[:, None] - grid[:, 0]) * np.cos(np.radians(23.7)), c.lat.to_numpy()[:, None] - grid[:, 1])
    c["lon0"], c["lat0"] = grid[d.argmin(1)].T
    x = c.reset_index().merge(r, left_on=["lon0", "lat0"], right_on=["lon", "lat"])
    return x[["key", "year", "rain"]]                    # mm per day, yearly mean

if __name__ == "__main__":
    e = pd.read_csv(f"{DERIVED}/exposure_year.csv"); keys = sorted(e.key.unique())
    inc = income(); inc[inc.key.isin(keys)].to_csv(f"{DERIVED}/income_township.csv", index=False)
    d = e.merge(deaths(), on=["key", "year"]).merge(population(), on=["key", "year"]).merge(rain(keys), on=["key", "year"])
    geo = np.exp(np.log(inc.inc).groupby(inc.key).mean())        # geometric mean: the level break of the series in 2019 is common to all townships and drops out
    d = d.merge(geo.rename("income").reset_index(), on="key").merge(inc[inc.year == 2024].rename(columns={"inc": "income2024"})[["key", "income2024"]], on="key")
    d = d.merge(pd.read_csv(f"{DERIVED}/township_centre.csv")[["key", "station_km"]], on="key")
    assert len(d) == 358 * 18 and d.notna().all().all()
    d["county"] = d.key.str.split("|").str[0]
    d["age65"] = d.groupby("key").sh65.transform("mean")
    one = d.drop_duplicates("key")
    d["age_c"] = (d.age65 - one.age65.mean()) * 100                                  # percentage points, centred
    d["inc_c"] = np.log(d.income) - np.log(one.income).mean()                        # log points, centred
    d["inc24_c"] = np.log(d.income2024) - np.log(one.income2024).mean()
    d["lpop"], d["t"] = np.log(d.pop_mid), d.year - 2015
    nxt = d[["key", "year", "h35"]].assign(year=d.year - 1).rename(columns={"h35": "h35_next"})
    d = d.merge(nxt, on=["key", "year"], how="left").sort_values(["key", "year"])
    d.to_csv(f"{DERIVED}/panel_year.csv", index=False)
    print(d[["deaths", "pop_mid", "h35", "h33", "c15", "sh65", "income", "rain"]].describe().round(2).to_string())
    print("corr income mean vs 2024:", np.corrcoef(one.income, one.income2024)[0, 1].round(3), "| corr age, log income:", np.corrcoef(one.age65, np.log(one.income))[0, 1].round(2))
