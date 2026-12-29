"""Shared helpers: township names and folders."""
import os
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DERIVED, RESULTS, FIGURES = (os.path.join(ROOT, p) for p in ("data/derived", "results", "figures"))
OLD_COUNTY = {"臺北縣": "新北市", "臺中縣": "臺中市", "臺南縣": "臺南市", "高雄縣": "高雄市", "桃園縣": "桃園市"}

def clean(s):
    return s.astype(str).str.replace("台", "臺").str.replace(r"[\s\u3000※]", "", regex=True)

def township_key(county, town):
    """County|township without the suffix 市/鎮/鄉/區, so names match across the 2010 and 2014 mergers."""
    c, t = clean(county).replace(OLD_COUNTY), clean(town)
    old_sanmin = (c == "高雄市") & (t == "三民鄉")        # renamed 那瑪夏 in 2008; 三民區 is a different place
    cut = (t.str.len() > 2) & t.str[-1].isin(list("市鎮鄉區"))
    t = t.where(~cut, t.str[:-1])
    t = t.where(~old_sanmin, "那瑪夏")
    return c + "|" + t
