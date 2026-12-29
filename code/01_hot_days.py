"""Step 1. Count hot and cold days per grid cell and average them over the villages of each township.

Input : TCCIP gridded observed daily maximum temperature V2, one CSV per year (not in this repository, see data/README.md)
        Village boundaries, December 2025 (Ministry of the Interior)
Output: data/derived/exposure_year.csv   township x year   (2007-2024)
        data/derived/exposure_month.csv  township x month  (2007-2024)
        data/derived/hot_days_per_resident.csv  national average per year
"""
import glob, os, sys
import numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial import cKDTree
from common import township_key, DERIVED

TMAX_DIR, VILLAGE_SHP = sys.argv[1], sys.argv[2]
YEARS = range(2007, 2025)

def read_grid(path):
    d = pd.read_csv(path, skipinitialspace=True)
    d.columns = [c.strip() for c in d.columns]
    d = d[[c for c in d.columns if c and not c.startswith("Unnamed")]]
    values = d.iloc[:, 2:].to_numpy(np.float32)
    values[values < -90] = np.nan                       # -99.9 marks sea cells
    return d.LON.to_numpy(), d.LAT.to_numpy(), pd.to_datetime(d.columns[2:]), values

# villages: one representative point per village, matched to the nearest land cell
g = gpd.read_file(VILLAGE_SHP, encoding="cp950").set_crs(3826).to_crs(4326)
pt = g.geometry.representative_point()
v = pd.DataFrame({"key": township_key(g.COUNTY, g.TOWN), "pop": np.nan_to_num(g.P_CNT.to_numpy(float)), "lon": pt.x, "lat": pt.y})

yearly, monthly, national = [], [], {}
for y in YEARS:
    path = [p for p in glob.glob(os.path.join(TMAX_DIR, f"*_{y}.csv")) if "最高溫_%d" % y in p][0]
    lon, lat, days, t = read_grid(path)
    land = ~np.isnan(t).all(1)
    tree = cKDTree(np.c_[lon[land], lat[land]])
    dist, i = tree.query(np.c_[v.lon, v.lat])
    inside = dist < 0.03                                 # about 3 km; Kinmen and Matsu drop out
    w = v[inside].copy(); x = t[land][i[inside]]
    assert not np.isnan(x).any() and len(days) in (365, 366)
    for m in range(1, 13):
        w[f"h35_{m}"] = (x[:, days.month == m] >= 35).sum(axis=1)
        w[f"h33_{m}"] = (x[:, days.month == m] >= 33).sum(axis=1)
        w[f"c15_{m}"] = (x[:, days.month == m] < 15).sum(axis=1)
    out = {}
    for k in ("h35", "h33", "c15"):
        w[k] = w[[f"{k}_{m}" for m in range(1, 13)]].sum(axis=1)
    w["tmean"] = x.mean(1)
    a = w.drop(columns=["lon", "lat", "pop"]).groupby("key").mean()
    a["h35_pw"] = (w.h35 * w["pop"]).groupby(w.key).sum() / w["pop"].groupby(w.key).sum()
    a["villages"] = w.groupby("key").size()
    a["year"] = y
    yearly.append(a[["year", "h35", "h33", "c15", "h35_pw", "tmean", "villages"]].reset_index())
    for m in range(1, 13):
        monthly.append(pd.DataFrame({"key": a.index, "year": y, "month": m, "h35": a[f"h35_{m}"].values, "h33": a[f"h33_{m}"].values, "c15": a[f"c15_{m}"].values}))
    nat = (w.h35 * w["pop"]).sum() / w["pop"].sum()
    national[y] = nat
    print(y, "villages", len(w), "townships", len(a), "hot days per resident %.2f" % nat, flush=True)
pd.Series(national, name="hot_days").rename_axis("year").to_csv(f"{DERIVED}/hot_days_per_resident.csv")
pd.concat(yearly).to_csv(f"{DERIVED}/exposure_year.csv", index=False)
pd.concat(monthly).to_csv(f"{DERIVED}/exposure_month.csv", index=False)
