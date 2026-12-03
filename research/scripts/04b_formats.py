"""Second cut of the same channels: by FORMAT instead of by search keyword.
A channel gets a format when at least 40% of its listed long-video titles match that
format's word pattern (the best-matching format wins; otherwise "mixed / other").
This is a rough, rule-based label written by me, not something YouTube provides."""
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import importlib
A = importlib.import_module("04_analyze")

STATES = ("alabama|alaska|arizona|arkansas|california|colorado|connecticut|delaware|florida|georgia|hawaii|idaho|"
          "illinois|indiana|iowa|kansas|kentucky|louisiana|maine|maryland|massachusetts|michigan|minnesota|mississippi|"
          "missouri|montana|nebraska|nevada|new hampshire|new jersey|new mexico|new york|north carolina|north dakota|"
          "ohio|oklahoma|oregon|pennsylvania|rhode island|south carolina|south dakota|tennessee|texas|utah|vermont|"
          "virginia|washington|west virginia|wisconsin|wyoming|appalachia\\w*|new england|midwest\\w*|ozarks?|"
          "great lakes|lake (?:superior|michigan|erie|huron|ontario)|ontario|alberta|quebec|british columbia|canada|canadian")
FORMATS = {
    # order matters only for ties
    "invented stories (fiction told as tales)": r"mail-order|\bbride\b|\bwidow\w*|\bcowboy\b|\brancher\b|\bshe (?:bought|said|walked|whispered|was)\b|\bhe (?:bought|said|offered|expected|pressed)\b|they laughed|everyone (?:laughed|called)|\bmy (?:husband|wife|son|daughter|mother-in-law|family)\b|apache (?:woman|widow|girl)|\bshe bought\b|\bceo\b|single (?:dad|mom)|until (?:she|he) ",
    "sleep history (1-3 hour narrations)": r"\bsleep\b|fall asleep|bedtime|\bcalm\b.*history|boring history",
    "US states, towns and regions": r"\b(?:" + STATES + r")\b",
    "everyday life in past decades (nostalgia)": r"\b(?:18|19)\d0s\b|\b[2-9]0s\b|\bgrandma\w*|\bgrandpa\w*|\bmom (?:made|served)\b|\bboomers?\b|\bvanished forever\b|\bnever see again\b|\b\d+ years ago\b|\bold[- ]school\b|\bold[- ]houses?\b|\bvictorian\b|\bmedieval people\b|\bcolonial\b|\bpioneers?\b|\bmountain men\b|\bwhat life was (?:really )?like\b|\beveryday life\b|\bhow (?:did )?(?:people|families|they) (?:slept|survived?|lived?|stay(?:ed)? warm)\b|\bforgotten (?:things|foods|rooms|meals|desserts|candies|snacks|stores|restaurants)\b|\bwe (?:still )?miss\b",
    "science and space explainers": r"\bphysic\w*|\bquantum\b|black holes?|\buniverse\b|\beinstein\b|\bgalax\w+|\bplanets?\b|\bnasa\b|\bcosm\w+|\batoms?\b|\belectrons?\b|\bgravity\b|\bspace-?time\b|\bsolar\b|\btelescope\b|\bmars\b|\bjupiter\b|\bneutron\b|\bspeed of light\b|\bjames webb\b|\bvoyager\b|\bdeep sea\b|\bocean(?:'s)? (?:floor|depths?)\b",
    "war and military history": r"\bww2\b|\bwwii\b|\bww1\b|world war|\bbattle\b|\bsoviet\w*|\bgerman\w*|\bnazi\w*|\barmy\b|\bnavy\b|\btanks?\b|\bfighter\b|\bsniper\w*|\bsoldiers?\b|\bmarines?\b|\bluftwaffe\b|\bpilots?\b|\bcold war\b|\bvietnam\b|\bnapoleon\w*|\bcivil war\b|\bu-boat\w*|\bdestroyers?\b|\bcarriers?\b|\bbombers?\b",
    "megaprojects, machines and how things are built": r"\bmega ?projects?\b|\bskyscrapers?\b|\bbridges?\b|\btunnels?\b|\bdams?\b|\bconstruction\b|\bbuilt\b|\bbuilding the\b|\bmachines?\b|\bfactor(?:y|ies)\b|\bhow .* (?:is|are) made\b|\bengineering\b|\bexcavators?\b|\bcranes?\b|\blocomotives?\b|\btractors?\b|\brailroads?\b|\brailways?\b|\bports?\b|\bmines?\b|\bmining\b|\bsteel\b",
    "ancient mysteries (Sumerians, lost civilizations)": r"\bsumerian\w*|\banunnaki\b|\bnephilim\b|\bgöbekli\b|\bgobekli\b|\blost civili[sz]ations?\b|\benoch\b|\btartaria\w*|\bancient (?:egypt\w*|aliens?|humans?|texts?|tablets?)\b|\bbible\b|\bpyramids?\b|\batlantis\b",
    "countries, economies and maps": r"\beconom\w+|\bgdp\b|\bpoor\b|\brich(?:er|est)?\b|\bborders?\b|\bgeograph\w+|\bcountr(?:y|ies)\b|\bwhy (?:is|does|did) (?:china|russia|india|japan|germany|africa|europe|america)\b",
    "wildlife and nature films": r"\bwildlife\b|\bdocumentary 4k\b|\b4k\b.*(?:nature|wildlife|documentary)|\banimals?\b|\bpredators?\b|\bjungle\b|\bsafari\b|\blions?\b|\bwolves\b|\bbears?\b",
}


def tag(ch, v):
    longv = v[v.is_long | v.length_sec.isna()]
    pats = {k: re.compile(p, re.I) for k, p in FORMATS.items()}
    rows = {}
    for cid, g in longv.groupby("channel_id"):
        titles = [t for t in g.title if isinstance(t, str) and t]
        if len(titles) < 3:
            rows[cid] = ("too few videos to label", 0.0)
            continue
        best, share = "mixed / other", 0.0
        for k, p in pats.items():
            s = sum(bool(p.search(t)) for t in titles) / len(titles)
            if s > share:
                best, share = k, s
        rows[cid] = (best, share) if share >= 0.4 else ("mixed / other", share)
    ch["format"] = ch.channel_id.map(lambda c: rows.get(c, ("too few videos to label", 0))[0])
    ch["format_share"] = ch.channel_id.map(lambda c: rows.get(c, ("", 0))[1])
    return ch


def table(ch):
    e = ch[ch.english]
    rows = []
    for f, g in e.groupby("format"):
        small = g[(g.subscribers < 20000) & (g.n_long_6mo >= 3)]
        brk = small[small.max_views_long_6mo >= 50000]
        new = g[g.new]
        new30 = new[new.total_videos <= 30]
        hit = new30[new30.max_views_listed >= 30000]
        strug = new30[~(new30.max_views_listed >= 30000) & ~(new30.median_views_listed >= 1000)]
        conv = g[(g.subscribers < 100000) & (g.subscribers > 0) & (g.sum_views_listed > 10000)]
        rows.append({
            "format": f, "channels": len(g),
            "small_active": len(small), "small_with_50k_video": len(brk),
            "breakout_share_pct": round(100 * len(brk) / len(small), 0) if len(small) else np.nan,
            "breakout_ci95": A.ci(len(brk), len(small)),
            "new_channels": len(new), "new_le30_videos": len(new30), "new_with_hit_30k": len(hit),
            "hit_share_pct": round(100 * len(hit) / len(new30), 0) if len(new30) else np.nan,
            "hit_ci95": A.ci(len(hit), len(new30)),
            "struggling_share_pct": round(100 * len(strug) / len(new30), 0) if len(new30) else np.nan,
            "new_with_1000_subs": int((new.subscribers >= 1000).sum()),
            "median_subs_per_100_long_views": round(conv.subs_per_100_listed_views.median(), 2) if len(conv) else np.nan,
            "median_video_minutes": round(g.median_length_min.median(), 0)})
    t = pd.DataFrame(rows).sort_values("breakout_share_pct", ascending=False)
    t.to_csv(os.path.join(A.OUT, "formats_summary.csv"), index=False)
    ch[["channel_id", "name", "url", "niche", "format", "format_share", "subscribers", "total_videos", "joined_date",
        "days_since_joined", "total_views", "sum_views_listed", "max_views_listed", "median_views_listed", "new"]].to_csv(
        os.path.join(A.OUT, "channel_formats.csv"), index=False)
    return t


if __name__ == "__main__":
    ch, v = A.load()
    ch = tag(ch, v)
    print(table(ch).to_string(index=False))
    if len(sys.argv) > 1:
        for f in sorted(set(ch.format)):
            g = ch[(ch.format == f)].sort_values("max_views_listed", ascending=False)
            print("\n##", f, len(g))
            for r in g.head(int(sys.argv[1])).itertuples():
                t = v[v.channel_id == r.channel_id].sort_values("views", ascending=False).head(1)
                print(f"   {r.name[:28]:<28} {r.niche[:14]:<14} share {r.format_share:.2f} | " + " | ".join(str(x.title)[:80] for x in t.itertuples()))
