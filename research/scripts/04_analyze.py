"""Steps 3-7: compute every table in the report from the raw CSVs.
Writes CSV tables to data/tables/ and prints a text summary."""
import math
import os
import re
import sys

import numpy as np
import pandas as pd

DATA = os.environ.get("YT_DATA_DIR") or os.path.join(os.path.dirname(__file__), "..", "data")
OUT = os.path.join(DATA, "tables")
os.makedirs(OUT, exist_ok=True)
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400,
              "display.max_colwidth", 90)

SIX_MONTHS = 183      # days
YOUNG_FLOOR = 61      # "2mo ago" or newer => oldest video is under ~91 days old
BASELINE = {"true_crime", "finance", "ai_tools", "disasters"}


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0, c - h), min(1, c + h))


def english_like(titles):
    txt = " ".join(t for t in titles if isinstance(t, str))
    letters = [c for c in txt if c.isalpha()]
    if len(letters) < 20:
        return True
    return sum(c.isascii() for c in letters) / len(letters) > 0.9


def load():
    ch = pd.read_csv(os.path.join(DATA, "channels.csv"))
    v = pd.read_csv(os.path.join(DATA, "channel_videos.csv"))
    ch = ch.drop_duplicates("channel_id")
    v = v.drop_duplicates(["channel_id", "video_id"])
    v["is_long"] = v["length_sec"].fillna(0) >= 480
    v["recent6"] = v["age_days_floor"].fillna(1e9) <= SIX_MONTHS
    eng = v.groupby("channel_id")["title"].apply(lambda s: english_like(list(s)))
    ch["english"] = ch["channel_id"].map(eng).fillna(True)
    g = v[v.is_long & v.recent6].groupby("channel_id")
    ch["n_long_6mo"] = ch["channel_id"].map(g.size()).fillna(0).astype(int)
    ch["max_views_long_6mo"] = ch["channel_id"].map(g["views"].max()).fillna(0)
    ch["median_views_long_6mo"] = ch["channel_id"].map(g["views"].median())
    # complete listing => oldest listed video is the channel's first long video
    ch["list_complete"] = ch["n_listed"] < 28
    ch["first_video_age_floor"] = ch["channel_id"].map(v.groupby("channel_id")["age_days_floor"].max())
    ch["young"] = ch["list_complete"] & (ch["first_video_age_floor"] <= YOUNG_FLOOR) & (ch["n_listed"] >= 1)
    ch["subs_per_100_views"] = np.where(ch["total_views"] > 0, ch["subscribers"] / ch["total_views"] * 100, np.nan)
    ch["subs_per_100_listed_views"] = np.where(ch["sum_views_listed"] > 0, ch["subscribers"] / ch["sum_views_listed"] * 100, np.nan)
    return ch, v


def step3(ch):
    rows = []
    for niche, g in ch[ch.english].groupby("niche"):
        small = g[(g.subscribers < 20000) & (g.n_long_6mo >= 3)]
        brk = small[small.max_views_long_6mo >= 50000]
        lo, hi = wilson(len(brk), len(small))
        rows.append({
            "niche": niche, "channels_sampled": len(g),
            "median_subs": g.subscribers.median(),
            "pct_over_100k_subs": round(100 * (g.subscribers >= 100000).mean(), 0),
            "small_active": len(small), "small_with_50k_video": len(brk),
            "breakout_share_pct": round(100 * len(brk) / len(small), 1) if len(small) else np.nan,
            "ci95_low": round(100 * lo, 0), "ci95_high": round(100 * hi, 0),
            "small_median_of_median_views": small.median_views_long_6mo.median()})
    t = pd.DataFrame(rows).sort_values("breakout_share_pct", ascending=False)
    t.to_csv(os.path.join(OUT, "step3_small_channel_breakouts.csv"), index=False)
    return t


def best3(v, cid):
    g = v[v.channel_id == cid].sort_values("views", ascending=False).head(3)
    return " || ".join(f"{r.title} [{int(r.views):,} views, {r.age_text}, {r.length_text}]"
                       for r in g.itertuples() if not pd.isna(r.views))


def step4(ch, v):
    y = ch[ch.young & ch.english & (ch.max_views_listed >= 50000)].copy()
    y["best_three"] = [best3(v, c) for c in y.channel_id]
    cols = ["name", "url", "niche", "subscribers", "total_videos", "n_listed",
            "oldest_listed_age_text", "joined_date", "days_since_joined", "country",
            "total_views", "max_views_listed", "median_views_listed", "best_three"]
    y = y.sort_values("max_views_listed", ascending=False)[cols]
    y.to_csv(os.path.join(OUT, "step4_young_channels_with_hits.csv"), index=False)
    return y


def step5(ch):
    g = ch[ch.english & (ch.total_views > 10000) & (ch.subscribers > 0)]
    rows = []
    for niche, s in g.groupby("niche"):
        small = s[s.subscribers < 100000]
        rows.append({"niche": niche, "channels": len(s),
                     "median_subs_per_100_views_all": round(s.subs_per_100_views.median(), 2),
                     "channels_under_100k": len(small),
                     "median_subs_per_100_views_under_100k": round(small.subs_per_100_views.median(), 2) if len(small) else np.nan,
                     "p25": round(small.subs_per_100_views.quantile(.25), 2) if len(small) else np.nan,
                     "p75": round(small.subs_per_100_views.quantile(.75), 2) if len(small) else np.nan,
                     "young_channels": int(s.young.sum()),
                     "median_young": round(s[s.young].subs_per_100_views.median(), 2) if s.young.sum() else np.nan})
    t = pd.DataFrame(rows).sort_values("median_subs_per_100_views_under_100k", ascending=False)
    t.to_csv(os.path.join(OUT, "step5_subs_per_100_views.csv"), index=False)
    return t


def step6(ch):
    new = ch[ch.young & ch.english & (ch.total_videos <= 30)]
    rows = []
    for niche, g in new.groupby("niche"):
        hit = g[g.max_views_listed >= 30000]
        strug = g[(g.max_views_listed < 30000) & (g.median_views_listed < 1000)]
        rows.append({"niche": niche, "new_channels": len(g), "with_hit_30k": len(hit),
                     "struggling": len(strug), "in_between": len(g) - len(hit) - len(strug),
                     "hit_share_pct": round(100 * len(hit) / len(g), 0),
                     "struggling_share_pct": round(100 * len(strug) / len(g), 0),
                     "median_subs": g.subscribers.median(),
                     "median_of_median_views": g.median_views_listed.median()})
    t = pd.DataFrame(rows).sort_values("new_channels", ascending=False)
    t.to_csv(os.path.join(OUT, "step6_new_channel_crowding.csv"), index=False)
    new.to_csv(os.path.join(OUT, "step6_new_channels_list.csv"), index=False)
    return t


DANGER = r"\b(deadly|deadliest|dangerous|danger|disaster|killed|kill|death|dead|die[ds]?|dying|doomed|tragedy|tragic|catastroph\w*|collapse[ds]?|sank|sinking|wreck\w*|toxic|poison\w*|haunted|cursed|lethal|fatal)\b"
FEATURES = {
    "hiding / nobody talks about": r"\b(hiding|hidden|nobody talks about|no one talks about|nobody tells you|won'?t tell you|secret\w*)\b",
    "still": r"\bstill\b",
    "danger words": DANGER,
    "most/biggest/last/first/only": r"\b(most|biggest|largest|last|first|only)\b",
    "never / nobody / no one": r"\b(never|nobody|no one)\b",
    "starts with Why": r"^\W*why\b",
    "starts with How": r"^\W*how\b",
    "Why anywhere": r"\bwhy\b",
    "year in title (1500-2029)": r"\b(1[5-9]\d\d|20[0-2]\d)s?\b",
    "hype words": r"\b(terrifying|shocking|insane|unbelievable|horrifying|crazy|mind[- ]blowing|incredible|disturbing|creepy|scary|scariest|bizarre)\b",
    "two sentences": r"[.!?]\s+\S.*|[.!?—–:|-]\s+[A-Z].{8,}",
    "number at start": r"^\W*\d+\b",
    "abandoned / forgotten / lost": r"\b(abandoned|forgotten|lost|vanished|disappear\w*|ghost)\b",
    "question mark": r"\?",
    "America/American/US": r"\b(america|american|americans|usa|u\.s\.|united states)\b",
    "ALL-CAPS word": None,
}


def two_sentences(t):
    return bool(re.search(r"[.!?]\s+[A-Z(]", t)) or bool(re.search(r"\s[—–|:-]\s|:\s", t))


def step7(ch, v, niches, max_subs=20000, min_videos=8, min_age=7):
    """Breakout = video with >= 3x its own channel's median views. Only long videos
    at least `min_age` days old, from channels with >= min_videos such videos."""
    c = ch[ch.english & ch.niche.isin(niches) & (ch.subscribers < max_subs)]
    vv = v[v.channel_id.isin(c.channel_id) & v.is_long & (v.age_days_floor >= min_age) & v.views.notna()].copy()
    n = vv.groupby("channel_id")["views"].transform("size")
    vv = vv[n >= min_videos].copy()
    vv["ch_median"] = vv.groupby("channel_id")["views"].transform("median")
    vv = vv[vv.ch_median > 0]
    vv["ratio"] = vv.views / vv.ch_median
    vv["breakout"] = vv.ratio >= 3
    vv["len"] = vv.title.str.len()
    base = vv.breakout.mean()
    rows = []
    feats = {}
    for name, pat in FEATURES.items():
        if name == "ALL-CAPS word":
            feats[name] = vv.title.apply(lambda t: bool(re.search(r"\b[A-Z]{4,}\b", t)))
        elif name == "two sentences":
            feats[name] = vv.title.apply(two_sentences)
        else:
            feats[name] = vv.title.str.contains(pat, case=False, regex=True)
    feats["length < 50"] = vv.len < 50
    feats["length 50-90"] = (vv.len >= 50) & (vv.len <= 90)
    feats["length > 90"] = vv.len > 90
    for name, mask in feats.items():
        k, n_ = int(vv.breakout[mask].sum()), int(mask.sum())
        k0, n0 = int(vv.breakout[~mask].sum()), int((~mask).sum())
        lo, hi = wilson(k, n_)
        rows.append({"feature": name, "titles_with": n_, "breakouts_with": k,
                     "breakout_rate_pct": round(100 * k / n_, 1) if n_ else np.nan,
                     "ci95": f"{100*lo:.0f}-{100*hi:.0f}" if n_ else "",
                     "rate_without_pct": round(100 * k0 / n0, 1) if n0 else np.nan,
                     "lift_vs_baseline": round((k / n_) / base, 2) if n_ and base else np.nan})
    t = pd.DataFrame(rows).sort_values("lift_vs_baseline", ascending=False)
    t.to_csv(os.path.join(OUT, "step7_title_features.csv"), index=False)
    vv = vv.merge(c[["channel_id", "name", "niche", "subscribers"]], on="channel_id")
    vv.to_csv(os.path.join(OUT, "step7_titles_sample.csv"), index=False)
    return t, vv, base


if __name__ == "__main__":
    ch, v = load()
    print("channels", len(ch), "english", int(ch.english.sum()), "videos", len(v))
    print("\n=== STEP 3 ===")
    print(step3(ch).to_string(index=False))
    print("\n=== STEP 4 ===")
    y = step4(ch, v)
    print(len(y), "young channels with a 50k+ video")
    print(y.drop(columns=["best_three", "url"]).to_string(index=False))
    print("\n=== STEP 5 ===")
    print(step5(ch).to_string(index=False))
    print("\n=== STEP 6 ===")
    print(step6(ch).to_string(index=False))
    niches = sys.argv[1].split(",") if len(sys.argv) > 1 else sorted(set(ch.niche) - BASELINE)
    print("\n=== STEP 7 === niches:", niches)
    t, vv, base = step7(ch, v, niches)
    print(f"titles {len(vv)} from {vv.channel_id.nunique()} channels; baseline breakout rate {100*base:.1f}%")
    print(t.to_string(index=False))
