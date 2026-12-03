"""Markdown fragments for the round-four section (parts/gen/r4_*.md). No numbers are typed by hand."""
import importlib
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
M = importlib.import_module("05_tables_md")
T, md, link = M.T, M.md, M.link
SHORT = {"physics and space explainers": "Physics and space explainers", "everyday life in the past": "Everyday life in the past",
         "Cold War and military machines": "Wars and military machines", "machines and industry (for comparison)": "Old industry and machines (round three, first sample only)",
         "one US state (for comparison)": "One US state (round two, for comparison)"}


def yn(s):
    return s.map({True: "yes", False: ""})


def main():
    d = pd.read_csv(os.path.join(T, "r4_directions.csv"))
    d["group"] = d.group.map(SHORT)
    a = d[["group", "channels", "small_active", "with_50k_video", "breakout_pct", "breakout_ci95", "new", "new_le30", "new_hit_30k", "hit_pct", "struggling_pct",
           "new_at_both", "new_at_both_pct", "new_at_both_ci95", "new_subs_per_100_views", "new_with_traffic"]].copy()
    a.columns = ["Direction", "Channels", "Small active channels", "…with a 50,000+ video", "Share %", "95% range %", "Channels created in the last 92 days",
                 "…with 30 videos or fewer", "…of those with a 30,000+ video", "Share % ", "…of those with a typical video under 1,000 views, %",
                 "New channels past both thresholds", "Share %  ", "95% range % ", "Subscribers per 100 views (new channels with 50,000+ views)", "…channels in that figure"]
    md(a, "r4_results.md")

    b = d[["group", "titles", "titles_copied_word_for_word_pct", "titles_sharing_6_words_pct", "channels_with_3_plus_copied_titles_pct",
           "titles_with_discovery_or_news_claim_pct", "channels_created_last_92_days_pct"]].copy()
    b.columns = ["Direction", "Long-video titles", "Titles found word for word on another channel, %", "Titles sharing 6 words in a row with another channel, %",
                 "Channels with 3+ copied titles, %", "Titles making a discovery or breaking-news claim, %", "Channels created in the last 92 days, %"]
    md(b, "r4_copying.md")

    f = pd.read_csv(os.path.join(T, "r4b_risk_flags.csv"))
    f["direction"] = f.direction.map(SHORT)
    f.columns = ["Direction", "Channels", "3+ copied titles, %", "A real scientist's name in 20%+ of titles, %", "Discovery or news claims in 20%+ of titles, %",
                 "7+ uploads a week or 60+ videos in three months, %", "Any of the four, %", "New channels", "New channels with any of the four, %",
                 "New channels past both thresholds", "…of those with none of the four"]
    md(f, "r4_flags.md")

    c = pd.read_csv(os.path.join(T, "r4b_clean_vs_flagged.csv"))
    c["group"] = c.group.map(SHORT)
    c["kind"] = c.kind.map({"clean": "none of the four flags", "flagged": "one or more flags"})
    c = c[["group", "kind", "channels", "small_active", "with_50k_video", "breakout_pct", "new", "new_at_both", "new_at_both_pct", "new_at_both_ci95"]]
    c.columns = ["Direction", "Channels with", "Channels", "Small active", "…with a 50,000+ video", "Share %", "New channels", "…past both thresholds", "Share % ", "95% range %"]
    md(c, "r4_clean.md")

    s = pd.read_csv(os.path.join(T, "r4b_speed_by_channel_age.csv"))
    s["direction"] = s.direction.map(SHORT)
    s = s[["direction", "channel_age_days", "channels", "with_100k_views", "with_1000_subs", "with_both", "ci95", "with_both_and_clean"]]
    s.columns = ["Direction", "Channel age (days since it was created)", "Channels", "…with 100,000+ total views", "…with 1,000+ subscribers", "…past both thresholds",
                 "95% range of that share, %", "…past both with none of the four flags"]
    md(s, "r4_speed.md")

    u = pd.read_csv(os.path.join(T, "r4b_subformats.csv"))
    u = u[~u.group.isin(["mixed", "other"])]
    u["direction"] = u.direction.map(SHORT)
    u = u[["direction", "group", "channels", "small_active", "with_50k_video", "breakout_pct", "new", "new_hit_30k", "new_at_both", "new_at_both_ci95", "any_flag_pct", "median_minutes"]]
    u.columns = ["Direction", "Sub-format (my label, from title words)", "Channels", "Small active", "…with a 50,000+ video", "Share %", "New channels",
                 "…with a 30,000+ video", "…past both thresholds", "95% range of that share, %", "Channels with a risk flag, %", "Median length (min)"]
    md(u, "r4_subformats.md")

    w = pd.read_csv(os.path.join(T, "r4b_new_channels_past_both.csv"))
    w = pd.DataFrame({"Direction": w.direction.map(SHORT), "Channel": [link(n, x) for n, x in zip(w.name, w.url)], "Days since created": w.days_since_joined.astype(int),
                      "Videos": w.total_videos.astype(int), "Subscribers": w.subscribers, "Total views": w.total_views, "Est. watch hours (20% watched)": w.est_hours.round(0),
                      "Uploads a week": w.per_week.round(1), "Copied titles (3+)": yn(w.flag_copied), "Flood of uploads": yn(w.flag_flood)})
    md(w.sort_values(["Direction", "Days since created"]), "r4_winners.md")

    p = pd.read_csv(os.path.join(T, "r4c_war_title_families.csv"))
    p = pd.concat([p.iloc[:1], p.iloc[1:].sort_values("past_10k_pct", ascending=False)])
    p = p[["family", "videos", "channels", "past_10k", "past_10k_pct", "ci95", "channels_with_a_10k_video", "median_views", "x3_own_typical_pct"]]
    p.columns = ["Title family", "Videos", "Channels", "Videos past 10,000 views", "Share %", "95% range %", "Channels those came from", "Median views",
                 "Beat own channel's typical video 3x, %"]
    md(p, "r4_families.md")

    e = pd.read_csv(os.path.join(T, "r4c_war_era_videos.csv"))
    e.columns = ["Era named in the title", "Videos", "Channels", "Videos past 10,000 views", "Share %", "95% range %", "Median views", "Beat own channel 3x, %", "Channels the 10,000+ videos came from"]
    md(e, "r4_era.md")
    ln = pd.read_csv(os.path.join(T, "r4c_war_length.csv"))
    ln.columns = ["Length", "Videos", "Channels", "Videos past 10,000 views", "Share %", "Median views"]
    md(ln, "r4_length.md")

    v = pd.read_csv(os.path.join(T, "r4c_war_top_videos.csv")).head(25)
    v = pd.DataFrame({"Title (word for word)": [t.replace("|", "/") for t in v.title], "Views": v.views.astype(int), "Uploaded": v.age_text, "Length": v.length_text, "Channel": v.name})
    md(v, "r4_top_videos.md")
    print("round-four fragments written")


if __name__ == "__main__":
    main()
