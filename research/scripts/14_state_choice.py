"""Deeper pass, part 6: choosing the state.

A state is a good bet when EVERY recent entrant gets views there, not when one channel got lucky.
For each state: recently started one-state channels (joined in the last 92 days, or an older account whose whole
video list is under about 3 months old) with 5+ long videos, and how many of them have a typical video of 2,000+ / 5,000+ views.
Then, for the shortlisted states, how many videos of each title family already exist there (the gap table)."""
import importlib
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
A = importlib.import_module("04_analyze")
X = importlib.import_module("11_deep_extra")
DATA, OUT = A.DATA, A.OUT
SHORT = sys.argv[1:] or ["Washington", "Oregon", "South Carolina", "Virginia", "Iowa", "Ohio", "Michigan"]


def main():
    ex = pd.read_csv(os.path.join(OUT, "deep2_explainer_channels.csv"))
    ex["recent"] = ex.new.astype(bool) | ex.restarted.astype(bool)
    sc = pd.read_csv(os.path.join(OUT, "deep2_i_state_scores.csv")).set_index("state")
    rows = []
    for st, g in ex.groupby("state"):
        r = g[g.recent & (g.n_listed_8min >= 5)]
        rows.append({"state": st, "population_m": X.POP.get(st), "one_state_channels": len(g), "started_recently": int(g.recent.sum()),
                     "recent_with_5_videos": len(r), "typical_video_2000_plus": int((r.median_views_listed >= 2000).sum()),
                     "typical_video_5000_plus": int((r.median_views_listed >= 5000).sum()),
                     "share_2000_plus_pct": round(100 * (r.median_views_listed >= 2000).mean(), 0) if len(r) else np.nan,
                     "median_of_typical_video": r.median_views_listed.median(), "lowest_typical_video": r.median_views_listed.min(),
                     "recent_at_1000_subs": int((g[g.recent].subscribers >= 1000).sum()), "recent_at_both": int(g[g.recent].both.sum()),
                     "largest_one_state_channel_subs": g.subscribers.max(),
                     "search_page_median": sc.page_median.get(st), "search_page_pct_10k": sc.page_pct_10k.get(st), "score_4_measures": sc.score.get(st)})
    t = pd.DataFrame(rows)
    t = t.sort_values(["share_2000_plus_pct", "median_of_typical_video"], ascending=False)
    t.to_csv(os.path.join(OUT, "deep5_state_choice.csv"), index=False)
    print(t.to_string(index=False))
    allr = ex[ex.recent & (ex.n_listed_8min >= 5)]
    print("all states together: recent channels with 5+ videos", len(allr), "| typical video 2,000+:", int((allr.median_views_listed >= 2000).sum()),
          f"({round(100 * (allr.median_views_listed >= 2000).mean())}%) | 5,000+:", int((allr.median_views_listed >= 5000).sum()))

    v = pd.read_csv(os.path.join(OUT, "deep3_videos_tagged.csv"))
    fam = [c for c in v.columns if c not in ("channel_id", "video_id", "title", "views", "age_text", "length_text", "state", "new_channel", "breakout")]
    allt = pd.read_csv(os.path.join(OUT, "deep3_title_families.csv")).set_index("family")
    gap = pd.DataFrame({"all_states_pct_10k": allt.pct_10k, "all_states_median": allt.median_views, "all_states_videos": allt.videos}).loc[fam]
    for st in SHORT:
        g = v[v.state == st]
        gap[f"{st}: videos"] = [int(g[k].sum()) for k in fam]
        gap[f"{st}: best views"] = [g[g[k]].views.max() if g[k].any() else 0 for k in fam]
    gap = gap.sort_values("all_states_pct_10k", ascending=False)
    gap.to_csv(os.path.join(OUT, "deep5_family_gaps_shortlist.csv"))
    print(gap.to_string())
    for st in SHORT[:4]:
        g = v[v.state == st].sort_values("views", ascending=False).head(12)
        print("\n", st, "top videos"); print(g[["title", "views"]].to_string(index=False))


if __name__ == "__main__":
    pd.set_option("display.width", 280, "display.max_columns", 40, "display.max_rows", 400, "display.max_colwidth", 90)
    main()
