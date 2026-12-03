"""Deeper pass, part 3: analysis.

Combines the main sample with the extra state channels (deep_channels.csv) and asks:
  1. Does the one-state result hold in the independent extra sample?
  2. Inside one-state channels: list channels vs "why"/documentary channels.
  3. Inside the same channel: do list videos or non-list videos get more views?
  4. Which states.
  5. How fast new one-state channels reach the thresholds.
  6. Which topics inside one-state channels get views.
  7. Michigan / Great Lakes topic pages.
Tables go to data/tables/deep_*.csv."""
import importlib
import os
import re
import shutil
import sys
import tempfile

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
A = importlib.import_module("04_analyze")
F = importlib.import_module("04b_formats")
DATA = A.DATA
OUT = A.OUT
RET = 0.20
STATES = ("Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|"
          "Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|"
          "Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|"
          "Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|"
          "Virginia|Washington|West Virginia|Wisconsin|Wyoming").split("|")
SPAT = {s: re.compile(r"\b" + s + r"\b" + (r"(?! D\.?C)" if s == "Washington" else ""), re.I) for s in STATES}
# longer names first so "West Virginia" is not counted as "Virginia"
ORDER = sorted(STATES, key=len, reverse=True)
LIST = re.compile(r"^\W*(?:top\s+)?\d+\b", re.I)
TOPICS = {
    "towns / cities / places lists": r"\btowns?\b|\bcities\b|\bcounties\b|\bplaces\b",
    "leaving / dying / worst / hated": r"\bleaving\b|\bexodus\b|\bfleeing\b|\bdying\b|\bnobody wants\b|\bno one wants\b|\bhated\b|\bworst\b|\bregret\w*|\bdon.t move\b",
    "retire / cheap / cost of living": r"\bretire\w*|\bcheap\w*|\baffordable\b|\bcost\b|\$\s?\d",
    "food and restaurants": r"\brestaurants?\b|\beateries\b|\bburgers?\b|\bsteakhouses?\b|\bdiners?\b|\bfoods?\b|\bpizza\b|\bbbq\b|\bbarbecue\b|\bhot dogs?\b",
    "land and water (rivers, lakes, geology, beneath)": r"\brivers?\b|\blakes?\b|\bdrained\b|\bbeneath\b|\bunderground\b|\bgeolog\w+|\bmountains?\b|\bcaves?\b|\bislands?\b",
    "history of a place or building": r"\bhistory\b|\brise and fall\b|\bbuilt\b|\bmansions?\b|\bfactory\b|\bfactories\b|\bmines?\b|\brailroad\b|\bcentury\b|\b1[89]\d\d\b",
    "crime / mob / dangerous": r"\bmob\b|\bmafia\b|\bcrim\w+|\bmurder\w*|\bdangerous\b|\bcold case\b",
    "starts with Why": r"^\W*why\b",
    "starts with How": r"^\W*how\b",
    "hidden / secret / nobody talks about": r"\bhidden\b|\bhiding\b|\bsecrets?\b|\bnobody (?:talks|tells)\b|\bno one (?:talks|tells)\b",
    "strange / weird / forbidden": r"\bstrange\w*|\bweird\w*|\bforbidden\b|\bnot allowed\b|\bcan.t do\b|\billegal\b",
}


def names_state(title, st):
    """True when the title names this state (and 'Virginia' is not part of 'West Virginia', 'Kansas' not part of 'Arkansas')."""
    rest = title
    for s in ORDER:
        if s == st:
            return bool(SPAT[s].search(rest))
        rest = SPAT[s].sub(" ", rest)
    return False


def assign_state(titles):
    titles = [t for t in titles if isinstance(t, str) and t]
    if len(titles) < 3:
        return None, 0.0
    counts = dict.fromkeys(STATES, 0)
    for t in titles:
        rest = t
        for s in ORDER:
            if SPAT[s].search(rest):
                counts[s] += 1
                rest = SPAT[s].sub(" ", rest)
    best = max(counts, key=counts.get)
    return best, counts[best] / len(titles)


def load_all():
    tmp = tempfile.mkdtemp()
    for base, deep in (("channels.csv", "deep_channels.csv"), ("channel_videos.csv", "deep_channel_videos.csv")):
        a = pd.read_csv(os.path.join(DATA, base))
        a["source"] = "main sample"
        parts = [a]
        p = os.path.join(DATA, deep)
        if os.path.exists(p):
            b = pd.read_csv(p)
            b["source"] = "extra state sample"
            parts.append(b)
        pd.concat(parts, ignore_index=True).to_csv(os.path.join(tmp, base), index=False)
    A.DATA = tmp
    ch, v = A.load()
    A.DATA = DATA
    shutil.rmtree(tmp)
    ch = F.tag(ch, v)
    longv = v[v.is_long]
    st = longv.groupby("channel_id")["title"].apply(lambda s: assign_state(list(s)))
    ch["state"] = ch.channel_id.map(lambda c: st.get(c, (None, 0))[0])
    ch["state_share"] = ch.channel_id.map(lambda c: st.get(c, (None, 0))[1])
    ch["one_state"] = ch.state_share >= 0.5
    ls = longv.groupby("channel_id")["title"].apply(lambda s: np.mean([bool(LIST.search(t)) for t in s if isinstance(t, str)]) if len(s) else np.nan)
    ch["list_share"] = ch.channel_id.map(ls)
    ch["style"] = pd.cut(ch.list_share, [-0.01, 0.2, 0.6, 1.0], labels=["mostly not lists (under 20%)", "mixed (20-60% lists)", "mostly lists (over 60%)"])
    v["view_minutes"] = v.views.fillna(0) * v.length_sec.fillna(0) / 60
    ch["est_hours"] = ch.channel_id.map(v.groupby("channel_id")["view_minutes"].sum()).fillna(0) * RET / 60
    ch["both"] = (ch.subscribers >= 1000) & (ch.est_hours >= 4000)
    return ch[ch.english].copy(), v


def summary(g, label):
    small = g[(g.subscribers < 20000) & (g.n_long_6mo >= 3)]
    brk = small[small.max_views_long_6mo >= 50000]
    new = g[g.new]
    new30 = new[new.total_videos <= 30]
    hit = new30[new30.max_views_listed >= 30000]
    strug = new30[~(new30.max_views_listed >= 30000) & ~(new30.median_views_listed >= 1000)]
    conv = g[(g.subscribers < 100000) & (g.subscribers > 0) & (g.total_views > 10000)]
    return {"group": label, "channels": len(g), "small_active": len(small), "with_50k_video": len(brk),
            "breakout_pct": round(100 * len(brk) / len(small), 0) if len(small) else np.nan,
            "breakout_ci95": A.ci(len(brk), len(small)),
            "small_median_of_median_views": small.median_views_long_6mo.median(),
            "new": len(new), "new_le30": len(new30), "new_hit_30k": len(hit),
            "hit_pct": round(100 * len(hit) / len(new30), 0) if len(new30) else np.nan, "hit_ci95": A.ci(len(hit), len(new30)),
            "struggling_pct": round(100 * len(strug) / len(new30), 0) if len(new30) else np.nan,
            "new_at_both": int(new.both.sum()),
            "new_at_both_pct": round(100 * new.both.mean(), 0) if len(new) else np.nan,
            "new_at_both_ci95": A.ci(int(new.both.sum()), len(new)),
            "subs_per_100_views": round(conv.subs_per_100_views.median(), 2) if len(conv) else np.nan}


def main():
    ch, v = load_all()
    one = ch[ch.one_state]
    print("all channels", len(ch), "| one-state channels", len(one), "| by source", one.source.value_counts().to_dict())

    # 1. replication
    rows = [summary(one[one.source == "main sample"], "one-state channels, main sample"),
            summary(one[one.source == "extra state sample"], "one-state channels, extra sample (independent)"),
            summary(one, "one-state channels, both samples"),
            summary(ch[(ch.source == "main sample") & ~ch.one_state & ~ch.niche.isin(A.BASELINE)], "all other channels, main sample")]
    t1 = pd.DataFrame(rows)
    t1.to_csv(os.path.join(OUT, "deep_1_replication.csv"), index=False)
    print("\n1. REPLICATION\n", t1.T.to_string())

    # 2. style
    t2 = pd.DataFrame([summary(g, str(k)) for k, g in one.groupby("style", observed=True)])
    t2.to_csv(os.path.join(OUT, "deep_2_list_vs_not.csv"), index=False)
    print("\n2. LIST CHANNELS VS NOT (one-state channels)\n", t2.T.to_string())

    # 3. within-channel
    small_ids = one[one.subscribers < 20000].channel_id
    vv = v[v.channel_id.isin(small_ids) & v.is_long & (v.age_days_floor >= 7) & v.views.notna()].copy()
    vv["is_list"] = vv.title.apply(lambda t: bool(LIST.search(t)))
    rows = []
    for cid, g in vv.groupby("channel_id"):
        a, b = g[g.is_list].views, g[~g.is_list].views
        if len(a) >= 4 and len(b) >= 4:
            rows.append({"channel_id": cid, "n_list": len(a), "n_other": len(b), "median_list": a.median(), "median_other": b.median()})
    w = pd.DataFrame(rows)
    if len(w):
        w = w.merge(one[["channel_id", "name", "state", "subscribers"]], on="channel_id")
        w["other_wins"] = w.median_other > w.median_list
        w.to_csv(os.path.join(OUT, "deep_3_within_channel_list_vs_other.csv"), index=False)
        k, n = int(w.other_wins.sum()), len(w)
        print(f"\n3. WITHIN CHANNEL: {n} small one-state channels with 4+ list and 4+ non-list videos; non-list median higher in {k} ({A.ci(k, n)}%)")
        print("   median ratio non-list/list:", round((w.median_other / w.median_list.replace(0, np.nan)).median(), 2))
    print("   pooled small one-state videos:", len(vv), "| list:", int(vv.is_list.sum()), "median", vv[vv.is_list].views.median(),
          "10k+", round(100 * (vv[vv.is_list].views >= 10000).mean(), 1), "50k+", round(100 * (vv[vv.is_list].views >= 50000).mean(), 1),
          "| other:", int((~vv.is_list).sum()), "median", vv[~vv.is_list].views.median(),
          "10k+", round(100 * (vv[~vv.is_list].views >= 10000).mean(), 1), "50k+", round(100 * (vv[~vv.is_list].views >= 50000).mean(), 1))

    # 4. states
    rows = []
    for s, g in one.groupby("state"):
        d = summary(g, s)
        d["new_1000_subs"] = int((g[g.new].subscribers >= 1000).sum())
        d["channels_over_20k_subs"] = int((g.subscribers >= 20000).sum())
        rows.append(d)
    t4 = pd.DataFrame(rows).sort_values("channels", ascending=False)
    t4.to_csv(os.path.join(OUT, "deep_4_states.csv"), index=False)
    print("\n4. STATES\n", t4[["group", "channels", "channels_over_20k_subs", "small_active", "with_50k_video", "breakout_pct", "breakout_ci95",
                              "small_median_of_median_views", "new", "new_le30", "new_hit_30k", "new_1000_subs", "new_at_both"]].to_string(index=False))

    # 5. fast start
    rows = []
    for lo, hi in [(0, 14), (15, 30), (31, 61), (62, 92), (93, 183), (184, 365)]:
        g = one[(one.days_since_joined >= lo) & (one.days_since_joined <= hi)]
        k = int(g.both.sum())
        rows.append({"age_days": f"{lo}-{hi}", "one_state_channels": len(g), "with_1000_subs": int((g.subscribers >= 1000).sum()),
                     "with_both": k, "pct_both": round(100 * k / len(g), 0) if len(g) else np.nan, "ci95": A.ci(k, len(g)),
                     "median_subs": g.subscribers.median(), "median_long_views": g.sum_views_listed.median()})
    t5 = pd.DataFrame(rows)
    t5.to_csv(os.path.join(OUT, "deep_5_fast_start_one_state.csv"), index=False)
    print("\n5. FAST START, ONE-STATE CHANNELS\n", t5.to_string(index=False))

    # 6. topics (video level, small one-state channels)
    vv["ch_median"] = vv.groupby("channel_id")["views"].transform("median")
    vv["n_ch"] = vv.groupby("channel_id")["views"].transform("size")
    vv["breakout"] = (vv.views >= 3 * vv.ch_median) & (vv.n_ch >= 8) & (vv.ch_median > 0)
    base10, base50 = (vv.views >= 10000).mean(), (vv.views >= 50000).mean()
    elig = vv[(vv.n_ch >= 8) & (vv.ch_median > 0)]
    rows = [{"topic": "ALL VIDEOS", "videos": len(vv), "channels": vv.channel_id.nunique(), "median_views": vv.views.median(),
             "pct_10k": round(100 * base10, 1), "pct_50k": round(100 * base50, 1),
             "breakout_rate_pct": round(100 * elig.breakout.mean(), 1), "breakout_ci95": ""}]
    topics = dict(TOPICS)
    topics["numbered list"] = LIST.pattern
    for name, pat in topics.items():
        m = vv.title.str.contains(pat, case=False, regex=True)
        g = vv[m]
        ge = elig[elig.title.str.contains(pat, case=False, regex=True)]
        rows.append({"topic": name, "videos": len(g), "channels": g.channel_id.nunique(), "median_views": g.views.median(),
                     "pct_10k": round(100 * (g.views >= 10000).mean(), 1), "pct_50k": round(100 * (g.views >= 50000).mean(), 1),
                     "breakout_rate_pct": round(100 * ge.breakout.mean(), 1) if len(ge) else np.nan,
                     "breakout_ci95": A.ci(int(ge.breakout.sum()), len(ge))})
    t6 = pd.DataFrame(rows)
    t6.to_csv(os.path.join(OUT, "deep_6_topics.csv"), index=False)
    print("\n6. TOPICS (videos of small one-state channels)\n", t6.to_string(index=False))

    one.sort_values(["state", "subscribers"], ascending=[True, False])[
        ["name", "url", "state", "state_share", "source", "style", "list_share", "joined_date", "days_since_joined", "subscribers",
         "total_videos", "total_views", "max_views_listed", "median_views_listed", "est_hours", "both", "new", "country"]].to_csv(
        os.path.join(OUT, "deep_one_state_channels.csv"), index=False)
    ch.to_csv(os.path.join(OUT, "deep_all_channels_with_fields.csv"), index=False)

    # 7. Michigan topics
    p = os.path.join(DATA, "deep_search_results.csv")
    if os.path.exists(p):
        s = pd.read_csv(p)
        m = s[(s.group == "Michigan topics") & s.views.notna()]
        rows = []
        for (q, var), g in m.groupby(["query", "variant"]):
            g = g.drop_duplicates("video_id")
            rows.append({"query": q, "variant": var, "videos": len(g), "channels": g.channel_id.nunique(),
                         "median_views": g.views.median(), "pct_10k": round(100 * (g.views >= 10000).mean(), 0),
                         "pct_50k": round(100 * (g.views >= 50000).mean(), 0), "pct_under_1k": round(100 * (g.views < 1000).mean(), 0)})
        t7 = pd.DataFrame(rows).sort_values(["variant", "median_views"], ascending=[True, False])
        t7.to_csv(os.path.join(OUT, "deep_7_michigan_topics.csv"), index=False)
        print("\n7. MICHIGAN TOPICS\n", t7.to_string(index=False))
        rows = []
        for (grp, var), g in s[(s.group != "Michigan topics") & s.views.notna()].groupby(["group", "variant"]):
            st = grp.replace(" state", "")
            g = g[g.title.fillna("").map(lambda t: names_state(t, st))].drop_duplicates("video_id")
            if len(g):
                rows.append({"state": st, "variant": var, "videos": len(g), "channels": g.channel_id.nunique(),
                             "median_views": g.views.median(), "pct_10k": round(100 * (g.views >= 10000).mean(), 0),
                             "pct_50k": round(100 * (g.views >= 50000).mean(), 0)})
        t8 = pd.DataFrame(rows)
        t8.to_csv(os.path.join(OUT, "deep_8_state_pages.csv"), index=False)
        piv = t8.pivot(index="state", columns="variant", values="median_views")
        print("\n8. STATE PAGES median views\n", piv.sort_values(piv.columns[-1], ascending=False).to_string())


if __name__ == "__main__":
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 400, "display.max_colwidth", 60)
    main()
