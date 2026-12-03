"""Deeper pass, part 4: the wave of new one-state channels looked at closely.

Reads data/tables/deep_all_channels_with_fields.csv (written by 10_deep_analyze.py), the two video files
and the two RSS files. Tables go to data/tables/deep2_*.csv.

  a. cleaned group: one-state channels without sports shows, radio, TV, estate agents (rule below)
  b. fair reference: main-sample channels found the same way (this-month searches)
  c. how the extra channels were found (ranked page or newest-uploads page) and whether that changes the result
  d. days since FIRST UPLOAD (exact, from the RSS feed) against subscribers and views
  e. new channels at both thresholds against the rest: length, pace, share of lists
  f. look-alike names (same second word in several states)
  g. states: new channels only, plus video-level numbers and population
  h. topics inside new one-state channels"""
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
NOT_EXPLAINER = re.compile(r"locked on|podcast|sports|football|radio|247|illustrated|weather|broadcasting|official|"
                           r"walks and|walking|politically|texas standard|the fan\b|sooners|bulldogs|volunteers|"
                           r"living (?:in|with|the)|a guide to|insider$|sightseeing|hitch hiking|survival", re.I)
# resident population, millions, 2020 census rounded (from general knowledge, not measured here)
POP = {"Alabama": 5.0, "Alaska": 0.7, "Arizona": 7.2, "Arkansas": 3.0, "California": 39.5, "Colorado": 5.8, "Connecticut": 3.6,
       "Delaware": 1.0, "Florida": 21.5, "Georgia": 10.7, "Hawaii": 1.5, "Idaho": 1.8, "Illinois": 12.8, "Indiana": 6.8,
       "Iowa": 3.2, "Kansas": 2.9, "Kentucky": 4.5, "Louisiana": 4.7, "Maine": 1.4, "Maryland": 6.2, "Massachusetts": 7.0,
       "Michigan": 10.1, "Minnesota": 5.7, "Mississippi": 3.0, "Missouri": 6.2, "Montana": 1.1, "Nebraska": 2.0, "Nevada": 3.1,
       "New Hampshire": 1.4, "New Jersey": 9.3, "New Mexico": 2.1, "New York": 20.2, "North Carolina": 10.4,
       "North Dakota": 0.8, "Ohio": 11.8, "Oklahoma": 4.0, "Oregon": 4.2, "Pennsylvania": 13.0, "Rhode Island": 1.1,
       "South Carolina": 5.1, "South Dakota": 0.9, "Tennessee": 6.9, "Texas": 29.1, "Utah": 3.3, "Vermont": 0.6,
       "Virginia": 8.6, "Washington": 7.7, "West Virginia": 1.8, "Wisconsin": 5.9, "Wyoming": 0.6}


def load():
    ch = pd.read_csv(os.path.join(OUT, "deep_all_channels_with_fields.csv"))
    ch["explainer"] = ch.one_state & (ch.total_videos <= 300) & ~ch.name.fillna("").str.contains(NOT_EXPLAINER)
    v = pd.concat([pd.read_csv(os.path.join(DATA, f)) for f in ("channel_videos.csv", "deep_channel_videos.csv")
                   if os.path.exists(os.path.join(DATA, f))], ignore_index=True).drop_duplicates(["channel_id", "video_id"])
    rss = pd.concat([pd.read_csv(os.path.join(DATA, f)) for f in ("young_channel_rss.csv", "deep_young_channel_rss.csv")
                     if os.path.exists(os.path.join(DATA, f))], ignore_index=True).drop_duplicates(["channel_id", "video_id"])
    return ch, v, rss


def main():
    ch, v, rss = load()
    one = ch[ch.one_state]
    ex = ch[ch.explainer]
    print(f"one-state {len(one)}, removed as not the explainer type {len(one) - len(ex)}, kept {len(ex)}; new among kept {int(ex.new.sum())}")
    one[~one.explainer][["name", "url", "state", "subscribers", "total_videos"]].to_csv(os.path.join(OUT, "deep2_removed_not_explainer.csv"), index=False)

    # a + b
    main_ids_month = set(pd.read_csv(os.path.join(DATA, "search_results.csv")).query("variant == 'month_long'").channel_id)
    ref = ch[(ch.source == "main sample") & ~ch.one_state & ~ch.niche.isin(A.BASELINE)]
    rows = [D.summary(ex[ex.source == "main sample"], "one-state explainer channels, main sample"),
            D.summary(ex[ex.source == "extra state sample"], "one-state explainer channels, extra sample"),
            D.summary(ex, "one-state explainer channels, both"),
            D.summary(ref, "all other channels, main sample"),
            D.summary(ref[ref.channel_id.isin(main_ids_month)], "all other channels found on this-month pages (like for like)")]
    ta = pd.DataFrame(rows)
    ta.to_csv(os.path.join(OUT, "deep2_a_replication_clean.csv"), index=False)
    print("\nA/B\n", ta.T.to_string())

    # lists against other videos, on the cleaned group
    ts = pd.DataFrame([D.summary(g, str(k)) for k, g in ex.groupby("style", observed=True)])
    ts.to_csv(os.path.join(OUT, "deep2_b_list_vs_not_clean.csv"), index=False)
    print("\nLIST STYLE (cleaned group)\n", ts.T.to_string())

    # crowding: same age (31-61 days), by how many recently started channels were already in the state
    recent = ex[ex.new.astype(bool) | ex.restarted.astype(bool)]
    a = ex[(ex.days_since_joined >= 31) & (ex.days_since_joined <= 61)].copy()
    a["earlier"] = [int(((ex.state == r.state) & (ex.days_since_joined > r.days_since_joined) & (ex.days_since_joined <= 183)).sum()) for r in a.itertuples()]
    rows = []
    for lab, g in [("none", a[a.earlier == 0]), ("one or two", a[(a.earlier >= 1) & (a.earlier <= 2)]), ("three or more", a[a.earlier >= 3])]:
        rows.append({"earlier_channels_in_state_joined_within_183_days": lab, "channels_aged_31_to_61_days": len(g), "at_both": int(g.both.sum()),
                     "pct": round(100 * g.both.mean(), 0) if len(g) else np.nan, "ci95": A.ci(int(g.both.sum()), len(g)),
                     "median_typical_video": g.median_views_listed.median()})
    tcw = pd.DataFrame(rows)
    tcw.to_csv(os.path.join(OUT, "deep2_j_crowding_same_age.csv"), index=False)
    print("\nCROWDING, same age\n", tcw.to_string(index=False))
    print("   one-state channels joined in the last 61 days:", int((ex.days_since_joined <= 61).sum()), "of", len(ex),
          "| started recently (new or restarted):", len(recent))

    # c. how found
    s = pd.read_csv(os.path.join(DATA, "deep_search_results.csv"))
    var = s.groupby("channel_id")["variant"].agg(set)
    best = s.groupby("channel_id")["views"].max()
    e2 = ex[ex.source == "extra state sample"].copy()
    e2["found"] = e2.channel_id.map(lambda c: "newest-uploads page only" if var.get(c, set()) <= {"towns_new"} else
                                    ("ranked pages only" if "towns_new" not in var.get(c, set()) else "both"))
    tc = pd.DataFrame([D.summary(g, k) for k, g in e2.groupby("found")])
    tc.to_csv(os.path.join(OUT, "deep2_c_by_how_found.csv"), index=False)
    print("\nC\n", tc.T.to_string())

    # d. days since first upload
    r = rss.groupby("channel_id").agg(n=("video_id", "size"), first=("days_ago", "max"), last=("days_ago", "min"), views=("views_exact", "sum"))
    r = r[r.n < 15]   # the feed holds the latest 15, so fewer than 15 means the first upload is in it
    d = ex.merge(r, left_on="channel_id", right_index=True)
    d["per_week"] = d.n / d["first"].clip(lower=1) * 7
    rows = []
    for lo, hi in [(0, 14), (15, 21), (22, 30), (31, 45), (46, 61), (62, 120)]:
        g = d[(d["first"] >= lo) & (d["first"] < hi + 1)]
        rows.append({"days_since_first_upload": f"{lo}-{hi}", "channels": len(g), "median_uploads": g.n.median(),
                     "median_views_exact": g.views.median(), "with_100k_views": int((g.views >= 100000).sum()),
                     "with_240k_views": int((g.views >= 240000).sum()),
                     "with_1000_subs": int((g.subscribers >= 1000).sum()), "with_both": int(g.both.sum()),
                     "median_subs": g.subscribers.median()})
    td = pd.DataFrame(rows)
    td.to_csv(os.path.join(OUT, "deep2_d_days_since_first_upload.csv"), index=False)
    print("\nD (channels whose whole upload history is in the feed)\n", td.to_string(index=False))
    fast = d[d["first"] <= 30].sort_values("views", ascending=False)
    fast[["name", "url", "state", "first", "n", "views", "subscribers", "list_share", "country"]].to_csv(os.path.join(OUT, "deep2_d_channels_first_30_days.csv"), index=False)
    print(fast[["name", "state", "first", "n", "views", "subscribers", "list_share"]].head(25).to_string(index=False))

    # e. winners against the rest (new explainer channels)
    new = ex[ex.new].copy()
    cad = rss.groupby("channel_id").agg(n=("video_id", "size"), span=("days_ago", lambda x: x.max() - x.min()))
    cad["per_week"] = (cad.n - 1) / cad.span.clip(lower=1) * 7
    new["per_week"] = new.channel_id.map(cad.per_week)
    vv = v[v.channel_id.isin(new.channel_id)]
    new["median_len"] = new.channel_id.map(vv.groupby("channel_id").length_sec.median() / 60)
    new["first_video_views"] = new.channel_id.map(vv.sort_values("age_days_floor").groupby("channel_id").views.last())
    rows = []
    for label, g in [("at 1,000 subs and est. 4,000 hours", new[new.both]), ("not there yet", new[~new.both])]:
        rows.append({"group": label, "channels": len(g), "median_age_days": g.days_since_joined.median(), "median_videos": g.total_videos.median(),
                     "uploads_per_week_median": round(g.per_week.median(), 1), "per_week_p25": round(g.per_week.quantile(.25), 1),
                     "per_week_p75": round(g.per_week.quantile(.75), 1),
                     "median_video_minutes": round(g.median_len.median(), 0), "minutes_p25": round(g.median_len.quantile(.25), 0),
                     "minutes_p75": round(g.median_len.quantile(.75), 0),
                     "median_list_share_pct": round(100 * g.list_share.median(), 0),
                     "median_subs": g.subscribers.median(), "median_total_views": g.total_views.median(),
                     "subs_per_100_views": round((100 * g.subscribers / g.total_views).median(), 2)})
    te = pd.DataFrame(rows)
    te.to_csv(os.path.join(OUT, "deep2_e_winners_vs_rest.csv"), index=False)
    print("\nE\n", te.T.to_string())
    # same age band only (31-92 days), to take age out
    band = new[(new.days_since_joined >= 31)]
    print("   age 31-92 only: winners", int(band.both.sum()), "of", len(band),
          "| per week", round(band[band.both].per_week.median(), 1), "vs", round(band[~band.both].per_week.median(), 1),
          "| minutes", round(band[band.both].median_len.median(), 0), "vs", round(band[~band.both].median_len.median(), 0),
          "| list share", round(band[band.both].list_share.median(), 2), "vs", round(band[~band.both].list_share.median(), 2),
          "| videos", band[band.both].total_videos.median(), "vs", band[~band.both].total_videos.median())
    # subs per 100 views among new explainer channels with real traffic
    t = new[new.total_views >= 50000]
    q = (100 * t.subscribers / t.total_views)
    print("   subs per 100 views, new explainer channels with 50k+ views: n", len(t), "median", round(q.median(), 2), "p25", round(q.quantile(.25), 2), "p75", round(q.quantile(.75), 2))
    print("   views at which they crossed? channels with 1,000+ subs: lowest total views", new[new.subscribers >= 1000].total_views.min(),
          "median", new[new.subscribers >= 1000].total_views.median(), "| channels with 240k+ views but under 1,000 subs:",
          int(((new.total_views >= 240000) & (new.subscribers < 1000)).sum()), "of", int((new.total_views >= 240000).sum()))

    # f. look-alike names
    def tail(name, state):
        t = re.sub(re.escape(state), "", str(name), flags=re.I)
        return re.sub(r"[^a-z ]", "", t.lower()).strip()
    ex2 = ex.copy()
    ex2["name_rest"] = [tail(n, s) for n, s in zip(ex2.name, ex2.state)]
    f = ex2[ex2.name_rest != ""].groupby("name_rest").agg(channels=("name", "size"), states=("state", lambda x: ", ".join(sorted(set(x)))),
                                                         new=("new", "sum"), at_both=("both", "sum"), countries=("country", lambda x: ", ".join(sorted(set(x.dropna())))))
    f = f[f.channels >= 2].sort_values("channels", ascending=False)
    f.to_csv(os.path.join(OUT, "deep2_f_lookalike_names.csv"))
    print("\nF look-alike names\n", f.head(30).to_string())
    print("   channels in a look-alike family:", int(f.channels.sum()), "of", len(ex2), "| new explainer channels in a family:",
          int(ex2[ex2.name_rest.isin(f.index)].new.sum()), "of", int(ex2.new.sum()))
    print("   country shown, new explainer channels:", new.country.fillna("not shown").value_counts().head(8).to_dict())

    # g. states
    vx = v[v.channel_id.isin(new.channel_id) & (v.length_sec >= 480) & v.views.notna()].copy()
    vx = vx[pd.to_numeric(vx.age_days_floor, errors="coerce") >= 7]
    vx["state"] = vx.channel_id.map(new.set_index("channel_id").state)
    rows = []
    for st, g in ex.groupby("state"):
        n = g[g.new]
        vg = vx[vx.state == st]
        rows.append({"state": st, "population_m": POP.get(st), "explainer_channels": len(g), "new_channels": len(n),
                     "new_per_million_people": round(len(n) / POP[st], 2) if st in POP else np.nan,
                     "new_with_1000_subs": int((n.subscribers >= 1000).sum()), "new_at_both": int(n.both.sum()),
                     "new_channel_median_of_medians": n.median_views_listed.median(),
                     "videos_by_new_channels": len(vg), "video_median_views": vg.views.median(),
                     "video_pct_10k": round(100 * (vg.views >= 10000).mean(), 0) if len(vg) else np.nan,
                     "video_pct_50k": round(100 * (vg.views >= 50000).mean(), 0) if len(vg) else np.nan,
                     "biggest_new_channel_subs": n.subscribers.max()})
    tg = pd.DataFrame(rows).sort_values("video_median_views", ascending=False)
    tg.to_csv(os.path.join(OUT, "deep2_g_states_new_channels.csv"), index=False)
    print("\nG states (new explainer channels)\n", tg.to_string(index=False))
    ok = tg[tg.videos_by_new_channels >= 20]
    print("   rank correlation, new channels per state vs video median:", round(ok.new_channels.rank().corr(ok.video_median_views.rank()), 2),
          "| population vs video median:", round(ok.population_m.rank().corr(ok.video_median_views.rank()), 2),
          "| new per million vs video median:", round(ok.new_per_million_people.rank().corr(ok.video_median_views.rank()), 2), "| states", len(ok))

    # i. states scored on four separate measures (videos of new channels, and three kinds of search page)
    sr = pd.read_csv(os.path.join(DATA, "deep_search_results.csv"))
    sr = sr[(sr.group != "Michigan topics") & sr.views.notna()].copy()
    sr["state"] = sr.group.str.replace(" state", "")
    sr = sr[[D.names_state(str(t), st) for st, t in zip(sr.state, sr.title)]].drop_duplicates(["state", "video_id"])
    pool = sr.groupby("state").agg(page_videos=("views", "size"), page_channels=("channel_id", "nunique"), page_median=("views", "median"),
                                   page_pct_10k=("views", lambda x: round(100 * (x >= 10000).mean())))
    tw = sr[sr.variant.isin(["towns", "towns_new"])].groupby("state").views.median().rename("towns_pages_median")
    wy = sr[sr.variant == "why"].groupby("state").views.median().rename("why_page_median")
    hi = sr[sr.variant == "history"].groupby("state").views.median().rename("history_page_median")
    sc = tg.set_index("state").join(pool, how="outer").join(tw).join(wy).join(hi)
    sc["population_m"] = [POP.get(s) for s in sc.index]
    sc.loc[sc.videos_by_new_channels.fillna(0) < 20, "video_median_views"] = np.nan   # too few videos to use
    sc["score"] = sc[["video_median_views", "page_median", "towns_pages_median", "why_page_median"]].rank(pct=True).mean(axis=1).round(2)
    sc = sc.sort_values("score", ascending=False)
    sc.to_csv(os.path.join(OUT, "deep2_i_state_scores.csv"))
    okk = sc.dropna(subset=["video_median_views", "page_median"])
    print("\nI state scores; rank correlation new-channel video median vs search-page median:",
          round(okk.video_median_views.rank().corr(okk.page_median.rank()), 2), "states", len(okk))
    print(sc[["population_m", "explainer_channels", "new_channels", "new_at_both", "videos_by_new_channels", "video_median_views", "page_videos",
              "page_channels", "page_median", "page_pct_10k", "towns_pages_median", "why_page_median", "history_page_median", "score"]].to_string())
    vt = v[v.channel_id.isin(new.channel_id) & (v.length_sec >= 480) & v.views.notna()].copy()
    vt["lv"] = np.log10(vt.views.clip(lower=1))
    vt["state"] = vt.channel_id.map(new.set_index("channel_id").state)
    tot = ((vt.lv - vt.lv.mean()) ** 2).mean()
    print("   share of the spread in (log) views: between states", round(((vt.groupby("state").lv.transform("mean") - vt.lv.mean()) ** 2).mean() / tot, 2),
          "| between channels", round(((vt.groupby("channel_id").lv.transform("mean") - vt.lv.mean()) ** 2).mean() / tot, 2), "| videos", len(vt))

    # h. topics in new explainer channels
    topics = dict(D.TOPICS)
    topics["numbered list"] = D.LIST.pattern
    topics["closed / gone / vanished / no longer / remember"] = r"\bclosed\b|\bgone\b|\bvanish\w*|\bno longer\b|\bremember\b|\bdisappear\w*|\bused to\b|\bmiss\b|\blost\b|\bforgotten\b|\babandoned\b"
    topics["rich / wealthy / billionaire / mansions"] = r"\brich\w*|\bwealth\w*|\bbillionaire\w*|\bmillionaire\w*|\bmansions?\b|\bold money\b"
    topics["poor / poorest / struggling / broke"] = r"\bpoor\w*|\bstruggl\w+|\bbroke\b|\bpoverty\b|\bcollaps\w+"
    topics["small towns"] = r"\bsmall towns?\b"
    topics["best / most beautiful / charming"] = r"\bbest\b|\bbeautiful\b|\bcharming\b|\bcoziest\b|\bprettiest\b"
    topics["locals / only locals / outsiders"] = r"\blocals?\b|\boutsiders?\b|\btourists?\b"
    topics["names a year or decade"] = r"\b(?:19|20)\d\d\b|\b\d0s\b"
    rows = [{"topic": "ALL VIDEOS OF NEW ONE-STATE CHANNELS", "videos": len(vx), "channels": vx.channel_id.nunique(),
             "median_views": vx.views.median(), "pct_10k": round(100 * (vx.views >= 10000).mean(), 1), "pct_50k": round(100 * (vx.views >= 50000).mean(), 1)}]
    for name, pat in topics.items():
        g = vx[vx.title.fillna("").str.contains(pat, case=False, regex=True)]
        rows.append({"topic": name, "videos": len(g), "channels": g.channel_id.nunique(), "median_views": g.views.median(),
                     "pct_10k": round(100 * (g.views >= 10000).mean(), 1), "pct_10k_ci95": A.ci(int((g.views >= 10000).sum()), len(g)),
                     "pct_50k": round(100 * (g.views >= 50000).mean(), 1)})
    th = pd.DataFrame(rows)
    th.to_csv(os.path.join(OUT, "deep2_h_topics_new_channels.csv"), index=False)
    print("\nH topics, videos of new explainer channels (7+ days old, 8+ min)\n", th.to_string(index=False))
    top = vx.sort_values("views", ascending=False).head(60).merge(new[["channel_id", "name", "subscribers", "days_since_joined"]], on="channel_id")
    top[["title", "views", "age_text", "length_text", "name", "state", "subscribers", "days_since_joined", "video_id"]].to_csv(
        os.path.join(OUT, "deep2_top_videos_new_channels.csv"), index=False)
    print(top[["title", "views", "name"]].head(45).to_string(index=False))
    ex.to_csv(os.path.join(OUT, "deep2_explainer_channels.csv"), index=False)


if __name__ == "__main__":
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 400, "display.max_colwidth", 95)
    main()
