"""Turn the deeper-pass tables (data/tables/deep*.csv) into markdown fragments in parts/gen/."""
import importlib
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
M = importlib.import_module("05_tables_md")
T, md, link = M.T, M.md, M.link


def flip(df, labels, path, first="Measure"):
    out = pd.DataFrame({first: [l for _, l in labels]})
    for r in df.to_dict("records"):
        out[r["group"]] = [r[k] for k, _ in labels]
    md(out, path)


LAB = [("channels", "Channels measured"), ("small_active", "Small active channels (under 20K subs, 3+ long videos in 6 months)"),
       ("with_50k_video", "…with a 50,000+ video"), ("breakout_pct", "Breakout share %"), ("breakout_ci95", "95% range %"),
       ("small_median_of_median_views", "Typical video of a small channel (median of medians)"),
       ("new", "New channels (joined ≤ 92 days)"), ("new_le30", "New with ≤ 30 videos"), ("new_hit_30k", "…with a hit (30,000+ views)"),
       ("hit_pct", "Hit share %"), ("hit_ci95", "95% range % "), ("struggling_pct", "Struggling share %"),
       ("new_at_both", "New channels at 1,000 subs and an estimated 4,000 hours"), ("new_at_both_pct", "…as % of new channels"),
       ("new_at_both_ci95", "95% range %  "), ("subs_per_100_views", "Subscribers per 100 views (median, under 100K subs)")]


def main():
    a = pd.read_csv(os.path.join(T, "deep2_a_replication_clean.csv"))
    a["group"] = a.group.replace({
        "one-state explainer channels, main sample": "One-state channels, first sample",
        "one-state explainer channels, extra sample": "One-state channels, new sample",
        "one-state explainer channels, both": "One-state channels, both samples",
        "all other channels, main sample": "All other channels",
        "all other channels found on this-month pages (like for like)": "All other channels found on this-month pages"})
    flip(a, LAB, "deep_replication.md")

    c = pd.read_csv(os.path.join(T, "deep2_c_by_how_found.csv"))
    c["group"] = c.group.replace({"both": "Found on both kinds of page", "newest-uploads page only": "Found only on a newest-uploads page",
                                  "ranked pages only": "Found only on a ranked page"})
    flip(c, [l for l in LAB if l[0] not in ("small_median_of_median_views", "subs_per_100_views")], "deep_how_found.md")

    s = pd.read_csv(os.path.join(T, "deep2_b_list_vs_not_clean.csv"))
    flip(s, LAB, "deep_lists.md")

    f = pd.read_csv(os.path.join(T, "deep_5_fast_start_one_state.csv"))
    f.columns = ["Channel age (days since joined)", "One-state channels", "With 1,000+ subs", "With both thresholds", "% with both",
                 "95% range %", "Median subscribers", "Median views on listed videos"]
    md(f, "deep_fast_start.md")

    d = pd.read_csv(os.path.join(T, "deep2_d_days_since_first_upload.csv")).head(3)   # later rows miss channels with 15+ uploads
    d.columns = ["Days since first upload (exact)", "Channels", "Median uploads", "Median total views (exact)", "With 100,000+ views",
                 "With 240,000+ views", "With 1,000+ subs", "With both thresholds", "Median subscribers"]
    md(d, "deep_first_upload.md")

    e = pd.read_csv(os.path.join(T, "deep2_e_winners_vs_rest.csv"))
    flip(e, [("channels", "Channels"), ("median_age_days", "Median age (days since joined)"), ("median_videos", "Median videos published"),
             ("uploads_per_week_median", "Uploads per week, median"), ("per_week_p25", "…25th percentile"), ("per_week_p75", "…75th percentile"),
             ("median_video_minutes", "Video length, median minutes"), ("minutes_p25", "…25th percentile"), ("minutes_p75", "…75th percentile"),
             ("median_list_share_pct", "Share of titles that are numbered lists, median %"), ("median_subs", "Median subscribers"),
             ("median_total_views", "Median total views"), ("subs_per_100_views", "Subscribers per 100 views, median")], "deep_winners.md")

    t = pd.read_csv(os.path.join(T, "deep3_title_families.csv"))
    t = t[["family", "videos", "channels", "states", "median_views", "pct_10k", "pct_10k_ci95", "pct_50k", "breakout_rate_pct", "breakout_ci95"]]
    t.columns = ["Video idea (title family)", "Videos", "Channels", "States", "Median views", "% with 10,000+", "95% range %", "% with 50,000+",
                 "Beat own channel 3x, %", "95% range % "]
    md(t, "deep_families.md")

    g = pd.read_csv(os.path.join(T, "deep2_g_states_new_channels.csv"))
    g = g[g.new_channels >= 1]
    g = g[["state", "population_m", "explainer_channels", "new_channels", "new_with_1000_subs", "new_at_both", "videos_by_new_channels",
           "video_median_views", "video_pct_10k", "video_pct_50k", "biggest_new_channel_subs"]]
    g.columns = ["State", "People (millions)", "One-state channels found", "…new (≤ 92 days)", "New with 1,000+ subs", "New at both thresholds",
                 "Videos by new channels", "Median views of those videos", "% with 10,000+", "% with 50,000+", "Largest new channel (subs)"]
    md(g, "deep_states.md")

    n = pd.read_csv(os.path.join(T, "deep2_f_lookalike_names.csv")).head(12)
    n.columns = ["Rest of the name once the state is removed", "Channels", "States", "…new", "…at both thresholds", "Countries shown"]
    n["States"] = n.States.map(lambda x: f"{len(str(x).split(', '))} states")
    md(n, "deep_names.md")

    m = pd.read_csv(os.path.join(T, "deep_7_michigan_topics.csv"))
    m["variant"] = m.variant.replace({"month_long": "this month, over 20 min", "year": "this year, any length"})
    m.columns = ["Search", "Filter", "Videos", "Channels", "Median views", "% with 10,000+", "% with 50,000+", "% under 1,000"]
    md(m, "deep_michigan_topics.md")
    c = pd.read_csv(os.path.join(T, "deep5_state_choice.csv"))
    c = c[c.recent_with_5_videos >= 4]
    c = c[["state", "population_m", "one_state_channels", "started_recently", "recent_with_5_videos", "typical_video_2000_plus",
           "share_2000_plus_pct", "median_of_typical_video", "recent_at_both", "search_page_median", "search_page_pct_10k", "score_4_measures"]]
    c.columns = ["State", "People (millions)", "One-state channels found", "…started recently", "…with 5+ long videos",
                 "…whose typical video has 2,000+ views", "Share %", "Median typical video (views)", "Recent channels at both thresholds",
                 "Search pages: median views", "Search pages: % with 10,000+", "Score on four measures (0 to 1)"]
    md(c, "deep_state_choice.md")

    g = pd.read_csv(os.path.join(T, "deep5_family_gaps_shortlist.csv"))
    g = g[["family", "all_states_videos", "all_states_median", "all_states_pct_10k", "Oregon: videos", "Oregon: best views",
           "Washington: videos", "Washington: best views"]]
    g.columns = ["Video idea (title family)", "Videos, all states", "Median views, all states", "% with 10,000+, all states",
                 "Oregon: videos so far", "Oregon: best so far (views)", "Washington: videos so far", "Washington: best so far (views)"]
    md(g, "deep_gaps.md")

    x = pd.read_csv(os.path.join(T, "deep2_explainer_channels.csv"))
    x = x[x.state.isin(["Oregon", "Washington", "Michigan"]) & (x.new | x.restarted)].sort_values(["state", "days_since_joined"])
    x = pd.DataFrame({"State": x.state, "Channel": [link(n, u) for n, u in zip(x.name, x.url)], "Days since joined": x.days_since_joined.astype(int),
                      "Videos": x.total_videos.astype(int), "Subscribers": x.subscribers, "Total views": x.total_views,
                      "Typical video (views)": x.median_views_listed, "Best video (views)": x.max_views_listed,
                      "Numbered lists, % of titles": (100 * x.list_share).round(0)})
    md(x, "deep_channels_three_states.md")

    s9 = pd.read_csv(os.path.join(T, "deep2_i_state_scores.csv")).head(12)
    s9 = s9[["state", "population_m", "videos_by_new_channels", "video_median_views", "page_videos", "page_median", "page_pct_10k",
             "towns_pages_median", "why_page_median", "score"]]
    s9.columns = ["State", "People (millions)", "Videos by new channels", "…median views", "Search-page videos naming the state",
                  "…median views ", "…% with 10,000+", "Towns pages: median", "'Why' page: median", "Score (0 to 1)"]
    md(s9, "deep_state_scores.md")
    print("deeper-pass fragments written")


if __name__ == "__main__":
    main()
