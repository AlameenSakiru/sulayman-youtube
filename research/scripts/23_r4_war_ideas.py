"""Round four, part three: what works inside the war and military direction (video level).

Videos = long videos (8+ minutes) published in the last 92 days on channels of the direction with under 20,000 subscribers.
Each title can belong to several families (word rules below). For each family: videos, channels, share past 10,000 views,
median views, and - for channels with 8+ such videos - the share of the family's videos that reached 3x their own channel's
typical video (this removes the 'big channel' effect). Also: era, length bands, uploads per week and number of uploads
before a channel's first 10,000-view video (channels whose whole history is in the 15-item feed).
Tables go to data/tables/r4c_*.csv."""
import importlib
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
A = importlib.import_module("04_analyze")
DATA, OUT = A.DATA, A.OUT
W = "Cold War and military machines"
FAM = {
    "whole story in N minutes ('entire history', 'explained in N minutes', 'full story')": r"entire|in \d+ minutes|full story|complete history|explained simply|day by day",
    "explained (any)": r"explained",
    "ranked or top-N ('ranked', 'worst to best', 'top 10')": r"ranked|worst to best|\btop \d+|\bbest\b.*\bworst\b",
    "'every ...' roundups": r"\bevery\b|\ball\b.*\b(?:tanks?|fighters?|jets?|carriers?|aircraft|weapons?)",
    "the other side's view ('what Soviets really thought', 'when did X realize')": r"really thought|what (?:the )?(?:soviets?|germans?|japanese|russians?)|when did .* reali[sz]e|couldn.t (?:believe|understand)|feared|stunned|shocked",
    "'inside the ...' machine tours": r"^inside\b|inside (?:the|a)\b",
    "how it was built / how it worked": r"how .*(?:built|worked|works|made)\b",
    "'why ...' questions": r"^why\b|\bwhy\b.*\?",
    "numbered lists ('25 times', '10 things')": r"^\W*\d+ (?:times|things|reasons|ways|facts|rules|mistakes|weapons|secrets)",
    "names a machine by its designation (F-14, T-34, B-52)": r"\b(?:[A-Z]{1,2}|Su|MiG|Tu)-\d{1,3}\b",
    "ships and submarines": r"carriers?|destroyers?|battleships?|submarines?|u-boats?|\bnavy\b|naval|warships?|\buss\b|fleet",
    "aircraft": r"aircraft|bombers?|fighters?\b|\bjets?\b|pilots?|air force|luftwaffe|\bplanes?\b",
    "tanks and guns": r"\btanks?\b|panzer|sherman|artillery|\bguns?\b|rifles?",
    "'you' point of view ('POV', 'your life as')": r"\bpov\b|your life|you are|if you were",
    "one soldier or one moment ('the man who', 'then he', 'one sniper')": r"the (?:man|soldier|pilot|sniper|sailor|general) who|then (?:he|they|this)|\bone (?:sniper|pilot|man|soldier)\b|they said|laughed|mocked",
    "names Hitler": r"hitler",
}
ERA = [("Cold War (1945-1991)", r"cold war|soviets?|ussr|kgb|\bcia\b|mig-?\d|nuclear|korean? war|vietnam|sr-71|u-2|b-52|berlin wall|cuban|19[5-8]\ds?\b"),
       ("World War Two", r"ww2|wwii|world war (?:2|ii|two)|hitler|nazi|germans?|wehrmacht|luftwaffe|panzer|japan|japanese|pacific|d-day|normandy|stalingrad|194\d|sherman|u-boat|midway|patton|rommel"),
       ("after 1991", r"ukraine|iraq|afghanistan|syria|gulf war|desert storm|putin|bradley|abrams|f-35|f-22|drones?|20[0-2]\d"),
       ("before 1939", r"ww1|wwi\b|world war (?:1|i\b|one)|civil war|napoleon|roman|medieval|191\d")]


def main():
    ch = pd.read_csv(os.path.join(OUT, "r4b_channels.csv"))
    v = pd.read_csv(os.path.join(OUT, "r4_videos.csv"))
    ch = ch[ch.direction == W]
    v = v[v.channel_id.isin(ch.channel_id)].merge(ch[["channel_id", "name", "subscribers", "new", "both", "clean"]], on="channel_id")
    v = v[(v.subscribers < 20000) & (v.age_days_floor <= 92) & (v.age_days_floor >= 3)].copy()
    med = v.groupby("channel_id").views.median()
    cnt = v.groupby("channel_id").size()
    v["own_median"] = v.channel_id.map(med)
    v["x3"] = (v.views >= 3 * v.own_median) & (v.views >= 1000)
    v["has8"] = v.channel_id.map(cnt) >= 8
    v["p10k"] = v.views >= 10000
    print("videos", len(v), "channels", v.channel_id.nunique(), "| past 10k:", int(v.p10k.sum()), f"({100 * v.p10k.mean():.1f}%)", "| 3x own median (8+ channels):", f"{100 * v[v.has8].x3.mean():.1f}%")
    base = {"family": "ALL videos in the direction", "videos": len(v), "channels": v.channel_id.nunique(), "past_10k": int(v.p10k.sum()), "past_10k_pct": round(100 * v.p10k.mean(), 1),
            "ci95": A.ci(int(v.p10k.sum()), len(v)), "median_views": v.views.median(), "videos_on_8plus_channels": int(v.has8.sum()), "x3_own_typical_pct": round(100 * v[v.has8].x3.mean(), 1),
            "channels_with_a_10k_video": v[v.p10k].channel_id.nunique()}
    rows = [base]
    for name, pat in FAM.items():
        g = v[v.title.str.contains(pat, regex=True, case=name.startswith("names a machine"))]
        h = g[g.has8]
        rows.append({"family": name, "videos": len(g), "channels": g.channel_id.nunique(), "past_10k": int(g.p10k.sum()), "past_10k_pct": round(100 * g.p10k.mean(), 1) if len(g) else np.nan,
                     "ci95": A.ci(int(g.p10k.sum()), len(g)), "median_views": g.views.median(), "videos_on_8plus_channels": len(h),
                     "x3_own_typical_pct": round(100 * h.x3.mean(), 1) if len(h) else np.nan, "channels_with_a_10k_video": g[g.p10k].channel_id.nunique()})
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "r4c_war_title_families.csv"), index=False)
    print(t.to_string(index=False))

    v["era"] = "no era word in title"
    for name, pat in reversed(ERA):
        v.loc[v.title.str.contains(pat, case=False, regex=True), "era"] = name
    rows = []
    for k, g in v.groupby("era"):
        h = g[g.has8]
        rows.append({"era": k, "videos": len(g), "channels": g.channel_id.nunique(), "past_10k": int(g.p10k.sum()), "past_10k_pct": round(100 * g.p10k.mean(), 1), "ci95": A.ci(int(g.p10k.sum()), len(g)),
                     "median_views": g.views.median(), "x3_own_typical_pct": round(100 * h.x3.mean(), 1) if len(h) else np.nan, "channels_with_a_10k_video": g[g.p10k].channel_id.nunique()})
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "r4c_war_era_videos.csv"), index=False)
    print("\nERA\n", t.to_string(index=False))

    v["band"] = pd.cut(v.length_sec / 60, [8, 15, 20, 25, 35, 50, 600], labels=["8-15 min", "15-20 min", "20-25 min", "25-35 min", "35-50 min", "50+ min"], right=False)
    t = v.groupby("band", observed=True).agg(videos=("views", "size"), channels=("channel_id", "nunique"), past_10k=("p10k", "sum"), past_10k_pct=("p10k", lambda s: round(100 * s.mean(), 1)), median_views=("views", "median")).reset_index()
    t.to_csv(os.path.join(OUT, "r4c_war_length.csv"), index=False)
    print("\nLENGTH\n", t.to_string(index=False))

    # uploads before the first 10k video (full history in the feed)
    rss = pd.read_csv(os.path.join(DATA, "r4_young_channel_rss.csv"))
    old = [pd.read_csv(os.path.join(DATA, f)) for f in ("young_channel_rss.csv", "deep_young_channel_rss.csv")]
    rss = pd.concat([rss] + old, ignore_index=True).drop_duplicates(["channel_id", "video_id"])
    rss = rss[rss.channel_id.isin(ch[ch.new].channel_id)]
    n = rss.groupby("channel_id").size()
    rss = rss[rss.channel_id.map(n) < 15].sort_values(["channel_id", "days_ago"], ascending=[True, False])
    rows = []
    for cid, g in rss.groupby("channel_id"):
        g = g.reset_index(drop=True)
        hit = g.index[g.views_exact >= 10000]
        rows.append({"channel_id": cid, "uploads": len(g), "days_since_first": g.days_ago.max(), "first_10k_upload_no": int(hit[0]) + 1 if len(hit) else np.nan,
                     "first_video_views": g.views_exact.iloc[0], "best_views": g.views_exact.max()})
    f = pd.DataFrame(rows).merge(ch[["channel_id", "name", "subscribers", "both"]], on="channel_id")
    f.to_csv(os.path.join(OUT, "r4c_war_first_uploads.csv"), index=False)
    got = f[f.first_10k_upload_no.notna()]
    print(f"\nFIRST UPLOADS: new channels with whole history visible {len(f)}; with a 10k video {len(got)}; of those, first 10k video was upload no. median {got.first_10k_upload_no.median()}, "
          f"within first 3 uploads {int((got.first_10k_upload_no <= 3).sum())}; first video itself past 10k {int((f.first_video_views >= 10000).sum())}")
    print(f.sort_values("best_views", ascending=False).head(15).to_string(index=False))

    new = ch[ch.new]
    print("\nWINNERS VS REST (new channels):")
    for lab, g in [("past both", new[new.both]), ("not", new[~new.both])]:
        print(lab, len(g), "| uploads/week", round(g.per_week.median(), 1), "| minutes", round(g.median_length_min.median(), 1), "| videos", g.total_videos.median(), "| flood", int(g.flag_flood.sum()))
    top = v.sort_values("views", ascending=False).drop_duplicates("title").head(60)
    top[["name", "title", "views", "age_text", "length_text", "era"]].to_csv(os.path.join(OUT, "r4c_war_top_videos.csv"), index=False)


if __name__ == "__main__":
    pd.set_option("display.width", 330, "display.max_columns", 50, "display.max_rows", 400, "display.max_colwidth", 80)
    main()
