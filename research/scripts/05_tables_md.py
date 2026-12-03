"""Turn the CSV tables in data/tables/ into the markdown tables used in REPORT.md.
Writes one fragment per table to parts/gen/. No numbers are typed by hand."""
import os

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
    y = y[["Channel", "niche", "joined_date", "days_since_joined", "total_videos", "subscribers", "total_views",
           "subs_per_100_views", "median_length_min", "country", "best_three"]]
    y.columns = ["Channel", "Found under", "Joined", "Age (days)", "Videos", "Subscribers", "Total views",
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
    a.columns = ["Channel age (days since joined)", "Channels", "With 1,000+ subs", "%", "95% range %",
                 "With 250,000+ total views", "% ", "Median total views", "Median subscribers"]
    md(a, "fast_start.md")

    k = pd.read_csv(os.path.join(T, "step7_title_features.csv"))
    k = k[["feature", "titles_with", "channels_with", "breakouts_with", "breakout_rate_pct", "ci95", "rate_without_pct", "lift_vs_baseline"]]
    k.columns = ["Title feature", "Titles with it", "Channels using it", "Breakouts", "Breakout rate %", "95% range %",
                 "Rate without it %", "Rate ÷ baseline"]
    md(k, "step7.md")
    print("wrote", sorted(os.listdir(G)))


if __name__ == "__main__":
    main()
