"""Step 7 for the promising lanes, plus the word-for-word breakout list for the top lane
and the pooled new-channel counts (Step 6) for the three finalist lanes."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import importlib
A = importlib.import_module("04_analyze")
F = importlib.import_module("04b_formats")

PROMISING = ["us_states_relocation", "places_geography", "great_lakes_regional", "science", "engineering",
             "industry_mining", "nostalgia", "food_history", "architecture_buildings"]
TOP_FORMAT = "US states, towns and regions"

if __name__ == "__main__":
    ch, v = A.load()
    ch = F.tag(ch, v)
    # (a) promising keyword lanes
    t, vv, base = A.step7(ch, v, PROMISING)
    os.replace(os.path.join(A.OUT, "step7_title_features.csv"), os.path.join(A.OUT, "step7_title_features_promising_lanes.csv"))
    os.replace(os.path.join(A.OUT, "step7_titles_sample.csv"), os.path.join(A.OUT, "step7_titles_promising_lanes.csv"))
    print(f"PROMISING LANES: titles {len(vv)} from {vv.channel_id.nunique()} channels; baseline {100*base:.1f}%")
    print(t.to_string(index=False))
    # (b) top format only
    c2 = ch.copy()
    c2["niche"] = np.where(c2.format == TOP_FORMAT, "TOP", "x")
    t2, vv2, base2 = A.step7(c2, v, ["TOP"])
    os.replace(os.path.join(A.OUT, "step7_title_features.csv"), os.path.join(A.OUT, "step7_title_features_us_places.csv"))
    os.replace(os.path.join(A.OUT, "step7_titles_sample.csv"), os.path.join(A.OUT, "step7_titles_us_places.csv"))
    print(f"\nUS PLACES FORMAT: titles {len(vv2)} from {vv2.channel_id.nunique()} channels; baseline {100*base2:.1f}%")
    print(t2.to_string(index=False))
    # (c) biggest breakouts in the top lane, word for word
    b = vv2[vv2.breakout].sort_values("views", ascending=False)
    b = b[["title", "views", "ratio", "ch_median", "age_text", "length_text", "name", "subscribers", "video_id"]]
    b["ratio"] = b.ratio.round(1)
    b.to_csv(os.path.join(A.OUT, "step7_us_places_breakouts.csv"), index=False)
    print("\nBIGGEST BREAKOUTS, US PLACES (", len(b), ")")
    for r in b.head(45).itertuples():
        print(f"{int(r.views):>9,} x{r.ratio:<6} {r.name[:22]:<22} | {r.title}")
    # (d) all-niche run restored for the main table
    niches = sorted(set(ch.niche) - A.BASELINE)
    t3, vv3, base3 = A.step7(ch, v, niches)
    print(f"\nALL NON-EXCLUDED: titles {len(vv3)} from {vv3.channel_id.nunique()} channels; baseline {100*base3:.1f}%")
