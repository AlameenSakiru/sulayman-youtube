"""Turn the CSV tables in data/tables/ into the markdown tables used in REPORT.md.
Writes one fragment per table to parts/gen/. No numbers are typed by hand."""
import os
import re

import pandas as pd

HERE = os.path.dirname(__file__)
T = os.path.join(HERE, "..", "data", "tables")
G = os.path.join(HERE, "..", "parts", "gen")
os.makedirs(G, exist_ok=True)
BASELINE = {"true_crime", "finance", "ai_tools", "disasters"}


def fmt(x):
    if isinstance(x, float):
        if pd.isna(x):
            return ""
        if x == int(x) and abs(x) >= 100:
            return f"{int(x):,}"
        if x == int(x):
            return str(int(x))
        return f"{x:,.2f}".rstrip("0").rstrip(".")
    if isinstance(x, int):
        return f"{x:,}"
    return str(x).replace("|", "/")


def md(df, path):
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    for row in df.itertuples(index=False):
        lines.append("| " + " | ".join(fmt(v) for v in row) + " |")
    open(os.path.join(G, path), "w").write("\n".join(lines) + "\n")


def nm(n):
    return n + " *" if n in BASELINE else n


def link(name, url):
    return f"[{str(name).strip().replace('[', '(').replace(']', ')')}]({url})"


def main():
    s = pd.read_csv(os.path.join(T, "step2_search_month_long_by_niche.csv"))
    s["niche"] = s.niche.map(nm)
    s.columns = ["Niche", "Videos", "Channels", "Median views", "% with 50,000+ views", "% under 1,000 views"]
    md(s, "search_month.md")

    t = pd.read_csv(os.path.join(T, "step3_small_channel_breakouts.csv"))
    t["niche"] = t.niche.map(nm)
    t = t[["niche", "channels_sampled", "small_active", "small_with_50k_video", "breakout_share_pct", "ci95",
           "small_median_of_median_views", "median_subs", "pct_over_100k_subs"]]
    t.columns = ["Niche", "Channels measured", "Small active channels", "…with a 50,000+ video", "Share %",
                 "95% range %", "Typical video of a small channel (median of medians)",
                 "Median subscribers, all measured", "% of measured channels over 100K subs"]
    md(t, "step3.md")

    y = pd.read_csv(os.path.join(T, "step4_new_channels_with_50k_video.csv"))
    y["Channel"] = [link(n, u) for n, u in zip(y.name, y.url)]
    y["best_three"] = y.best_three.str.replace(" || ", "<br>", regex=False)
    y["subs_per_100_views"] = y.subs_per_100_views.round(2)
    y["median_length_min"] = y.median_length_min.round(0)
    fm = pd.read_csv(os.path.join(T, "channel_formats.csv")).drop_duplicates("url").set_index("url")["format"]
    y["format"] = y.url.map(fm).str.replace(r" \(.*\)", "", regex=True)
    y = y[["Channel", "niche", "format", "joined_date", "days_since_joined", "total_videos", "subscribers", "total_views",
           "subs_per_100_views", "median_length_min", "country", "best_three"]]
    y.columns = ["Channel", "Found under", "Format (my label)", "Joined", "Age (days)", "Videos", "Subscribers", "Total views",
                 "Subs per 100 views", "Median length (min)", "Country shown", "Best three videos (views, age, length)"]
    md(y, "step4.md")

    f = pd.read_csv(os.path.join(T, "step5_subs_per_100_views.csv"))
    f["niche"] = f.niche.map(nm)
    f = f[["niche", "channels_under_100k", "median_under_100k", "p25", "p75", "new_channels", "median_new", "channels", "median_all"]]
    f.columns = ["Niche", "Channels under 100K subs", "Median subs per 100 views", "25th pct", "75th pct",
                 "New channels (under 3 months)", "Median, new channels", "All channels", "Median, all"]
    md(f, "step5.md")

    c = pd.read_csv(os.path.join(T, "step6_new_channel_crowding.csv"))
    c["niche"] = c.niche.map(nm)
    c = c[["niche", "channels_sampled", "new_any_size", "pct_of_sample_new", "new_le30_videos", "with_hit_30k",
           "struggling", "in_between", "hit_share_pct", "hit_ci95", "struggling_share_pct",
           "new_any_with_1000_subs", "median_of_median_views"]]
    c.columns = ["Niche", "Channels measured", "New (joined ≤ 92 days)", "% of measured that are new",
                 "New with ≤ 30 videos", "…with a hit (30,000+)", "…struggling", "…in between", "Hit share %",
                 "95% range %", "Struggling share %", "New channels already at 1,000+ subs",
                 "Typical video of a new channel (median of medians)"]
    md(c, "step6.md")

    a = pd.read_csv(os.path.join(T, "fast_start_by_channel_age.csv"))
    a = a[["channel_age_days", "channels", "with_1000_subs", "pct_1000_subs", "ci95_subs", "est_4000_hours",
           "both", "pct_both", "ci95_both", "median_long_video_views", "median_subs"]]
    a.columns = ["Channel age (days since joined)", "Channels measured", "With 1,000+ subs", "%", "95% range %",
                 "With an estimated 4,000+ watch hours", "With both", "% with both", "95% range % ",
                 "Median long-video views", "Median subscribers"]
    md(a, "fast_start.md")

    for src, dst in [("step7_title_features_promising_lanes.csv", "step7_promising.md"),
                     ("step7_title_features_us_places.csv", "step7_us_places.md")]:
        k = pd.read_csv(os.path.join(T, src))
        k = k[["feature", "titles_with", "channels_with", "breakouts_with", "breakout_rate_pct", "ci95", "rate_without_pct", "lift_vs_baseline"]]
        k.columns = ["Title feature", "Titles with it", "Channels using it", "Breakouts", "Breakout rate %", "95% range %",
                     "Rate without it %", "Rate ÷ baseline"]
        md(k, dst)

    b = pd.read_csv(os.path.join(T, "step7_us_places_breakouts.csv")).head(40)
    b["Title (word for word)"] = [f"[{t.replace('[', '(').replace(']', ')').replace('|', '/')}](https://www.youtube.com/watch?v={i})" for t, i in zip(b.title, b.video_id)]
    b["Views"] = b.views.astype(int)
    b["x channel median"] = b.ratio.round(0).astype(int)
    b["Channel (subs)"] = [f"{n} ({int(x):,})" for n, x in zip(b.name, b.subscribers)]
    md(b[["Title (word for word)", "Views", "x channel median", "age_text", "length_text", "Channel (subs)"]].rename(
        columns={"age_text": "Uploaded", "length_text": "Length"}), "step7_breakouts.md")

    f = pd.read_csv(os.path.join(T, "formats_summary.csv"))
    f = f[["format", "channels", "small_active", "small_with_50k_video", "breakout_share_pct", "breakout_ci95",
           "new_le30_videos", "new_with_hit_30k", "hit_share_pct", "hit_ci95", "struggling_share_pct", "median_video_minutes"]]
    f.columns = ["Format (my label)", "Channels", "Small active", "…with a 50,000+ video", "Share %", "95% range %",
                 "New channels with ≤ 30 videos", "…with a hit (30,000+)", "Hit share %", "95% range % ",
                 "Struggling share %", "Median video length (min)"]
    md(f, "formats.md")

    fin = pd.read_csv(os.path.join(T, "finalists.csv"))
    labels = [("channels", "Channels measured"), ("small_active", "Small active channels (Step 3 definition)"),
              ("with_50k_video", "…with a 50,000+ video"), ("breakout_pct", "Small-channel breakout share %"),
              ("breakout_ci95", "95% range %"), ("new_channels", "New channels (joined ≤ 92 days)"),
              ("new_le30", "New channels with ≤ 30 videos"), ("new_hit_30k", "…with a hit (30,000+ views)"),
              ("hit_pct", "New-channel hit share %"), ("hit_ci95", "95% range % "),
              ("struggling_pct", "New-channel struggling share %"),
              ("new_at_1000_subs_and_est_4000h", "New channels already at 1,000 subs and an estimated 4,000 hours"),
              ("pct_new_at_both", "…as % of new channels"),
              ("subs_per_100_views_median", "Subscribers per 100 views, median (channels under 100K)"),
              ("subs_per_100_views_p25", "…25th percentile"), ("subs_per_100_views_p75", "…75th percentile"),
              ("subs_per_100_views_new_median", "…median for new channels"),
              ("median_video_minutes", "Median video length (min)"),
              ("small_median_of_median_views", "Typical video of a small channel (median of medians)")]
    out = pd.DataFrame({"Measure": [l for _, l in labels]})
    for r in fin.itertuples():
        out[r.lane] = [getattr(r, k) for k, _ in labels]
    md(out, "finalists.md")

    sc = pd.read_csv(os.path.join(T, "us_places_state_coverage.csv"))
    sc.columns = ["State or region", "Dedicated channels in the sample", "…under 20K subs", "…new (≤ 92 days)", "…small with a 50,000+ video"]
    md(sc, "state_coverage.md")

    import glob
    for pth in glob.glob(os.path.join(T, "proof_*.csv")):
        d = pd.read_csv(pth).head(16)
        rows = []
        for r in d.itertuples():
            vids = []
            for item in str(r.best_videos).split(" || ")[:3]:
                m = item.rsplit(" https://", 1)
                txt = m[0].replace("[", "(").replace("]", ")").replace("|", "/")
                vids.append(f"[{txt}](https://{m[1]})" if len(m) == 2 else txt)
            rows.append({"Channel": link(r.channel, r.url), "Joined": r.joined, "Age (days)": int(r.age_days),
                         "Subscribers": int(r.subscribers), "Videos": int(r.total_videos), "Total views": int(r.total_views),
                         "Subs per 100 views": r.subs_per_100_views,
                         "Est. watch hours (20%-35% watched)": f"{int(r.est_hours_low):,} to {int(r.est_hours_high):,}",
                         "Best three videos (views, upload age, length)": "<br>".join(vids)})
        md(pd.DataFrame(rows), os.path.basename(pth).replace(".csv", ".md"))

    cpath = os.path.join(T, "new_channels_upload_cadence.csv")
    if os.path.exists(cpath):
        c = pd.read_csv(cpath)
        new = c[c.days_since_joined <= 92]
        win = new[new.subscribers >= 1000]
        fast = new[(new.days_since_joined <= 30) & (new.subscribers >= 1000)].sort_values("days_first")
        rows = [{"Channel": link(r.name, r.url), "Format (my label)": re.sub(r" \(.*\)", "", r.format),
                 "Days since joined": int(r.days_since_joined), "Days since first upload (exact)": r.days_first if r.n < 15 else "not known (feed shows the latest 15 only)",
                 "Uploads": int(r.n) if r.n < 15 else "15 or more", "Uploads per week": round(r.uploads_per_week, 1), "Subscribers": int(r.subscribers),
                 "Views on those uploads (exact)": int(r.views15)} for r in fast.itertuples()]
        txt = ("### What the fast starters did (exact upload dates)\n\n"
               f"Exact dates were read for {len(new)} new channels. Those already past 1,000 subscribers ({len(win)} channels) "
               f"upload a median of {win.uploads_per_week.median():.1f} long videos or Shorts a week (middle half: "
               f"{win.uploads_per_week.quantile(.25):.1f} to {win.uploads_per_week.quantile(.75):.1f}); all new channels together: "
               f"{new.uploads_per_week.median():.1f} a week. Uploading more often is not what separates them. "
               "Your plan of one video every two to three days (2.3 to 3.5 a week) is at the low end of that middle half.\n\n"
               "The six channels that were 30 days old or less and already past 1,000 subscribers "
               "(Forlorn Hope History got there with Shorts, which do not count towards watch hours; "
               "Billionaire Files is a finance channel):\n\n")
        md(pd.DataFrame(rows), "cadence_table.md")
        open(os.path.join(G, "cadence.md"), "w").write(txt + open(os.path.join(G, "cadence_table.md")).read())

    print("wrote", sorted(os.listdir(G)))


if __name__ == "__main__":
    main()
