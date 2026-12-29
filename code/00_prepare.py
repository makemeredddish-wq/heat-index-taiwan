"""Step 0. Two small helper tables: centre of each township and population by the age groups of the heat-illness data.

Input : village boundaries (Ministry of the Interior), data/raw/township_station_distance.csv, data/raw/ris_township_pop_by_age.xls
Output: data/derived/township_centre.csv    mean position of the villages of a township, distance to the nearest weather station in km
        data/derived/pop_age_township.csv   residents by age group, township and year
        data/derived/township_shapes.geojson   simplified township borders, only for the map in Figure 1
"""
import sys
from importlib import import_module
import pandas as pd, geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon
from common import township_key, ROOT, DERIVED
walk = import_module("02_panel").walk
RAW = f"{ROOT}/data/raw"
GROUPS = {"00-12": (0, 13), "13-18": (13, 19), "19-64": (19, 65), "65-74": (65, 75), "75+": (75, 200), "70+": (70, 200), "60-69": (60, 70), "0-69": (0, 70)}

g = gpd.read_file(sys.argv[1], encoding="cp950").set_crs(3826).to_crs(4326); pt = g.geometry.representative_point()
c = pd.DataFrame({"key": township_key(g.COUNTY, g.TOWN), "lon": pt.x, "lat": pt.y}).groupby("key", as_index=False).mean()
c = c.merge(pd.read_csv(f"{RAW}/township_station_distance.csv"), on="key"); assert len(c) == 358
c.to_csv(f"{DERIVED}/township_centre.csv", index=False)

b = g.to_crs(3826).assign(key=township_key(g.COUNTY, g.TOWN))[["key", "geometry"]]; b["geometry"] = b.buffer(20); b = b.dissolve("key"); b = b[b.index.isin(c.key)]
def tidy(shape):                                                                      # drop tiny islands and gaps, then simplify to 120 m
    parts = [Polygon(q.exterior, [r for r in q.interiors if Polygon(r).area > 5e6]) for q in getattr(shape, "geoms", [shape])]
    big = max(q.area for q in parts); return MultiPolygon([q for q in parts if q.area > min(4e5, big / 2)]).simplify(120)
b["geometry"] = b.geometry.map(tidy); assert len(b) == 358
b.to_crs(4326).to_file(f"{DERIVED}/township_shapes.geojson", driver="GeoJSON", COORDINATE_PRECISION=4)

rows = []
for roc, e in pd.read_excel(f"{RAW}/ris_township_pop_by_age.xls", sheet_name=None, header=None).items():
    nc = 2 if "代碼" in str(e.iloc[3, 1]) else 1                                     # later years have an extra code column
    ages = {k: float(e.iat[4, k]) for k in range(nc + 2, e.shape[1] - 1) if pd.notna(e.iat[4, k])}; ages[e.shape[1] - 1] = 100
    num = e.apply(pd.to_numeric, errors="coerce").to_numpy(float)
    cols = {n: [k for k, a in ages.items() if lo <= a < hi] for n, (lo, hi) in GROUPS.items()}
    for i, county, town in walk(e[nc]): rows.append((int(roc) + 1911, county, town, *[num[i, k].sum() for k in cols.values()]))
p = pd.DataFrame(rows, columns=["year", "county", "town", *GROUPS]); p["key"] = township_key(p.county, p.town)
p.groupby(["key", "year"], as_index=False)[list(GROUPS)].sum().to_csv(f"{DERIVED}/pop_age_township.csv", index=False)   # men and women are separate rows
print("townships", len(c), "population rows", p.shape[0])
