"""Extra tables for the report:
  fast-start (long-video views instead of total views), estimated watch hours,
  finalist lanes, proof lists with links, state coverage, upload cadence from RSS."""
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import importlib
A = importlib.import_module("04_analyze")
F = importlib.import_module("04b_formats")
OUT = A.OUT
RETENTION = (0.20, 0.35)   # ASSUMPTION, not measured: share of a long video the average viewer watches

FINALISTS = {
    "A. US states, towns and regions": lambda c: c.format == "US states, towns and regions",
    "B. Industry, machines and megaprojects": lambda c: c.format == "megaprojects, machines and how things are built",
    "C. Everyday life in past decades": lambda c: c.format == "everyday life in past decades (nostalgia)",
    "(alt) Science and space explainers": lambda c: c.format == "science and space explainers",
    "(alt) keyword lane: science": lambda c: c.niche == "science",
    "(ref) every other measured channel": lambda c: ~c.format.isin(["US states, towns and regions",
        "megaprojects, machines and how things are built", "everyday life in past decades (nostalgia)"]) & ~c.niche.isin(A.BASELINE),
}


def vurl(vid):
    return f"https://www.youtube.com/watch?v={vid}"


def main():
    ch, v = A.load()
    ch = F.tag(ch, v)
    e = ch[ch.english].copy()
    # estimated watch hours from the listed long videos (views x length x assumed retention)
    v["view_minutes"] = v.views.fillna(0) * v.length_sec.fillna(0) / 60
    vm = v.groupby("channel_id")["view_minutes"].sum()
    e["est_hours_low"] = e.channel_id.map(vm).fillna(0) * RETENTION[0] / 60
    e["est_hours_high"] = e.channel_id.map(vm).fillna(0) * RETENTION[1] / 60

    # 1. fast start by channel age, long-video views only
    rows = []
    aged = e[e.days_since_joined.notna()]
    for lo, hi in [(0, 14), (15, 30), (31, 61), (62, 92)]:
        g = aged[(aged.days_since_joined >= lo) & (aged.days_since_joined <= hi)]
        ks = int((g.subscribers >= 1000).sum())
        kh = int((g.est_hours_low >= 4000).sum())
        kb = int(((g.subscribers >= 1000) & (g.est_hours_low >= 4000)).sum())
        rows.append({"channel_age_days": f"{lo}-{hi}", "channels": len(g),
                     "with_1000_subs": ks, "pct_1000_subs": round(100 * ks / len(g), 0), "ci95_subs": A.ci(ks, len(g)),
                     "est_4000_hours": kh, "pct_est_4000_hours": round(100 * kh / len(g), 0),
                     "both": kb, "pct_both": round(100 * kb / len(g), 0), "ci95_both": A.ci(kb, len(g)),
                     "median_long_video_views": g.sum_views_listed.median(), "median_subs": g.subscribers.median()})
    fs = pd.DataFrame(rows)
    fs.to_csv(os.path.join(OUT, "fast_start_by_channel_age.csv"), index=False)
    print(fs.to_string(index=False))

    # 2. finalists
    rows = []
    for name, fn in FINALISTS.items():
        g = e[fn(e)]
        small = g[(g.subscribers < 20000) & (g.n_long_6mo >= 3)]
        brk = small[small.max_views_long_6mo >= 50000]
        new = g[g.new]
        new30 = new[new.total_videos <= 30]
        hit = new30[new30.max_views_listed >= 30000]
        strug = new30[~(new30.max_views_listed >= 30000) & ~(new30.median_views_listed >= 1000)]
        conv = g[(g.subscribers < 100000) & (g.subscribers > 0) & (g.total_views > 10000)]
        convn = conv[conv.new]
        k1 = int(((new.subscribers >= 1000) & (new.est_hours_low >= 4000)).sum())
        rows.append({"lane": name, "channels": len(g), "small_active": len(small), "with_50k_video": len(brk),
                     "breakout_pct": round(100 * len(brk) / len(small), 0) if len(small) else np.nan,
                     "breakout_ci95": A.ci(len(brk), len(small)),
                     "new_channels": len(new), "new_le30": len(new30), "new_hit_30k": len(hit),
                     "hit_pct": round(100 * len(hit) / len(new30), 0) if len(new30) else np.nan,
                     "hit_ci95": A.ci(len(hit), len(new30)),
                     "struggling_pct": round(100 * len(strug) / len(new30), 0) if len(new30) else np.nan,
                     "new_at_1000_subs_and_est_4000h": k1,
                     "pct_new_at_both": round(100 * k1 / len(new), 0) if len(new) else np.nan,
                     "subs_per_100_views_median": round(conv.subs_per_100_views.median(), 2),
                     "subs_per_100_views_p25": round(conv.subs_per_100_views.quantile(.25), 2),
                     "subs_per_100_views_p75": round(conv.subs_per_100_views.quantile(.75), 2),
                     "subs_per_100_views_new_median": round(convn.subs_per_100_views.median(), 2) if len(convn) else np.nan,
                     "n_conv": len(conv), "n_conv_new": len(convn),
                     "median_video_minutes": round(g.median_length_min.median(), 0),
                     "small_median_of_median_views": small.median_views_long_6mo.median()})
    fin = pd.DataFrame(rows)
    fin.to_csv(os.path.join(OUT, "finalists.csv"), index=False)
    print(fin.T.to_string())

    # 3. proof lists: small or new channels in each finalist lane, with links to best videos
    for name, fn in list(FINALISTS.items())[:4]:
        g = e[fn(e) & (e.subscribers < 20000) & (e.max_views_listed >= 50000)].sort_values(["new", "total_views"], ascending=[False, False])
        rows = []
        for r in g.itertuples():
            top = v[v.channel_id == r.channel_id].sort_values("views", ascending=False).head(3)
            rows.append({"channel": r.name, "url": r.url, "joined": r.joined_date, "age_days": r.days_since_joined,
                         "new": r.new, "subscribers": r.subscribers, "total_videos": r.total_videos,
                         "total_views": r.total_views, "subs_per_100_views": round(r.subs_per_100_views, 2),
                         "est_hours_low": round(r.est_hours_low), "est_hours_high": round(r.est_hours_high),
                         "best_videos": " || ".join(f"{x.title} [{x.views_text}, {x.age_text}, {x.length_text}] {vurl(x.video_id)}" for x in top.itertuples())})
        slug = re.sub(r"[^a-z]+", "_", name.lower()).strip("_")
        pd.DataFrame(rows).to_csv(os.path.join(OUT, f"proof_{slug}.csv"), index=False)
        print(name, "proof channels:", len(rows), "of which new:", sum(r["new"] for r in rows))

    # 4. which states are already covered (small channels whose titles mostly name one state)
    st = ("alabama|alaska|arizona|arkansas|california|colorado|connecticut|delaware|florida|georgia|hawaii|idaho|"
          "illinois|indiana|iowa|kansas|kentucky|louisiana|maine|maryland|massachusetts|michigan|minnesota|mississippi|"
          "missouri|montana|nebraska|nevada|new hampshire|new jersey|new mexico|new york|north carolina|north dakota|"
          "ohio|oklahoma|oregon|pennsylvania|rhode island|south carolina|south dakota|tennessee|texas|utah|vermont|"
          "virginia|washington|west virginia|wisconsin|wyoming|appalachia|new england|ontario|canada").split("|")
    us = e[(e.format == "US states, towns and regions")]
    rows = []
    for s in st:
        pat = re.compile(r"\b" + s + r"\b", re.I)
        n_ch = 0; n_small = 0; n_new = 0; hit = 0
        for r in us.itertuples():
            t = [x for x in v[v.channel_id == r.channel_id].title if isinstance(x, str)]
            if t and sum(bool(pat.search(x)) for x in t) / len(t) >= 0.4:
                n_ch += 1
                n_small += r.subscribers < 20000
                n_new += bool(r.new)
                hit += (r.subscribers < 20000) and (r.max_views_listed >= 50000)
        if n_ch:
            rows.append({"state_or_region": s.title(), "dedicated_channels_in_sample": n_ch, "small": int(n_small), "new": n_new, "small_with_50k_video": int(hit)})
    sc = pd.DataFrame(rows).sort_values("dedicated_channels_in_sample", ascending=False)
    sc.to_csv(os.path.join(OUT, "us_places_state_coverage.csv"), index=False)
    print(sc.to_string(index=False))

    # 5. upload cadence of new channels from RSS (exact dates)
    p = os.path.join(A.DATA, "young_channel_rss.csv")
    if os.path.exists(p):
        r = pd.read_csv(p)
        r["published"] = pd.to_datetime(r.published, utc=True)
        g = r.groupby("channel_id").agg(n=("video_id", "size"), first=("published", "min"), last=("published", "max"),
                                         days_first=("days_ago", "max"), views15=("views_exact", "sum"))
        g["span_days"] = (g["last"] - g["first"]).dt.total_seconds() / 86400
        g["uploads_per_week"] = np.where(g.span_days > 0, (g.n - 1) / g.span_days * 7, np.nan)
        m = e.merge(g, left_on="channel_id", right_index=True)
        m["rss_complete"] = m.n < 15
        m[["name", "url", "niche", "format", "joined_date", "days_since_joined", "subscribers", "total_videos", "total_views",
           "max_views_listed", "n", "rss_complete", "days_first", "span_days", "uploads_per_week", "views15",
           "est_hours_low", "est_hours_high"]].to_csv(os.path.join(OUT, "new_channels_upload_cadence.csv"), index=False)
        new = m[m.new]
        win = new[(new.subscribers >= 1000)]
        print("\nRSS: new channels", len(new), "| with 1,000+ subs", len(win))
        print("uploads/week median: all new", round(new.uploads_per_week.median(), 1), "| new with 1,000+ subs", round(win.uploads_per_week.median(), 1),
              "| quartiles", win.uploads_per_week.quantile([.25, .75]).round(1).tolist())
        fast = new[(new.days_since_joined <= 30) & (new.subscribers >= 1000)]
        print(fast[["name", "format", "days_since_joined", "subscribers", "n", "days_first", "uploads_per_week", "views15", "est_hours_low", "est_hours_high"]].to_string(index=False))
    e.to_csv(os.path.join(OUT, "channels_with_derived_fields.csv"), index=False)


if __name__ == "__main__":
    main()
