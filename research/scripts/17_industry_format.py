"""Round three: a closer look at the least-copied strong format, 'megaprojects, machines and how things are built',
using only data already collected (95 channels, about 2,200 long videos).
Splits it into sub-types by title words, then measures each; also title patterns inside the archive-history sub-type."""
import importlib
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
A = importlib.import_module("04_analyze")
DATA, OUT = A.DATA, A.OUT
SUB = [
    ("factory tours (how a product is made today)", r"how .{0,40}\b(?:is|are) made|inside (?:the|a|america|world).{0,40}factor|manufacturing process|factory process|production process|full process|mass production"),
    ("filmed on site (mine and ruin exploring, cab rides)", r"\bwe\b|\bi (?:found|bought|went)\b|\bexploring\b|\bwalking\b|cab ride|\bmy\b"),
    ("megaprojects and construction today", r"megaproject|mega project|skyscrapers?|\bbillion\b|being built|under construction|tallest|largest|biggest|how china|transform\w*|\bfuture\b|right now"),
    ("railways and locomotives", r"locomotives?|railroads?|railways?|\btrains?\b|\bdiesels?\b|\brails?\b"),
    ("old industry, machines and working life (archive history)", r"history of|rise and fall|why america|america \w+ |american|tractors?|vanished|\b1[89]\d\d\b|working (?:in|the|on)|farmers?|sawmills?|logging|\bsteam\b|\bmills?\b|\bmines?\b|miners?|foundr|\bsteel\b|factory|factories|machines?|tools?|how (?:did|they)|built|before"),
]
PAT = {
    "The history of X / the story of X": r"^\W*the (?:history|story) of\b|\bhistory of\b",
    "Why America / why they built or did X": r"^\W*why\b",
    "How did / how they did X (before modern machines)": r"^\W*how\b",
    "What happened to X": r"what happened to",
    "Rise and fall / vanished / killed / gone": r"rise and fall|vanish\w*|\bkilled\b|\bgone\b|disappear\w*|\bcollapse\w*|\bdied\b",
    "Numbered list (25 truths, 30 companies, 10 machines)": r"^\W*(?:top\s+)?\d+\b",
    "Working life (truths about working in / a day in / life of)": r"working (?:in|the|on|at)|\bworkers?\b|a day in|\blife (?:of|as|in)\b|\bshift\b|\bcrews?\b",
    "Names a machine (tractor, locomotive, crane, dredge, engine)": r"tractors?|locomotives?|cranes?|dredges?|engines?|trucks?|bulldozers?|excavators?|shovels?|combines?|plows?",
    "Names a company or brand": r"john deere|caterpillar|international harvester|\bih\b|ford|briggs|allis|case\b|harvestore|\bemd\b|baldwin|westinghouse|general electric|sears|craftsman|companies|company",
    "Names America / American": r"\bamerica\b|\bamerican\b|\bu\.?s\.?\b",
    "Superlative (biggest, largest, most powerful, toughest)": r"biggest|largest|most powerful|toughest|giant|massive|impossible|monster",
    "Names a year or era": r"\b1[89]\d\d\b|\b\d0s\b|century",
}


def main():
    k = pd.read_csv(os.path.join(OUT, "r3_channels.csv"))
    b = k[k.fmt.str.startswith("megaprojects")].copy()
    v = pd.read_csv(os.path.join(DATA, "channel_videos.csv"))
    v = v[v.channel_id.isin(b.channel_id) & (v.length_sec >= 480) & v.title.notna()].copy()

    def sub(t):
        for name, pat in SUB:
            if re.search(pat, t, re.I):
                return name
        return "other"
    v["sub"] = v.title.map(sub)
    share = v.groupby("channel_id")["sub"].agg(lambda s: s.value_counts(normalize=True).iloc[0])
    top = v.groupby("channel_id")["sub"].agg(lambda s: s.value_counts().index[0])
    b["sub"] = [top.get(c, "other") if share.get(c, 0) >= 0.4 else "mixed" for c in b.channel_id]
    rss = pd.read_csv(os.path.join(DATA, "young_channel_rss.csv"))
    rows = []
    for s, g in b.groupby("sub"):
        small = g[(g.subscribers < 20000) & (g.n_long_6mo >= 3)]
        brk = int((small.max_views_long_6mo >= 50000).sum())
        new = g[g.new.astype(bool)]
        conv = g[(g.subscribers < 100000) & (g.subscribers > 0) & (g.total_views > 10000)]
        vg = v[v.channel_id.isin(g[g.subscribers < 20000].channel_id) & (v.age_days_floor >= 7) & v.views.notna()]
        rows.append({"sub_type": s, "channels": len(g), "small_active": len(small), "with_50k_video": brk,
                     "breakout_pct": round(100 * brk / len(small), 0) if len(small) else np.nan, "breakout_ci95": A.ci(brk, len(small)),
                     "typical_video_small_channel": small.median_views_long_6mo.median(),
                     "new": len(new), "new_with_30k_video": int((new.max_views_listed >= 30000).sum()),
                     "new_1000_subs": int((new.subscribers >= 1000).sum()), "new_at_both": int(new.both.sum()),
                     "subs_per_100_views": round(conv.subs_per_100_views.median(), 2) if len(conv) else np.nan,
                     "videos_small_channels": len(vg), "video_median": vg.views.median(), "video_pct_10k": round(100 * (vg.views >= 10000).mean(), 0) if len(vg) else np.nan,
                     "copied_titles_pct": round(100 * (g.dup_titles.sum() / max(len(v[v.channel_id.isin(g.channel_id)]), 1)), 1),
                     "median_minutes": g.median_length_min.median()})
    t = pd.DataFrame(rows).sort_values("channels", ascending=False)
    t.to_csv(os.path.join(OUT, "r3_industry_subtypes.csv"), index=False)
    print(t.to_string(index=False))
    b.sort_values(["sub", "subscribers"], ascending=[True, False])[["name", "url", "sub", "niche", "joined_date", "days_since_joined", "subscribers", "total_videos",
        "total_views", "median_views_listed", "max_views_listed", "est_hours", "both", "new", "subs_per_100_views", "median_length_min", "country"]].to_csv(
        os.path.join(OUT, "r3_industry_channels.csv"), index=False)

    # inside the archive-history sub-type (plus railways): title patterns, small channels
    keep = b[b["sub"].isin(["old industry, machines and working life (archive history)", "railways and locomotives", "mixed"]) & (b.subscribers.fillna(0) < 20000)]
    vv = v[v.channel_id.isin(keep.channel_id) & (v.age_days_floor >= 7) & v.views.notna()].copy()
    vv["ch_median"] = vv.groupby("channel_id").views.transform("median")
    vv["n_ch"] = vv.groupby("channel_id").views.transform("size")
    vv["elig"] = (vv.n_ch >= 8) & (vv.ch_median > 0)
    vv["brk"] = vv.elig & (vv.views >= 3 * vv.ch_median)
    rows = [{"pattern": "ALL VIDEOS", "videos": len(vv), "channels": vv.channel_id.nunique(), "median_views": vv.views.median(),
             "pct_10k": round(100 * (vv.views >= 10000).mean(), 1), "pct_10k_ci95": "", "pct_50k": round(100 * (vv.views >= 50000).mean(), 1),
             "beat_own_channel_3x_pct": round(100 * vv[vv.elig].brk.mean(), 1), "ci95": ""}]
    for name, pat in PAT.items():
        g = vv[vv.title.str.contains(pat, case=False, regex=True)]
        e = g[g.elig]
        rows.append({"pattern": name, "videos": len(g), "channels": g.channel_id.nunique(), "median_views": g.views.median(),
                     "pct_10k": round(100 * (g.views >= 10000).mean(), 1), "pct_10k_ci95": A.ci(int((g.views >= 10000).sum()), len(g)),
                     "pct_50k": round(100 * (g.views >= 50000).mean(), 1),
                     "beat_own_channel_3x_pct": round(100 * e.brk.mean(), 1) if len(e) else np.nan, "ci95": A.ci(int(e.brk.sum()), len(e))})
    tp = pd.DataFrame(rows)
    tp.to_csv(os.path.join(OUT, "r3_industry_title_patterns.csv"), index=False)
    print(tp.to_string(index=False))
    topv = vv.sort_values("views", ascending=False).head(60).merge(keep[["channel_id", "name", "subscribers", "days_since_joined"]], on="channel_id")
    topv[["title", "views", "age_text", "length_text", "name", "subscribers", "days_since_joined", "video_id"]].to_csv(os.path.join(OUT, "r3_industry_top_videos.csv"), index=False)
    print(topv[["title", "views", "age_text", "name", "subscribers"]].head(40).to_string(index=False))


if __name__ == "__main__":
    pd.set_option("display.width", 290, "display.max_columns", 40, "display.max_rows", 200, "display.max_colwidth", 105)
    main()
