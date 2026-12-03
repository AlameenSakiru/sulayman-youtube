"""Round four, part two: sub-formats inside each direction, risk flags, and speed from first upload.

Reads data/tables/r4_all_channels.csv and r4_videos.csv (written by 21_r4_analyze.py).
Each long-video title gets one sub-format tag by the word rules below (first rule that matches wins);
a channel's sub-format is its most common tag when that tag covers 40%+ of its titles, otherwise 'mixed'.
Risk flags per channel (public-page proxies, NOT YouTube's own verdict):
  copied      3+ titles that also appear word for word on another channel
  real_name   20%+ of titles carry a living or famous scientist's name (Feynman, Brian Cox, Brian Greene ...)
  claims      20%+ of titles make a discovery or breaking-news claim ('just found', '1 minute ago' ...)
  flood       7+ uploads a week (from exact upload dates) or 60+ videos within 92 days of creation
'clean' = none of the four. Tables go to data/tables/r4b_*.csv."""
import importlib
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
A = importlib.import_module("04_analyze")
D = importlib.import_module("10_deep_analyze")
DATA, OUT = A.DATA, A.OUT
P, E, W = "physics and space explainers", "everyday life in the past", "Cold War and military machines"
REAL = r"feynman|brian greene|brian cox|neil degrasse|degrasse|tyson|susskind|penrose|sagan|michio|kaku|sean carroll|kip thorne|thorne|hawking|elon musk"
NEWS = r"just (?:found|discovered|announced|dropped|revealed|confirmed|detected|captured|saw|made)|\d+ (?:minute|min|hour)s? ago|scientists (?:just|finally)|nasa (?:just|finally)|finally (?:found|revealed|solved|admit)|bombshell|terrifying|horrifying|latest from"
OFF = r"cold case|disappeared|murder|killer|missing|vanished without|movies?\b|films?\b|songs?\b|music|remix|jazz|playlist|deleted scene|full classic|interview"
SUB = {
    P: [("names a real scientist", REAL),
        ("discovery or news claims", NEWS),
        ("'every / most ... explained' lists", r"\bevery\b|\ball\b.*explained|\bmost\b|strangest|scariest|creepiest|worst|biggest|types? of"),
        ("plain concept questions", r"^(?:why|what|where|how|if|can|is|are|does|do)\b|\?|explained|actually|really|never|not what")],
    E: [("off-topic (crime, films, music)", OFF),
        ("'if you were born / a teenager in ...' life stories", r"if you (?:were|turned|graduated|grew)|born in|your life|this was your|was your"),
        ("old houses and home know-how", r"old[- ]house|\bhomes?\b|\bhouses?\b|rooms?\b|barn|crawlspace|threshold|builders"),
        ("'N forgotten things' lists", r"^\W*\d+\b.*(?:forgotten|vanished|gone|disappeared|miss|nobody|no one|never see|knew|remembers?)|^\W*\d+ (?:forgotten|things|places|ways)"),
        ("a year or era of daily life", r"\b(?:18|19)\d\d\b|\d0s\b|years ago|what life|life in|a day in|how (?:people|americans|families|the poor)|victorian|depression")],
    W: [("the other side's view", r"(?:what|how|when|why) (?:did )?(?:the )?(?:soviets?|germans?|japanese|russians?|nazis?|hitler|stalin|kgb|luftwaffe|wehrmacht)\b.*(?:thought|saw|realized?|feared|reacted|said|knew|believed|felt|understand|learned)|couldn.t (?:believe|understand)|(?:shocked|stunned|terrified|humiliated)|really thought|pov you are|your life as"),
        ("whole wars or battles explained", r"entire|explained|full story|day by day|on the map|complete history|history of|\bevery\b|ranked|deadliest"),
        ("machines: how they were built and worked", r"inside (?:the|a)|how .*(?:built|worked|works)|carriers?|destroyers?|battleships?|\btanks?\b|bombers?|fighters?\b|submarines?|engines?|aircraft|\bjets?\b|missiles?|rifles?|weapons?|shermans?|panthers?|tigers?\b|hellcat|mustang|spitfire|u-boats?|warships?|\bguns?\b|artillery|helicopters?|factory|production"),
        ("single battles and soldier stories", r".")],
}
COLD = r"cold war|soviets?|ussr|kgb|\bcia\b|mig-?\d|nuclear|vietnam|korean?|sr-71|u-2|b-52|berlin wall|cuban"
SEASON = r"christmas|halloween|thanksgiving|winter|holiday|santa|december|snow"


DESIG = r"\b(?:[A-Z]{1,2}|Su|MiG|Tu|Yak|Il|Ki|Me|Bf|Fw|Ju|He)-\d{1,3}\b"


def tag(title, rules):
    for name, pat in rules:
        if re.search(pat, title, re.I):
            return name
        if name.startswith("machines") and re.search(DESIG, title):
            return name
    return "other"


def main():
    ch = pd.read_csv(os.path.join(OUT, "r4_all_channels.csv"))
    v = pd.read_csv(os.path.join(OUT, "r4_videos.csv"))
    v["sub"] = [tag(t, SUB[d]) for t, d in zip(v.title, v.direction)]
    v["real"] = v.title.str.contains(REAL, case=False)
    v["news"] = v.title.str.contains(NEWS, case=False)
    v["cold"] = v.title.str.contains(COLD, case=False)
    v["season"] = v.title.str.contains(SEASON, case=False)
    sh = v.groupby(["channel_id", "sub"]).size().unstack(fill_value=0)
    top, share = sh.idxmax(axis=1), sh.max(axis=1) / sh.sum(axis=1)
    ch = ch[ch.direction.isin([P, E, W])].copy()
    ch["sub"] = np.where(ch.channel_id.map(share) >= 0.4, ch.channel_id.map(top), "mixed")
    m = v.groupby("channel_id")[["real", "news", "cold", "season"]].mean()
    ch = ch.join(m, on="channel_id")
    oldest = v.groupby("channel_id").age_days_floor.max()
    listed = v.groupby("channel_id").size()
    ch["first_days"] = np.where(ch.n < 15, ch["first"], np.nan)  # exact only when all uploads are in the 15-item feed
    ch["flag_copied"] = ch.dup_titles >= 3
    ch["flag_real_name"] = ch.real >= 0.2
    ch["flag_claims"] = ch.news >= 0.2
    ch["flag_flood"] = (ch.per_week >= 7) | ((ch.total_videos >= 60) & (ch.days_since_joined <= 92))
    ch["clean"] = ~(ch.flag_copied | ch.flag_real_name | ch.flag_claims | ch.flag_flood)
    ch.to_csv(os.path.join(OUT, "r4b_channels.csv"), index=False)
    cols = ["group", "channels", "small_active", "with_50k_video", "breakout_pct", "breakout_ci95", "new", "new_le30", "new_hit_30k", "hit_pct", "struggling_pct",
            "new_at_both", "new_at_both_pct", "new_at_both_ci95", "subs_per_100_views"]

    # 1. risk flags per direction
    rows = []
    for d in [P, E, W]:
        g = ch[ch.direction == d]
        n = g[g.new]
        rows.append({"direction": d, "channels": len(g), "copied_pct": round(100 * g.flag_copied.mean()), "real_name_pct": round(100 * g.flag_real_name.mean()),
                     "claims_pct": round(100 * g.flag_claims.mean()), "flood_pct": round(100 * g.flag_flood.mean()), "any_flag_pct": round(100 * (~g.clean).mean()),
                     "new_channels": len(n), "new_any_flag_pct": round(100 * (~n.clean).mean()),
                     "new_at_both": int(n.both.sum()), "of_those_clean": int((n.both & n.clean).sum())})
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "r4b_risk_flags.csv"), index=False)
    print("RISK FLAGS\n", t.to_string(index=False))

    # 2. clean vs flagged
    rows = []
    for d in [P, E, W]:
        for lab, g in [("clean", ch[(ch.direction == d) & ch.clean]), ("flagged", ch[(ch.direction == d) & ~ch.clean])]:
            s = D.summary(g, d)
            s["kind"] = lab
            rows.append(s)
    t = pd.DataFrame(rows)[["kind"] + cols]
    t.to_csv(os.path.join(OUT, "r4b_clean_vs_flagged.csv"), index=False)
    print("\nCLEAN VS FLAGGED\n", t.to_string(index=False))

    # 3. sub-formats
    rows = []
    for d in [P, E, W]:
        for sname, g in ch[ch.direction == d].groupby("sub"):
            s = D.summary(g, sname)
            n = g[g.new]
            s.update({"direction": d, "any_flag_pct": round(100 * (~g.clean).mean()), "copied_pct": round(100 * g.flag_copied.mean()),
                      "new_at_both_clean": int((n.both & n.clean).sum()), "new_clean": int(n.clean.sum()),
                      "median_minutes": round(g.median_length_min.median(), 1), "uploads_per_week_new": round(n.per_week.median(), 1),
                      "aged_30_or_less": int((g.days_since_joined <= 30).sum()), "le30_with_1000_subs": int(((g.days_since_joined <= 30) & (g.subscribers >= 1000)).sum())})
            rows.append(s)
    t = pd.DataFrame(rows)[["direction"] + cols + ["any_flag_pct", "copied_pct", "new_clean", "new_at_both_clean", "median_minutes", "uploads_per_week_new", "aged_30_or_less", "le30_with_1000_subs"]]
    t.to_csv(os.path.join(OUT, "r4b_subformats.csv"), index=False)
    print("\nSUB-FORMATS\n", t.drop(columns=["breakout_ci95"]).to_string(index=False))

    # 4. speed by exact channel age (days since the channel was created; the first upload cannot be earlier)
    rows = []
    for d in [P, E, W]:
        g = ch[ch.direction == d]
        for lo, hi in [(0, 14), (15, 21), (22, 30), (31, 45), (46, 60), (61, 92)]:
            a = g[(g.days_since_joined >= lo) & (g.days_since_joined <= hi)]
            rows.append({"direction": d, "channel_age_days": f"{lo}-{hi}", "channels": len(a), "with_100k_views": int((a.total_views >= 100000).sum()),
                         "with_1000_subs": int((a.subscribers >= 1000).sum()), "with_both": int(a.both.sum()),
                         "pct_both": round(100 * a.both.mean()) if len(a) else np.nan, "ci95": A.ci(int(a.both.sum()), len(a)),
                         "with_both_and_clean": int((a.both & a.clean).sum())})
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "r4b_speed_by_channel_age.csv"), index=False)
    print("\nSPEED\n", t.to_string(index=False))
    rows = []
    for d in [P, E, W]:
        g = ch[ch.direction == d]
        for hi in (21, 30, 45):
            a = g[g.days_since_joined <= hi]
            rows.append({"direction": d, "channel_age": f"{hi} days or less", "channels": len(a), "with_1000_subs": int((a.subscribers >= 1000).sum()),
                         "with_both": int(a.both.sum()), "pct_both": round(100 * a.both.mean()) if len(a) else np.nan, "ci95": A.ci(int(a.both.sum()), len(a))})
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "r4b_speed_cumulative.csv"), index=False)
    print("\nSPEED CUMULATIVE\n", t.to_string(index=False))

    # 5. Cold War vs WW2 inside the war direction; seasonal inside everyday life
    g = ch[ch.direction == W].copy()
    g["era"] = np.where(g.cold >= 0.5, "mostly Cold War and after", np.where(g.cold <= 0.15, "mostly the World Wars", "both"))
    t = pd.DataFrame([dict(D.summary(x, k)) for k, x in g.groupby("era")])[cols]
    t.to_csv(os.path.join(OUT, "r4b_war_era.csv"), index=False)
    print("\nWAR ERA\n", t.to_string(index=False))
    g = ch[ch.direction == E].copy()
    g["seasonal"] = np.where(g.season >= 0.3, "30%+ seasonal titles", "under 30% seasonal")
    t = pd.DataFrame([dict(D.summary(x, k)) for k, x in g.groupby("seasonal")])[cols]
    t.to_csv(os.path.join(OUT, "r4b_everyday_seasonal.csv"), index=False)
    print("\nSEASONAL\n", t.to_string(index=False))

    # 6. list of new channels past both, with flags
    w = ch[ch.new & ch.both].sort_values(["direction", "first_days"])
    w[["direction", "sub", "name", "url", "days_since_joined", "first_days", "subscribers", "total_videos", "total_views", "est_hours", "median_length_min", "per_week",
       "flag_copied", "flag_real_name", "flag_claims", "flag_flood", "clean", "country"]].to_csv(os.path.join(OUT, "r4b_new_channels_past_both.csv"), index=False)
    print("\nNEW PAST BOTH\n", w[["direction", "sub", "name", "days_since_joined", "first_days", "subscribers", "total_videos", "total_views", "per_week", "flag_copied", "flag_real_name", "flag_claims", "flag_flood"]].to_string(index=False))


if __name__ == "__main__":
    pd.set_option("display.width", 330, "display.max_columns", 50, "display.max_rows", 400, "display.max_colwidth", 60)
    main()
