"""Round three: how copied is each format? (a stand-in for the monetization-approval risk, which cannot be seen from outside)

Uses only data already collected. For each format (labels from 04b_formats.py; 'one US state' = the 369 one-state channels of round two):
  - share of long-video titles that also appear, word for word after removing state names and numbers, on a DIFFERENT channel
  - share of titles that share a run of 6 consecutive words with a title on a different channel
  - share of channels with at least 3 such word-for-word titles
  - share of the format's channels that were created in the last 92 days
  - uploads per week of its new channels (exact dates from the feed)
Tables go to data/tables/r3_*.csv."""
import importlib
import os
import re
import sys
from collections import defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
A = importlib.import_module("04_analyze")
D = importlib.import_module("10_deep_analyze")
DATA, OUT = A.DATA, A.OUT
STATE_RE = re.compile(r"\b(" + "|".join(sorted(D.STATES, key=len, reverse=True)) + r")\b", re.I)


def norm(t):
    t = STATE_RE.sub("STATE", str(t))
    t = re.sub(r"\d+", "N", t.lower().replace("state", "STATE"))
    t = re.sub(r"[^a-zN STATE]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def main():
    ch = pd.read_csv(os.path.join(OUT, "deep_all_channels_with_fields.csv"))
    ex = pd.read_csv(os.path.join(OUT, "deep2_explainer_channels.csv"))
    ch["fmt"] = ch.format.fillna("").str.replace(r" \(.*\)", "", regex=True)
    ch.loc[ch.channel_id.isin(ex.channel_id), "fmt"] = "one US state (round two)"
    # keep first-round labels for the rest; drop non-explainer one-state leftovers and the extra-sample channels that are not one-state
    keep = ch[(ch.source == "main sample") | ch.channel_id.isin(ex.channel_id)].copy()
    keep = keep[~keep.niche.isin(A.BASELINE) | keep.channel_id.isin(ex.channel_id)]
    v = pd.concat([pd.read_csv(os.path.join(DATA, f)) for f in ("channel_videos.csv", "deep_channel_videos.csv")],
                  ignore_index=True).drop_duplicates(["channel_id", "video_id"])
    v = v[v.channel_id.isin(keep.channel_id) & (v.length_sec >= 480) & v.title.notna()].copy()
    v["fmt"] = v.channel_id.map(keep.set_index("channel_id").fmt)
    v["norm"] = v.title.map(norm)
    v = v[v.norm.str.split().str.len() >= 5]
    # word-for-word matches on another channel (within the whole sample)
    nch = v.groupby("norm").channel_id.nunique()
    v["dup"] = v.norm.map(nch) >= 2
    # shared run of 6 words with another channel
    gram_ch = defaultdict(set)
    grams = []
    for cid, t in zip(v.channel_id, v.norm):
        w = t.split()
        g = {" ".join(w[i:i + 6]) for i in range(len(w) - 5)}
        grams.append(g)
        for x in g:
            gram_ch[x].add(cid)
    v["shared6"] = [any(len(gram_ch[x]) >= 2 for x in g) for g in grams]
    rss = pd.concat([pd.read_csv(os.path.join(DATA, f)) for f in ("young_channel_rss.csv", "deep_young_channel_rss.csv")], ignore_index=True)
    cad = rss.groupby("channel_id").agg(n=("video_id", "size"), span=("days_ago", lambda x: x.max() - x.min()))
    cad["per_week"] = (cad.n - 1) / cad.span.clip(lower=1) * 7
    keep["per_week"] = keep.channel_id.map(cad.per_week)
    dupc = v.groupby("channel_id").dup.sum()
    keep["dup_titles"] = keep.channel_id.map(dupc).fillna(0)
    rows = []
    for f, g in keep.groupby("fmt"):
        vg = v[v.fmt == f]
        if len(g) < 20 or not f or f.startswith("too few"):
            continue
        new = g[g.new.astype(bool)]
        small = g[(g.subscribers < 20000) & (g.n_long_6mo >= 3)]
        brk = int((small.max_views_long_6mo >= 50000).sum())
        rows.append({"format": f, "channels": len(g), "titles": len(vg),
                     "titles_word_for_word_on_another_channel_pct": round(100 * vg.dup.mean(), 1),
                     "titles_sharing_6_words_with_another_channel_pct": round(100 * vg.shared6.mean(), 1),
                     "channels_with_3_plus_copied_titles_pct": round(100 * (g.dup_titles >= 3).mean(), 0),
                     "channels_created_last_92_days_pct": round(100 * g.new.astype(bool).mean(), 0),
                     "new_channels_uploads_per_week": round(new.per_week.median(), 1),
                     "small_active": len(small), "breakout": brk, "breakout_pct": round(100 * brk / len(small), 0) if len(small) else np.nan,
                     "breakout_ci95": A.ci(brk, len(small)), "new": len(new), "new_at_both": int(new.both.sum()),
                     "new_at_both_pct": round(100 * new.both.mean(), 0) if len(new) else np.nan, "new_at_both_ci95": A.ci(int(new.both.sum()), len(new))})
    t = pd.DataFrame(rows).sort_values("titles_word_for_word_on_another_channel_pct", ascending=False)
    t.to_csv(os.path.join(OUT, "r3_copy_risk_by_format.csv"), index=False)
    print(t.to_string(index=False))
    v[v.dup].groupby(["fmt", "norm"]).agg(channels=("channel_id", "nunique"), videos=("video_id", "size"), example=("title", "first"),
                                          median_views=("views", "median")).reset_index().sort_values("channels", ascending=False).head(300).to_csv(
        os.path.join(OUT, "r3_most_copied_titles.csv"), index=False)
    keep.to_csv(os.path.join(OUT, "r3_channels.csv"), index=False)


if __name__ == "__main__":
    pd.set_option("display.width", 280, "display.max_columns", 40, "display.max_rows", 200, "display.max_colwidth", 60)
    main()
