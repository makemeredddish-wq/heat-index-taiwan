"""Step 9. The index I am testing, for 358 townships: HVI = (hot days* + share 65+* + low income*) / 3, min-max scaled,
as in my Week 8 and 9 assignments. Writes results/index_township.csv and results/index_summary.txt."""
import pandas as pd
from common import DERIVED, RESULTS
p = pd.read_csv(f"{DERIVED}/panel_year.csv"); one = p.drop_duplicates("key").set_index("key")
a = pd.read_csv(f"{DERIVED}/pop_age_township.csv"); a = a[(a.year == 2024) & a.key.isin(one.index)].set_index("key")
n = a[["00-12", "13-18", "19-64", "65-74", "75+"]].sum(axis=1)
d = pd.DataFrame({"hot_days": p[p.year >= 2015].groupby("key").h35.mean(), "share65": (a["65-74"] + a["75+"]) / n, "share75": a["75+"] / n, "income": one.income2024, "residents": n})
mm = lambda x: (x - x.min()) / (x.max() - x.min())
d["hvi"] = (mm(d.hot_days) + mm(d.share65) + 1 - mm(d.income)) / 3
d["rank"] = d.hvi.rank(ascending=False).astype(int); d.sort_values("rank").round(4).to_csv(f"{RESULTS}/index_township.csv")
c = lambda k: d.hvi.corr(d[k], method="spearman"); top = d[d["rank"] <= 72]
L = [f"rank correlation of the index with share 65+ {c('share65'):.2f}, hot days {c('hot_days'):.2f}, income {c('income'):.2f}", f"share 65+ and share 75+: r = {d.share65.corr(d.share75):.3f}",
     f"highest fifth: {(top.hot_days < 1).sum()} of 72 townships have fewer than 1 hot day a year, {(top.hot_days < 3).sum()} fewer than 3"]
open(f"{RESULTS}/index_summary.txt", "w").write("\n".join(L)); print("\n".join(L)); print(top.head(10).round(2))
