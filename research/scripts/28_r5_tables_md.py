"""Round five: the joint rating and its markdown tables (parts/gen/r5_*.md, data/tables/r5_rating.csv).

Points (my rule, stated in the report; the measured columns are from r5_scorecard.csv):
  Speed    from the share of new channels WITHOUT a risk flag that are past both thresholds: 20%+ = 4, 12-19% = 3, 8-11% = 2, 3-7% = 1, under 3% = 0
  Risk     low (under 5% of titles copied word for word AND under 25% of channels flagged) = 3; high (8%+ copied OR 45%+ flagged) = 0; otherwise medium = 2
  Avoid    your avoid list: fits = 1, partly = 0.5
  Evidence new unflagged channels measured: 40+ = 2, 20-39 = 1, under 20 = 0
A direction is RANKED only when it has 20+ new unflagged channels and was sampled the same way (both search orderings)."""
import importlib
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
M = importlib.import_module("05_tables_md")
T, md, link = M.T, M.md, M.link
NAME = {"physics and space explainers": "Physics and space explainers", "everyday life in the past": "Everyday life in the past",
        "Cold War and military machines": "Wars and military machines", "one US state (for comparison)": "One US state",
        "machines and industry (for comparison)": "Old industry and machines", "countries, maps and geography": "Countries, maps and geography",
        "companies, brands and products": "Companies, brands and products", "ancient history and human origins": "Ancient history and human origins",
        "earth, oceans and prehistoric life": "Earth, oceans and prehistoric life", "mythology and legends": "Mythology and legends",
        "psychology and human behaviour": "Psychology and human behaviour", "inventions and everyday technology": "Inventions and everyday technology",
        "sleep history": "Sleep history (1 to 3 hour narrations)"}
AVOID = {"Wars and military machines": ("partly", 0.5)}                       # war touches disasters and tragedy; my judgement
SAME_SAMPLING = {"Old industry and machines": False}                           # first-round sample only (default ranking, no newest-uploads pages)
ROUND = {"Physics and space explainers": "four", "Everyday life in the past": "four", "Wars and military machines": "four", "One US state": "two",
         "Old industry and machines": "three"}


def main():
    t = pd.read_csv(os.path.join(T, "r5_scorecard.csv"))
    fmt = t[t.group.str.startswith("FORMAT")].copy()
    t = t[~t.group.str.startswith("FORMAT")].copy()
    t["Direction"] = t.group.map(NAME)
    t["rate"] = 100 * t.new_clean_at_both / t.new_clean.clip(lower=1)
    t["speed_pts"] = np.select([t.rate >= 20, t.rate >= 12, t.rate >= 8, t.rate >= 3], [4, 3, 2, 1], 0)
    t["risk"] = np.where((t.titles_copied_pct < 5) & (t.any_flag_pct < 25), "low", np.where((t.titles_copied_pct >= 8) | (t.any_flag_pct >= 45), "high", "medium"))
    t["risk_pts"] = t.risk.map({"low": 3, "medium": 2, "high": 0})
    t["avoid"] = t.Direction.map(lambda d: AVOID.get(d, ("fits", 1))[0])
    t["avoid_pts"] = t.Direction.map(lambda d: AVOID.get(d, ("fits", 1))[1])
    t["evidence_pts"] = np.select([t.new_clean >= 40, t.new_clean >= 20], [2, 1], 0)
    t["points"] = t.speed_pts + t.risk_pts + t.avoid_pts + t.evidence_pts
    t["same_sampling"] = t.Direction.map(lambda d: SAME_SAMPLING.get(d, True))
    t["ranked"] = (t.new_clean >= 20) & t.same_sampling
    t["status"] = np.where(t.ranked, "ranked", np.where(~t.same_sampling, "not ranked: sampled differently", "not ranked: under 20 new unflagged channels"))
    t = t.sort_values(["ranked", "points", "rate"], ascending=[False, False, False])
    t["rank"] = ""
    t.loc[t.ranked, "rank"] = [str(i + 1) for i in range(int(t.ranked.sum()))]
    t.to_csv(os.path.join(T, "r5_rating.csv"), index=False)

    r = pd.DataFrame({"Rank": t["rank"], "Direction": t.Direction, "Round": t.Direction.map(lambda d: ROUND.get(d, "five")),
                      "New channels without a risk flag": t.new_clean, "…past both thresholds": t.new_clean_at_both, "Share %": t.rate.round(0), "95% range %": t.new_clean_ci95,
                      "Speed (0-4)": t.speed_pts, "Copy and flag risk": t.risk, "Risk (0-3)": t.risk_pts, "Your avoid list": t.avoid, "Avoid (0-1)": t.avoid_pts,
                      "Evidence (0-2)": t.evidence_pts, "Points out of 10": t.points, "Status": t.status})
    md(r, "r5_rating.md")

    s = pd.DataFrame({"Direction": t.Direction, "Channels": t.channels, "New channels": t.new, "…past both thresholds": t.new_at_both, "Share %": t.new_at_both_pct,
                      "95% range %": t.new_at_both_ci95, "Aged 21 days or less": t.aged_21_or_less, "…past both": t.aged_21_at_both, "Aged 45 days or less": t.aged_45_or_less,
                      "…past both ": t.aged_45_at_both, "Youngest past both (days)": t.youngest_at_both_days, "Youngest past both with no flag (days)": t.youngest_clean_at_both_days,
                      "New channels with a 30,000+ video, %": t.hit_pct, "New channels with a typical video under 1,000 views, %": t.struggling_pct})
    md(s, "r5_speed.md")

    v = pd.DataFrame({"Direction": t.Direction, "Small active channels": t.small_active, "…with a 50,000+ video, %": t.breakout_pct, "95% range %": t.breakout_ci95,
                      "Recent videos on small channels": t.recent_videos_small_channels, "…past 10,000 views, %": t.recent_past_10k_pct,
                      "Subscribers per 100 views (new channels with 50,000+ views)": t.new_subs_per_100_views, "…channels in that figure": t.new_with_traffic,
                      "Views for 1,000 subscribers": t.views_per_1000_subs, "Median video length (min)": t.median_minutes})
    md(v, "r5_views.md")

    k = pd.DataFrame({"Direction": t.Direction, "Long-video titles": t.titles, "Titles found word for word on another channel, %": t.titles_copied_pct,
                      "Sharing 6 words in a row, %": t.titles_sharing_6_words_pct, "Channels with 3+ copied titles, %": t.copied_channels_pct,
                      "A real person's name in 20%+ of titles, %": t.real_name_pct, "Discovery, news or sighting claims in 20%+ of titles, %": t.claims_pct,
                      "Flooding uploads, %": t.flood_pct, "Any flag, %": t.any_flag_pct, "New channels with any flag, %": t.new_any_flag_pct,
                      "Channels created in the last 92 days, %": t.created_last_92d_pct})
    md(k, "r5_risk.md")

    f = fmt.iloc[0]
    fr = pd.DataFrame([{"Channels built on this wording": f.channels, "Created in the last 92 days": f.new, "…past both thresholds": f.new_at_both, "95% range %": f.new_at_both_ci95,
                        "…with a typical video under 1,000 views, %": f.struggling_pct, "Titles found word for word on another channel, %": f.titles_copied_pct,
                        "Channels with 3+ copied titles, %": f.copied_channels_pct, "New channels with any flag, %": f.new_any_flag_pct}])
    md(fr, "r5_format.md")

    w = pd.read_csv(os.path.join(T, "r5_new_channels_past_both.csv"))
    w = pd.DataFrame({"Direction": w.direction.map(NAME), "Channel": [link(n, u) for n, u in zip(w.name, w.url)], "Days since created": w.days_since_joined.astype(int),
                      "Videos": w.total_videos.astype(int), "Subscribers": w.subscribers, "Total views": w.total_views, "Any risk flag": (~w.clean).map({True: "yes", False: ""}),
                      "Best-viewed titles": [str(x).replace("|", "/")[:150] for x in w.top]})
    md(w, "r5_winners.md")
    print(r.to_string(index=False))


if __name__ == "__main__":
    pd.set_option("display.width", 330, "display.max_columns", 30)
    main()
