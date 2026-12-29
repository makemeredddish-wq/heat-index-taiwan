"""Step 5a. Daily heat per county, weighted by where people live, 2011-2024.

Output: data/derived/heat_county_day.csv   tmax = population-weighted daily maximum, share35 = share of residents in a place with 35 C or more,
        tmax_top = daily maximum of the hottest village of the county
"""
import glob, sys
import numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial import cKDTree
from importlib import import_module
from common import clean, DERIVED
TMAX_DIR, VILLAGE_SHP = sys.argv[1], sys.argv[2]

def read_grid(path):
    d = pd.read_csv(path, skipinitialspace=True); d.columns = [c.strip() for c in d.columns]
    d = d[[c for c in d.columns if c and not c.startswith("Unnamed")]]
    v = d.iloc[:, 2:].to_numpy(np.float32); v[v < -90] = np.nan
    return d.LON.to_numpy(), d.LAT.to_numpy(), pd.to_datetime(d.columns[2:]), v

g = gpd.read_file(VILLAGE_SHP, encoding="cp950").set_crs(3826).to_crs(4326); pt = g.geometry.representative_point()
county, pop = clean(g.COUNTY).to_numpy(), np.nan_to_num(g.P_CNT.to_numpy(float))
out = []
for y in range(2011, 2025):
    path = [p for p in glob.glob(f"{TMAX_DIR}/*_{y}.csv") if f"最高溫_{y}" in p][0]
    lon, lat, days, t = read_grid(path); land = ~np.isnan(t).all(1)
    dist, i = cKDTree(np.c_[lon[land], lat[land]]).query(np.c_[pt.x, pt.y]); ok = dist < 0.03
    x, c, w = t[land][i[ok]], county[ok], pop[ok]
    for k in np.unique(c):
        s = c == k; ww = w[s] / w[s].sum()
        out.append(pd.DataFrame({"date": days, "county": k, "tmax": ww @ x[s], "share35": ww @ (x[s] >= 35), "tmax_top": x[s].max(0)}))
d = pd.concat(out); assert d.county.nunique() == 20 and not d.isna().any().any()
d.round(4).to_csv(f"{DERIVED}/heat_county_day.csv", index=False); print(len(d), d.share35.mean() * 365.25)
