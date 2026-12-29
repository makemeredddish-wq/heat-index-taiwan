"""Step 11. All figures of the paper, in black and grey. PDF for the paper, PNG for the README."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, geopandas as gpd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from shapely.geometry import Polygon, MultiPolygon
from common import RESULTS, DERIVED, FIGURES
INK, DARK, MID, LIGHT = "black", "0.35", "0.6", "0.8"
EN = {"南投縣":"Nantou","嘉義市":"Chiayi City","嘉義縣":"Chiayi County","基隆市":"Keelung","宜蘭縣":"Yilan","屏東縣":"Pingtung","彰化縣":"Changhua","新北市":"New Taipei","新竹市":"Hsinchu City","新竹縣":"Hsinchu County","桃園市":"Taoyuan","澎湖縣":"Penghu","臺中市":"Taichung","臺北市":"Taipei City","臺南市":"Tainan","臺東縣":"Taitung","花蓮縣":"Hualien","苗栗縣":"Miaoli","雲林縣":"Yunlin","高雄市":"Kaohsiung"}
r = pd.read_csv(f"{RESULTS}/models.csv"); ill = pd.read_csv(f"{RESULTS}/illness_by_temperature.csv", index_col=0)
cc = pd.read_csv(f"{RESULTS}/county_check.csv").assign(en=lambda x: x.county.map(EN)); vt = pd.read_csv(f"{RESULTS}/visits_by_temperature.csv")
hot = pd.read_csv(f"{DERIVED}/hot_days_per_resident.csv").set_index("year").hot_days
plt.rcParams.update({"font.family": ["TeX Gyre Heros", "Liberation Sans", "DejaVu Sans"], "font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .6, "hatch.linewidth": .5,
    "xtick.major.width": .6, "ytick.major.width": .6, "axes.titlesize": 8.5, "axes.titlelocation": "left", "axes.titleweight": "bold", "pdf.fonttype": 3, "savefig.facecolor": "white"})
def save(f, name):
    f.savefig(f"{FIGURES}/{name}.pdf", metadata={"CreationDate": None}); f.savefig(f"{FIGURES}/{name}.png", dpi=220); plt.close(f)
W = 6.3

# 1 the index and the visits that counties report
g = gpd.read_file(f"{DERIVED}/township_shapes.geojson").merge(pd.read_csv(f"{RESULTS}/index_township.csv"), on="key"); assert len(g) == 358
g["county"] = g.key.str.split("|").str[0]; g = g.to_crs(3826)
c = g[["county", "geometry"]].assign(geometry=g.buffer(150)).dissolve("county").reset_index()
def fill(shape): return MultiPolygon([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 2e7]) for q in getattr(shape, "geoms", [shape])])
c["geometry"] = c.geometry.map(fill).buffer(-150); c = c.merge(cc, on="county"); assert len(c) == 20
G5 = ["0.97", "0.80", "0.60", "0.36", "0.08"]
g["fifth"] = pd.qcut(g.hvi, 5, labels=False); cut = [0, 7, 12, 18, 25, 50]; c["class"] = pd.cut(c.visits, cut, labels=False)
f, ax = plt.subplots(1, 2, figsize=(W, 4.25), layout="constrained")
g.plot(color=[G5[i] for i in g.fifth], ax=ax[0], linewidth=.12, edgecolor="0.3"); c.boundary.plot(ax=ax[0], color="black", linewidth=.4)
c.plot(color=[G5[i] for i in c["class"]], ax=ax[1], linewidth=.4, edgecolor="black")
for a, t, lab, head in ((ax[0], "(a) My index, townships", ["lowest fifth", "second", "third", "fourth", "highest fifth"], "Heat vulnerability"), (ax[1], "(b) Reported heat illness, counties", ["under 7", "7 to 12", "12 to 18", "18 to 25", "over 25"], "Visits per 100,000\nresidents and year")):
    a.set_axis_off(); a.set_xlim(85000, 372000); a.set_ylim(2415000, 2812000); a.set_title(t)
    a.legend(handles=[Patch(facecolor=q, edgecolor="black", linewidth=.4, label=l) for q, l in zip(G5, lab)], title=head, loc="upper left", bbox_to_anchor=(0, .97), frameon=False, fontsize=7, title_fontsize=7, alignment="left", handlelength=1.3, handleheight=1)
for a in ax:
    a.annotate("Taipei City", (306000, 2776000), xytext=(346000, 2806000), fontsize=7, ha="center", va="center", arrowprops=dict(arrowstyle="-", lw=.6, shrinkA=0, shrinkB=0)); a.text(110000, 2641000, "Penghu", fontsize=7, ha="center")
save(f, "fig1_index_and_visits")

# 2 hot days per resident
f, a = plt.subplots(figsize=(W, 2.0), layout="constrained")
a.bar(hot.index, hot.values, color=MID, edgecolor="black", linewidth=.5, width=.68); a.set_xticks(range(2007, 2025)); a.set_ylabel("Days per resident"); a.tick_params(length=0, axis="x")
for y in (2018, 2020, 2024): a.text(y, hot[y] + .3, f"{hot[y]:.1f}", ha="center")
save(f, "fig2_hot_days")

# 3 leave one county out
f, ax = plt.subplots(1, 2, figsize=(W, 3.9), sharey=True, layout="constrained")
for a, (s, full, title) in zip(ax, (("proposal", "2 proposal model", "(a) Model of the proposal"), ("trends", "3 with trends", "(b) With income and age trends"))):
    z = r[r.model.str.startswith("without ") & r.model.str.endswith(", " + s) & r.term.eq("h35:inc_c")].copy(); z["en"] = z.model.str[8:11].map(EN)
    z = z.assign(tp=z.en == "Taipei City").sort_values(["tp", "en"], ascending=[False, False]).reset_index(drop=True); full = r[(r.model == full) & (r.term == "h35:inc_c")].iloc[0]; assert len(z) == 20
    for i, q in z.iterrows():
        a.plot([100 * q.lo, 100 * q.hi], [i, i], color=INK if q.tp else DARK, lw=1.6 if q.tp else .9); a.plot(100 * q.coef, i, "D" if q.tp else "o", color=INK if q.tp else DARK, mfc="white" if q.tp else DARK, mew=1.2, ms=5 if q.tp else 3.2)
    a.axvline(0, color=INK, lw=.6); a.axvline(100 * full.coef, color=MID, lw=.8, ls="--", zorder=0)
    a.set_yticks(range(20)); a.set_yticklabels(z.en); a.tick_params(axis="y", length=0); a.set_ylim(-.7, 19.7); a.set_title(title); a.set_xlabel("Hot day × income (%)")
ax[0].get_yticklabels()[0].set_fontweight("bold"); ax[0].set_ylabel("County left out")
save(f, "fig3_leave_one_out")

# 4 heat illness by temperature and age, and where the visits are
f, ax = plt.subplots(1, 2, figsize=(W, 2.85), width_ratios=[1.45, 1], layout="constrained"); a, b = ax; n = len(ill)
for col, q, m, ls, lab, dy in (("75+", INK, "o", "-", "75 and over", 0), ("65-74", DARK, "s", "--", "65 to 74", .11), ("19-64", MID, "^", "-", "19 to 64", -.11)):
    a.plot(range(n), ill[col], marker=m, ls=ls, color=q, lw=1.3, ms=3.6); a.text(n - .7, ill[col].iloc[-1] + dy, lab, va="center")
xl = [x.replace("-", "–") for x in ill.index]
a.set_xticks(range(n)); a.set_xticklabels(xl, rotation=60); a.set_xlim(-.3, n + 2.3); a.set_ylim(0, 2.75); a.set_xlabel("Daily maximum temperature, county average (°C)", x=.42); a.set_ylabel("Visits per million\nresidents and day"); a.set_title("(a) Visit rate by age")
b.bar(range(n), 100 * vt.share, color=MID, edgecolor="black", linewidth=.5, width=.72); b.set_title("(b) Share of all visits (%)"); b.set_xticks(range(n)); b.set_xticklabels(xl, rotation=60); b.tick_params(length=0, axis="x"); b.set_xlabel("County average (°C)"); b.set_ylim(0, 29)
for i in (5, 6, 7, 8, 9, 10): b.text(i, 100 * vt.share[i] + .6, f"{100 * vt.share[i]:.0f}", ha="center")
save(f, "fig4_heat_illness")

# 5 do the scores show where?
f, ax = plt.subplots(1, 2, figsize=(W, 2.85), sharey=True, layout="constrained")
OFF = {"Penghu": (5, 0, "left"), "Chiayi City": (-5, 0, "right"), "Hualien": (5, 0, "left"), "Taipei City": (5, 1, "left"), "New Taipei": (-5, 0, "right"), "Pingtung": (5, 0, "left")}
for a, col, title, xlab in ((ax[0], "old_index", "(a) My index, equal weights", "County mean of the index (0 to 1)"), (ax[1], "new_score", "(b) New score, weights from data", "Visits predicted from weather and age")):
    a.scatter(cc[col], cc.visits, s=17, color=INK, zorder=3); a.set_title(title); a.set_xlabel(xlab)
    for _, q in cc[cc.en.isin(OFF)].iterrows():
        dx, dy, ha = OFF[q.en]; a.annotate(q.en, (q[col], q.visits), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=7)
ax[0].set_ylabel("Reported visits per 100,000\nresidents and year, 2018–2024"); ax[0].set_ylim(0, 50); ax[0].set_xlim(.22, .72); ax[1].set_xlim(4.2, 14)
save(f, "fig5_where")
