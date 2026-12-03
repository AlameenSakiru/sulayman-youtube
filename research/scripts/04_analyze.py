"""Steps 3-7: compute every table in the report from the raw CSVs.
Writes CSV tables to data/tables/ and prints a text summary.

Usage: 04_analyze.py [niches for Step 7, comma separated]

Definitions (all applied to the one-day snapshot in data/):
  english        : >90% of the letters in the channel's listed titles are ASCII
  small active   : under 20,000 subscribers and >= 3 videos of 8+ minutes whose listed
                   age is 6 months or less
  breakout (S3)  : small active channel with at least one such video at 50,000+ views
  new channel    : YouTube "Joined" date 92 days or less before the snapshot
                   (the listed age of the oldest video is kept as a second estimate)
  hit (S6)       : new channel with a video over 30,000 views
  struggling (S6): new channel with no hit and a median video under 1,000 views
  breakout (S7)  : a video with >= 3x the median views of its own channel
"""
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
NEW_DAYS = 92         # "under about 3 months"
BASELINE = {"true_crime", "finance", "ai_tools", "disasters"}


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0, c - h), min(1, c + h))


def ci(k, n):
    lo, hi = wilson(k, n)
    return f"{100*lo:.0f}-{100*hi:.0f}" if n else ""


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
    v["title"] = v["title"].fillna("")
    v["is_long"] = v["length_sec"].fillna(0) >= 480
    v["recent6"] = v["age_days_floor"].fillna(1e9) <= SIX_MONTHS
    eng = v.groupby("channel_id")["title"].apply(lambda s: english_like(list(s)))
    ch["english"] = ch["channel_id"].map(eng).fillna(True)
    g = v[v.is_long & v.recent6].groupby("channel_id")
    ch["n_long_6mo"] = ch["channel_id"].map(g.size()).fillna(0).astype(int)
    ch["max_views_long_6mo"] = ch["channel_id"].map(g["views"].max()).fillna(0)
    ch["median_views_long_6mo"] = ch["channel_id"].map(g["views"].median())
    ch["median_length_min"] = ch["channel_id"].map(v.groupby("channel_id")["length_sec"].median()) / 60
    # complete listing => oldest listed video is the channel's first long video
    ch["list_complete"] = ch["n_listed"] < 28
    ch["first_video_age_floor"] = ch["channel_id"].map(v.groupby("channel_id")["age_days_floor"].max())
    ch["new"] = ch["days_since_joined"] <= NEW_DAYS
    # second estimate: old account, but every listed long video is under ~3 months old
    ch["restarted"] = (~ch["new"]) & ch["list_complete"] & (ch["first_video_age_floor"] <= 61) & (ch["n_listed"] >= 1)
    ch["subs_per_100_views"] = np.where(ch["total_views"] > 0, ch["subscribers"] / ch["total_views"] * 100, np.nan)
    ch["subs_per_100_listed_views"] = np.where(ch["sum_views_listed"] > 0, ch["subscribers"] / ch["sum_views_listed"] * 100, np.nan)
    ch["views_per_day"] = ch["total_views"] / ch["days_since_joined"].clip(lower=1)
    return ch, v


def search_table():
    s = pd.read_csv(os.path.join(DATA, "search_results.csv"))
    m = s[(s.variant == "month_long") & s.views.notna()].drop_duplicates("video_id")
    rows = []
    for niche, g in m.groupby("niche"):
        rows.append({"niche": niche, "videos": len(g), "channels": g.channel_id.nunique(),
                     "median_views": int(g.views.median()),
                     "pct_50k_plus": round(100 * (g.views >= 50000).mean(), 0),
                     "pct_under_1k": round(100 * (g.views < 1000).mean(), 0)})
    t = pd.DataFrame(rows).sort_values("pct_50k_plus", ascending=False)
    t.to_csv(os.path.join(OUT, "step2_search_month_long_by_niche.csv"), index=False)
    return t


def step3(ch):
    rows = []
    for niche, g in ch[ch.english].groupby("niche"):
        small = g[(g.subscribers < 20000) & (g.n_long_6mo >= 3)]
        brk = small[small.max_views_long_6mo >= 50000]
        rows.append({
            "niche": niche, "channels_sampled": len(g),
            "median_subs": g.subscribers.median(),
            "pct_over_100k_subs": round(100 * (g.subscribers >= 100000).mean(), 0),
            "small_active": len(small), "small_with_50k_video": len(brk),
            "breakout_share_pct": round(100 * len(brk) / len(small), 1) if len(small) else np.nan,
            "ci95": ci(len(brk), len(small)),
            "small_median_of_median_views": small.median_views_long_6mo.median()})
    t = pd.DataFrame(rows).sort_values("breakout_share_pct", ascending=False)
    t.to_csv(os.path.join(OUT, "step3_small_channel_breakouts.csv"), index=False)
    return t


def best3(v, cid):
    g = v[v.channel_id == cid].sort_values("views", ascending=False).head(3)
    return " || ".join(f"{r.title} [{r.views_text}, {r.age_text}, {r.length_text}]"
                       for r in g.itertuples() if not pd.isna(r.views))


S4_COLS = ["name", "url", "niche", "joined_date", "days_since_joined", "oldest_listed_age_text",
           "subscribers", "total_videos", "n_listed", "total_views", "max_views_listed",
           "median_views_listed", "median_length_min", "subs_per_100_views", "country",
           "description", "best_three"]


def step4(ch, v):
    y = ch[ch.new & ch.english & (ch.max_views_listed >= 50000)].copy()
    y["best_three"] = [best3(v, c) for c in y.channel_id]
    y = y.sort_values("total_views", ascending=False)[S4_COLS]
    y.to_csv(os.path.join(OUT, "step4_new_channels_with_50k_video.csv"), index=False)
    r = ch[ch.restarted & ch.english & (ch.max_views_listed >= 50000) & (ch.subscribers < 20000)].copy()
    r["best_three"] = [best3(v, c) for c in r.channel_id]
    r = r.sort_values("total_views", ascending=False)[S4_COLS]
    r.to_csv(os.path.join(OUT, "step4b_old_accounts_restarted_with_50k_video.csv"), index=False)
    return y, r


def step5(ch):
    g = ch[ch.english & (ch.total_views > 10000) & (ch.subscribers > 0)]
    rows = []
    for niche, s in list(g.groupby("niche")) + [("ALL NICHES", g)]:
        small = s[s.subscribers < 100000]
        new = s[s.new]
        rows.append({"niche": niche, "channels": len(s),
                     "median_all": round(s.subs_per_100_views.median(), 2),
                     "channels_under_100k": len(small),
                     "median_under_100k": round(small.subs_per_100_views.median(), 2) if len(small) else np.nan,
                     "p25": round(small.subs_per_100_views.quantile(.25), 2) if len(small) else np.nan,
                     "p75": round(small.subs_per_100_views.quantile(.75), 2) if len(small) else np.nan,
                     "new_channels": len(new),
                     "median_new": round(new.subs_per_100_views.median(), 2) if len(new) else np.nan})
    t = pd.DataFrame(rows).sort_values("median_under_100k", ascending=False)
    t.to_csv(os.path.join(OUT, "step5_subs_per_100_views.csv"), index=False)
    return t


def step6(ch):
    new_all = ch[ch.new & ch.english]
    rows = []
    for niche, g0 in list(new_all.groupby("niche")) + [("ALL NICHES", new_all)]:
        g = g0[g0.total_videos <= 30]
        hit = g[g.max_views_listed >= 30000]
        strug = g[~(g.max_views_listed >= 30000) & ~(g.median_views_listed >= 1000)]
        sampled = len(ch[ch.english]) if niche == "ALL NICHES" else len(ch[ch.english & (ch.niche == niche)])
        rows.append({"niche": niche, "channels_sampled": sampled, "new_any_size": len(g0),
                     "pct_of_sample_new": round(100 * len(g0) / sampled, 0),
                     "new_le30_videos": len(g), "with_hit_30k": len(hit),
                     "struggling": len(strug), "in_between": len(g) - len(hit) - len(strug),
                     "hit_share_pct": round(100 * len(hit) / len(g), 0) if len(g) else np.nan,
                     "hit_ci95": ci(len(hit), len(g)),
                     "struggling_share_pct": round(100 * len(strug) / len(g), 0) if len(g) else np.nan,
                     "new_any_with_1000_subs": int((g0.subscribers >= 1000).sum()),
                     "new_any_with_250k_views": int((g0.total_views >= 250000).sum()),
                     "median_of_median_views": g.median_views_listed.median()})
    t = pd.DataFrame(rows).sort_values("hit_share_pct", ascending=False)
    t.to_csv(os.path.join(OUT, "step6_new_channel_crowding.csv"), index=False)
    cols = ["name", "url", "niche", "joined_date", "days_since_joined", "subscribers", "total_videos",
            "n_listed", "total_views", "max_views_listed", "median_views_listed", "country"]
    new_all.sort_values("total_views", ascending=False)[cols].to_csv(
        os.path.join(OUT, "step6_new_channels_list.csv"), index=False)
    return t


def fast_start(ch):
    """How many sampled channels reached the monetization-scale numbers, by channel age."""
    e = ch[ch.english & ch.days_since_joined.notna()]
    rows = []
    for lo, hi in [(0, 14), (15, 30), (31, 61), (62, 92)]:
        g = e[(e.days_since_joined >= lo) & (e.days_since_joined <= hi)]
        k_s = int((g.subscribers >= 1000).sum())
        k_v = int((g.total_views >= 250000).sum())
        rows.append({"channel_age_days": f"{lo}-{hi}", "channels": len(g),
                     "with_1000_subs": k_s, "pct_1000_subs": round(100 * k_s / len(g), 0) if len(g) else np.nan,
                     "ci95_subs": ci(k_s, len(g)),
                     "with_250k_total_views": k_v, "pct_250k_views": round(100 * k_v / len(g), 0) if len(g) else np.nan,
                     "median_total_views": g.total_views.median(), "median_subs": g.subscribers.median()})
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "fast_start_by_channel_age.csv"), index=False)
    return t


DANGER = r"\b(?:deadly|deadliest|dangerous|danger|disaster|killed|kill|death|dead|die[ds]?|dying|doomed|tragedy|tragic|catastroph\w*|collapse[ds]?|sank|sinking|wreck\w*|toxic|poison\w*|haunted|cursed|lethal|fatal|brutal|dark side)\b"
FEATURES = {
    "hiding / hidden / secret / nobody talks about": r"\b(?:hiding|hidden|nobody talks about|no one talks about|nobody tells you|won'?t tell you|secret\w*)\b",
    "still": r"\bstill\b",
    "danger words": DANGER,
    "most/biggest/last/first/only": r"\b(?:most|biggest|largest|last|first|only)\b",
    "never / nobody / no one": r"\b(?:never|nobody|no one)\b",
    "starts with Why": r"^\W*why\b",
    "starts with How": r"^\W*how\b",
    "starts with What": r"^\W*what\b",
    "year or decade in title (1500-2029)": r"\b(?:1[5-9]\d\d|20[0-2]\d)s?\b",
    "hype words": r"\b(?:terrifying|shocking|shock|shocked|insane|unbelievable|horrifying|crazy|mind[- ]blowing|incredible|disturbing|creepy|scary|scariest|bizarre|bombshell|panicking)\b",
    "two sentences (full stop, ! or ? then a new sentence)": None,
    "two parts joined by dash, colon or bar": r"\s[—–|-]\s|:\s|\.\.\.|…",
    "number at start (list video)": r"^\W*\d+\b",
    "abandoned / forgotten / lost / vanished": r"\b(?:abandoned|forgotten|lost|vanished|disappear\w*|ghost)\b",
    "question mark": r"\?",
    "America / American / US": r"\b(?:america|american|americans|usa|u\.s\.|united states)\b",
    "really / actually / truth": r"\b(?:really|actually|truth|truths|real reason)\b",
    "just found / just discovered / scientists": r"\b(?:just (?:found|discovered|dropped|revealed)|scientists|geologists?|researchers)\b",
    "everyone / everybody / every": r"\b(?:everyone|everybody|every)\b",
    "ALL-CAPS word (4+ letters)": None,
}


def two_sentences(t):
    return bool(re.search(r"[a-z0-9\"”'’)][.!?]+\s+[A-Z(\"“]", t))


def step7(ch, v, niches, max_subs=20000, min_videos=8, min_age=7):
    """Only long videos at least `min_age` days old, from english channels under
    `max_subs` subscribers with >= `min_videos` such videos."""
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
        if name.startswith("ALL-CAPS"):
            feats[name] = vv.title.apply(lambda t: bool(re.search(r"\b[A-Z]{4,}\b", t)))
        elif name.startswith("two sentences"):
            feats[name] = vv.title.apply(two_sentences)
        else:
            feats[name] = vv.title.str.contains(pat, case=False, regex=True)
    feats["length under 50 characters"] = vv.len < 50
    feats["length 50-90 characters"] = (vv.len >= 50) & (vv.len <= 90)
    feats["length over 90 characters"] = vv.len > 90
    for name, mask in feats.items():
        k, n_ = int(vv.breakout[mask].sum()), int(mask.sum())
        k0, n0 = int(vv.breakout[~mask].sum()), int((~mask).sum())
        rows.append({"feature": name, "titles_with": n_, "channels_with": vv.channel_id[mask].nunique(),
                     "breakouts_with": k,
                     "breakout_rate_pct": round(100 * k / n_, 1) if n_ else np.nan,
                     "ci95": ci(k, n_),
                     "rate_without_pct": round(100 * k0 / n0, 1) if n0 else np.nan,
                     "lift_vs_baseline": round((k / n_) / base, 2) if n_ and base else np.nan})
    t = pd.DataFrame(rows).sort_values("lift_vs_baseline", ascending=False)
    t.to_csv(os.path.join(OUT, "step7_title_features.csv"), index=False)
    vv = vv.merge(c[["channel_id", "name", "niche", "subscribers"]], on="channel_id")
    vv.to_csv(os.path.join(OUT, "step7_titles_sample.csv"), index=False)
    return t, vv, base


if __name__ == "__main__":
    ch, v = load()
    ch.to_csv(os.path.join(OUT, "channels_with_derived_fields.csv"), index=False)
    print("channels", len(ch), "english", int(ch.english.sum()), "videos", len(v),
          "| with subscriber count", int(ch.subscribers.notna().sum()),
          "| new (joined <= 92 days)", int(ch.new.sum()))
    print("\n=== SEARCH (this month, >20 min) ===")
    print(search_table().to_string(index=False))
    print("\n=== STEP 3 ===")
    print(step3(ch).to_string(index=False))
    print("\n=== STEP 4 ===")
    y, r = step4(ch, v)
    print(len(y), "new channels with a 50k+ video;", int((y.max_views_listed >= 100000).sum()), "with a 100k+ video")
    print(y.drop(columns=["best_three", "url", "description"]).to_string(index=False))
    print(len(r), "old accounts restarted (under 20k subs) with a 50k+ video")
    print("\n=== STEP 5 ===")
    print(step5(ch).to_string(index=False))
    print("\n=== STEP 6 ===")
    print(step6(ch).to_string(index=False))
    print("\n=== FAST START ===")
    print(fast_start(ch).to_string(index=False))
    niches = sys.argv[1].split(",") if len(sys.argv) > 1 else sorted(set(ch.niche) - BASELINE)
    print("\n=== STEP 7 === niches:", niches)
    t, vv, base = step7(ch, v, niches)
    print(f"titles {len(vv)} from {vv.channel_id.nunique()} channels; baseline breakout rate {100*base:.1f}%")
    print(t.to_string(index=False))
