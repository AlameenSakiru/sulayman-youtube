"""Summarise the 18-page state check. 'Dedicated' = the channel name contains the state
name or its results on the page are 3 or more videos (a rough sign of a one-state channel)."""
import os
import pandas as pd

HERE = os.path.dirname(__file__)
D = os.path.join(HERE, "..", "data")
POP_M = {  # 2020 US census resident population, millions (rounded)
    "California": 39.5, "Texas": 29.1, "Florida": 21.5, "New York": 20.2, "Pennsylvania": 13.0, "Illinois": 12.8,
    "Ohio": 11.8, "Georgia": 10.7, "North Carolina": 10.4, "Michigan": 10.1, "Virginia": 8.6, "Arizona": 7.2,
    "Tennessee": 6.9, "Indiana": 6.8, "Missouri": 6.2, "Colorado": 5.8, "Minnesota": 5.7, "Alabama": 5.0}

s = pd.read_csv(os.path.join(D, "state_check_results.csv"))
s = s[s.views.notna()]
rows = []
for st, g in s.groupby("state"):
    on_topic = g[g.title.str.contains(st, case=False, regex=False)]
    per_ch = on_topic.groupby("channel_name").size()
    named = [c for c in per_ch.index if st.lower() in c.lower()]
    ded = set(named) | set(per_ch[per_ch >= 3].index)
    rows.append({"state": st, "population_millions_2020": POP_M.get(st),
                 "videos_on_page": len(g), "videos_naming_the_state": len(on_topic),
                 "channels": on_topic.channel_name.nunique(), "dedicated_channels": len(ded),
                 "dedicated_names": "; ".join(sorted(ded)),
                 "median_views": on_topic.views.median(), "max_views": on_topic.views.max(),
                 "videos_10k_plus": int((on_topic.views >= 10000).sum()),
                 "videos_50k_plus": int((on_topic.views >= 50000).sum()),
                 "videos_under_1k": int((on_topic.views < 1000).sum())})
t = pd.DataFrame(rows).sort_values("median_views", ascending=False)
t.to_csv(os.path.join(D, "tables", "state_check_summary.csv"), index=False)
pd.set_option("display.width", 250, "display.max_colwidth", 70)
print(t.to_string(index=False))
