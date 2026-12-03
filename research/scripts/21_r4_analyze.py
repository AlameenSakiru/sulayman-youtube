"""Round four: three directions compared on speed and on how copied they are.

Sources: first sample (channels.csv), round-two state sample (deep_channels.csv), round-four sample (r4_channels.csv).
A channel belongs to a direction when at least half of its long-video titles match that direction's word rule
(rules below) and it is not a 'sleep' channel (median video 80+ minutes, or 30%+ of titles say 'sleep').
For each direction: breakouts, new-channel results, speed from exact upload dates, subscribers per 100 views,
how copied its titles are, how many titles make a discovery or news claim, and what the fast channels did.
Tables go to data/tables/r4_*.csv."""
import importlib
import os
import re
import shutil
import sys
import tempfile
from collections import defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
A = importlib.import_module("04_analyze")
D = importlib.import_module("10_deep_analyze")
C = importlib.import_module("16_copy_risk")
DATA, OUT = A.DATA, A.OUT
RET = 0.20
RULE = {
    "physics and space explainers": r"physic|quantum|universe|black holes?|\bspace\b|cosmo|galax|planets?|\bstars?\b|speed of light|gravity|relativity|protons?|electrons?|\batoms?\b|particles?|big bang|einstein|dark matter|dark energy|entropy|dimensions?|solar system|nasa|webb|telescope|neutron|spacetime|time travel|multiverse|\bmars\b|jupiter|saturn|\bmoon\b|\bsun\b",
    "everyday life in the past": r"\b(?:18|19)\d\d\b|\b\d0s\b|years ago|what life was|life (?:in|before|inside|on)\b|how (?:people|americans|families|they) (?:lived|survived|stayed|slept|ate|kept)|forgotten|vanished|old[- ]house|grandparents|victorian|great depression|growing up|nostalg|\bdecades?\b|century|pioneers?|homestead",
    "Cold War and military machines": r"cold war|soviets?|ww2|wwii|world war|\btanks?\b|aircraft|pilots?|navy|naval|carriers?|destroyers?|battleships?|submarines?|bombers?|fighters?|generals?|soldiers?|\barmy\b|\bwar\b|military|luftwaffe|germans?|japanese|vietnam|korean?|marines?|\bjets?\b|missiles?|u-boats?",
}
CLAIM = r"just (?:found|discovered|announced|dropped|revealed|confirmed|detected|captured)|scientists (?:just|finally)|nasa just|finally (?:found|revealed|solved|admit)|bombshell|megalodon|you won.t believe|terrifying|shocking|no one can explain|can.t explain"
FILES = [("channels.csv", "channel_videos.csv", "first sample"), ("deep_channels.csv", "deep_channel_videos.csv", "state sample"),
         ("r4_channels.csv", "r4_channel_videos.csv", "round-four sample")]


def load():
    tmp = tempfile.mkdtemp()
    cs, vs = [], []
    for cf, vf, lab in FILES:
        if os.path.exists(os.path.join(DATA, cf)):
            c = pd.read_csv(os.path.join(DATA, cf))
            c["source"] = lab
            cs.append(c)
            vs.append(pd.read_csv(os.path.join(DATA, vf)))
    pd.concat(cs, ignore_index=True).drop_duplicates("channel_id").to_csv(os.path.join(tmp, "channels.csv"), index=False)
    pd.concat(vs, ignore_index=True).drop_duplicates(["channel_id", "video_id"]).to_csv(os.path.join(tmp, "channel_videos.csv"), index=False)
    A.DATA = tmp
    ch, v = A.load()
    A.DATA = DATA
    shutil.rmtree(tmp)
    v["view_minutes"] = v.views.fillna(0) * v.length_sec.fillna(0) / 60
    ch["est_hours"] = ch.channel_id.map(v.groupby("channel_id").view_minutes.sum()).fillna(0) * RET / 60
    ch["both"] = (ch.subscribers >= 1000) & (ch.est_hours >= 4000)
    lv = v[v.is_long & v.title.notna()].copy()
    for k, pat in RULE.items():
        lv[k] = lv.title.str.contains(pat, case=False, regex=True)
    lv["sleep"] = lv.title.str.contains(r"sleep", case=False)
    lv["claim"] = lv.title.str.contains(CLAIM, case=False, regex=True)
    sh = lv.groupby("channel_id")[list(RULE) + ["sleep", "claim"]].mean()
    n = lv.groupby("channel_id").size()
    ch = ch.join(sh, on="channel_id")
    ch[list(sh.columns)] = ch[list(sh.columns)].fillna(0)
    ch["n_titles"] = ch.channel_id.map(n).fillna(0)
    best = ch[list(RULE)].idxmax(axis=1)
    top = ch[list(RULE)].max(axis=1)
    ch["is_sleep"] = (ch.median_length_min >= 80) | (ch.sleep >= 0.3)
    ch["direction"] = np.where((top >= 0.5) & (ch.n_titles >= 3) & ~ch.is_sleep, best, "")
    ex = pd.read_csv(os.path.join(OUT, "deep2_explainer_channels.csv"))
    ch.loc[ch.channel_id.isin(ex.channel_id), "direction"] = "one US state (for comparison)"
    r3 = pd.read_csv(os.path.join(OUT, "r3_industry_channels.csv"))
    ind = set(pd.read_csv(os.path.join(OUT, "r3_channels.csv")).query("fmt.str.startswith('megaprojects')", engine="python").channel_id)
    ch.loc[ch.channel_id.isin(ind) & (ch.direction == ""), "direction"] = "machines and industry (for comparison)"
    return ch[ch.english].copy(), v, lv


def copy_rates(ch, lv):
    lv = lv[lv.channel_id.isin(ch.channel_id)].copy()
    lv["norm"] = lv.title.map(C.norm)
    lv = lv[lv.norm.str.split().str.len() >= 5]
    lv["dup"] = lv.norm.map(lv.groupby("norm").channel_id.nunique()) >= 2
    gram_ch, grams = defaultdict(set), []
    for cid, t in zip(lv.channel_id, lv.norm):
        w = t.split()
        g = {" ".join(w[i:i + 6]) for i in range(len(w) - 5)}
        grams.append(g)
        for x in g:
            gram_ch[x].add(cid)
    lv["shared6"] = [any(len(gram_ch[x]) >= 2 for x in g) for g in grams]
    return lv


def main():
    ch, v, lv = load()
    lv = copy_rates(ch, lv)
    lv["direction"] = lv.channel_id.map(ch.set_index("channel_id").direction)
    ch["dup_titles"] = ch.channel_id.map(lv.groupby("channel_id").dup.sum()).fillna(0)
    rss = pd.concat([pd.read_csv(os.path.join(DATA, f)) for f in ("young_channel_rss.csv", "deep_young_channel_rss.csv", "r4_young_channel_rss.csv")
                     if os.path.exists(os.path.join(DATA, f))], ignore_index=True).drop_duplicates(["channel_id", "video_id"])
    r = rss.groupby("channel_id").agg(n=("video_id", "size"), first=("days_ago", "max"), last=("days_ago", "min"), views15=("views_exact", "sum"))
    r["per_week"] = (r.n - 1) / (r["first"] - r["last"]).clip(lower=1) * 7
    ch = ch.join(r, on="channel_id")
    print("channels", len(ch), "| by source", ch.source.value_counts().to_dict())
    print(ch.direction.replace("", "(none)").value_counts().to_dict())
    dirs = list(RULE) + ["machines and industry (for comparison)", "one US state (for comparison)"]

    rows = []
    for d in dirs:
        g = ch[ch.direction == d]
        s = D.summary(g, d)
        vg = lv[lv.direction == d]
        new = g[g.new]
        f14 = g[(g.n < 15) & (g["first"] <= 14.99)]
        f30 = g[(g.n < 15) & (g["first"] <= 30.99)]
        j30 = g[g.days_since_joined <= 30]
        s.update({"titles": len(vg), "titles_copied_word_for_word_pct": round(100 * vg.dup.mean(), 1) if len(vg) else np.nan,
                  "titles_sharing_6_words_pct": round(100 * vg.shared6.mean(), 1) if len(vg) else np.nan,
                  "channels_with_3_plus_copied_titles_pct": round(100 * (g.dup_titles >= 3).mean(), 0),
                  "titles_with_discovery_or_news_claim_pct": round(100 * vg.claim.mean(), 1) if len(vg) else np.nan,
                  "channels_created_last_92_days_pct": round(100 * g.new.mean(), 0),
                  "first_upload_within_14d": len(f14), "of_those_1000_subs": int((f14.subscribers >= 1000).sum()),
                  "first_upload_within_30d": len(f30), "of_those_1000_subs_30d": int((f30.subscribers >= 1000).sum()),
                  "joined_within_30d": len(j30), "joined_30d_1000_subs": int((j30.subscribers >= 1000).sum()), "joined_30d_both": int(j30.both.sum()),
                  "new_subs_per_100_views": round((100 * new[new.total_views >= 50000].subscribers / new[new.total_views >= 50000].total_views).median(), 2),
                  "new_with_traffic": int((new.total_views >= 50000).sum()),
                  "median_video_minutes": g.median_length_min.median()})
        rows.append(s)
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "r4_directions.csv"), index=False)
    print("\nDIRECTIONS\n", t.set_index("group").T.to_string())

    # age bands
    rows = []
    for d in dirs:
        g = ch[ch.direction == d]
        for lo, hi in [(0, 14), (15, 30), (31, 61), (62, 92), (93, 183)]:
            a = g[(g.days_since_joined >= lo) & (g.days_since_joined <= hi)]
            rows.append({"direction": d, "age_days": f"{lo}-{hi}", "channels": len(a), "with_1000_subs": int((a.subscribers >= 1000).sum()),
                         "with_both": int(a.both.sum()), "pct_both": round(100 * a.both.mean(), 0) if len(a) else np.nan, "ci95": A.ci(int(a.both.sum()), len(a)),
                         "median_subs": a.subscribers.median(), "median_total_views": a.total_views.median()})
    ta = pd.DataFrame(rows)
    ta.to_csv(os.path.join(OUT, "r4_age_bands.csv"), index=False)
    print("\nAGE BANDS\n", ta.to_string(index=False))

    # how found (round-four sample only)
    p = os.path.join(DATA, "r4_search_results.csv")
    if os.path.exists(p):
        s = pd.read_csv(p)
        var = s.groupby("channel_id").variant.agg(set)
        rows = []
        for d in list(RULE):
            g = ch[(ch.direction == d) & (ch.source == "round-four sample")].copy()
            g["found"] = g.channel_id.map(lambda c: "newest-uploads pages only" if var.get(c, set()) <= {"newest"} else ("ranked pages only" if "newest" not in var.get(c, set()) else "both"))
            for k, gg in g.groupby("found"):
                x = D.summary(gg, d)
                x["found"] = k
                rows.append(x)
        tf = pd.DataFrame(rows)
        tf.to_csv(os.path.join(OUT, "r4_by_how_found.csv"), index=False)
        print("\nHOW FOUND\n", tf[["group", "found", "channels", "small_active", "with_50k_video", "breakout_pct", "new", "new_le30", "new_hit_30k", "hit_pct", "struggling_pct", "new_at_both", "new_at_both_pct", "new_at_both_ci95"]].to_string(index=False))

    # new channels past both thresholds, per direction, with what they did
    for d in list(RULE):
        g = ch[(ch.direction == d) & ch.new].copy()
        topv = lv[lv.channel_id.isin(g.channel_id)].sort_values("views", ascending=False).groupby("channel_id").title.apply(lambda s: " || ".join(list(s)[:2]))
        g["top"] = g.channel_id.map(topv)
        w = g[g.both].sort_values("days_since_joined")
        print(f"\n== {d}: new {len(g)}, past both {len(w)}; winners per week {w.per_week.median():.1f} vs {g[~g.both].per_week.median():.1f}; minutes {w.median_length_min.median():.0f} vs {g[~g.both].median_length_min.median():.0f}; claim share {w.claim.median():.2f} vs {g[~g.both].claim.median():.2f}; copied titles {w.dup_titles.sum():.0f}")
        print(w[["name", "days_since_joined", "first", "subscribers", "total_videos", "total_views", "median_length_min", "claim", "dup_titles", "country", "top"]].to_string(index=False))
        g.sort_values("subscribers", ascending=False)[["name", "url", "joined_date", "days_since_joined", "first", "n", "per_week", "subscribers", "total_videos", "total_views",
            "median_views_listed", "max_views_listed", "est_hours", "both", "median_length_min", "claim", "dup_titles", "country", "top"]].to_csv(
            os.path.join(OUT, "r4_new_channels_" + re.sub(r"\W+", "_", d.lower()) + ".csv"), index=False)
    ch.to_csv(os.path.join(OUT, "r4_all_channels.csv"), index=False)
    lv[lv.direction.isin(list(RULE))][["channel_id", "video_id", "title", "views", "age_text", "age_days_floor", "length_text", "length_sec", "direction", "dup", "shared6", "claim"]].to_csv(
        os.path.join(OUT, "r4_videos.csv"), index=False)


if __name__ == "__main__":
    pd.set_option("display.width", 300, "display.max_columns", 50, "display.max_rows", 400, "display.max_colwidth", 110)
    main()
