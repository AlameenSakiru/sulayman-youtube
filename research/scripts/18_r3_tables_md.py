"""Markdown fragments for the round-three section (parts/gen/r3_*.md)."""
import importlib
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
M = importlib.import_module("05_tables_md")
T, md, link = M.T, M.md, M.link


def main():
    c = pd.read_csv(os.path.join(T, "r3_copy_risk_by_format.csv"))
    c = c[c.format != "US states, towns and regions"]   # first-round leftovers of the same format; the round-two group is the full one
    c = c[["format", "channels", "titles", "titles_word_for_word_on_another_channel_pct", "titles_sharing_6_words_with_another_channel_pct",
           "channels_with_3_plus_copied_titles_pct", "channels_created_last_92_days_pct", "breakout_pct", "breakout_ci95", "new", "new_at_both",
           "new_at_both_pct", "new_at_both_ci95"]]
    c.columns = ["Format", "Channels", "Long-video titles", "Titles found word for word on another channel, %",
                 "Titles sharing 6 words in a row with another channel, %", "Channels with 3+ copied titles, %", "Channels created in the last 92 days, %",
                 "Small channels that broke out, %", "95% range %", "New channels", "…at both thresholds", "…%", "95% range % "]
    md(c, "r3_copy_risk.md")

    s = pd.read_csv(os.path.join(T, "r3_industry_subtypes.csv"))
    s = s[["sub_type", "channels", "small_active", "with_50k_video", "breakout_pct", "breakout_ci95", "typical_video_small_channel", "new",
           "new_with_30k_video", "new_at_both", "subs_per_100_views", "video_pct_10k", "median_minutes"]]
    s["median_minutes"] = s.median_minutes.round(0)
    s.columns = ["Sub-type (my label, from title words)", "Channels", "Small active", "…with a 50,000+ video", "Share %", "95% range %",
                 "Typical video of a small channel", "New channels", "…with a 30,000+ video", "…at both thresholds", "Subscribers per 100 views",
                 "Videos of small channels past 10,000 views, %", "Median length (min)"]
    md(s, "r3_subtypes.md")

    p = pd.read_csv(os.path.join(T, "r3_industry_title_patterns.csv"))
    p = pd.concat([p.iloc[:1], p.iloc[1:].sort_values("pct_10k", ascending=False)])
    p.columns = ["Title pattern", "Videos", "Channels", "Median views", "% with 10,000+", "95% range %", "% with 50,000+", "Beat own channel 3x, %", "95% range % "]
    md(p, "r3_patterns.md")

    b = pd.read_csv(os.path.join(T, "r3_industry_channels.csv"))
    b = b[b["sub"].str.startswith("old industry") & (b.days_since_joined <= 365)].sort_values("days_since_joined")
    b = pd.DataFrame({"Channel": [link(n, u) for n, u in zip(b.name, b.url)], "Days since joined": b.days_since_joined.astype(int), "Videos": b.total_videos.astype(int),
                      "Subscribers": b.subscribers, "Total views": b.total_views, "Typical video (views)": b.median_views_listed,
                      "Best video (views)": b.max_views_listed, "Est. watch hours (20% watched)": b.est_hours.round(0),
                      "Past both thresholds": b.both.map({True: "yes", False: "no"})})
    md(b, "r3_channels.md")

    v = pd.read_csv(os.path.join(T, "r3_industry_top_videos.csv")).head(25)
    v = pd.DataFrame({"Title (word for word)": [f"[{t.replace('[', '(').replace(']', ')').replace('|', '/')}](https://www.youtube.com/watch?v={i})" for t, i in zip(v.title, v.video_id)],
                      "Views": v.views.astype(int), "Uploaded": v.age_text, "Length": v.length_text,
                      "Channel (subs)": [f"{n} ({int(x):,})" for n, x in zip(v.name, v.subscribers)]})
    md(v, "r3_top_videos.md")
    print("round-three fragments written")


if __name__ == "__main__":
    main()
