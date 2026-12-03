## Where the raw data is

Everything is in the `research/` folder of the repository.

| File | What it holds |
|---|---|
| `data/keywords.csv` | The 152 keywords and their 31 lanes |
| `data/search_pages.csv`, `data/search_results.csv` | Every search page read and every video on it (exact views) |
| `data/channels.csv` | The 1,348 measured channels: name, link, subscribers, videos, joined date, total views, country |
| `data/channel_videos.csv` | Their latest long videos (up to 30 each): title, views, upload age, length |
| `data/young_channel_rss.csv` | Exact upload dates and views for the latest 15 uploads of new and restarted channels |
| `data/state_check_results.csv` | The 18 extra search pages used to compare states |
| `data/deep_search_pages.csv`, `data/deep_search_results.csv` | Round two: the 207 extra search pages (all 50 states, Michigan and Great Lakes topics) and every video on them |
| `data/deep_channels.csv`, `data/deep_channel_videos.csv` | Round two: the 642 extra channels and their 13,309 listed videos |
| `data/deep_young_channel_rss.csv` | Round two: exact upload dates and views for 356 of those channels |
| `data/tables/deep*.csv` | Round two tables: the 369 one-state channels, state scores, idea families, every tagged video, look-alike names |
| `data/tables/r3_*.csv` | Round three tables: how copied each format is, the most-copied titles, the industry format split into sub-types, its channels, title patterns and top videos |
| `data/r4_search_pages.csv`, `data/r4_search_results.csv` | Round four: the 150 search pages for the three directions and the 2,960 results on them |
| `data/r4_channels.csv`, `data/r4_channel_videos.csv` | Round four: the 653 extra channels and their 12,776 listed videos |
| `data/r4_young_channel_rss.csv` | Round four: exact upload dates and views for 418 of those channels |
| `data/tables/r4_*.csv`, `r4b_*.csv`, `r4c_*.csv` | Round four tables: the three directions compared, every channel with its direction, sub-format and risk flags, speed by channel age, new channels past both thresholds, and the title families, eras, lengths and top videos inside the war and military direction |
| `data/r5_search_pages.csv`, `data/r5_search_results.csv` | Round five: the 160 search pages for eight more directions and the 3,180 results on them |
| `data/r5_channels.csv`, `data/r5_channel_videos.csv`, `data/r5_young_channel_rss.csv` | Round five: the 629 extra channels, their 13,049 listed videos, and exact upload dates for 330 of them |
| `data/tables/r5_scorecard.csv`, `r5_rating.csv`, `r5_all_channels.csv`, `r5_new_channels_past_both.csv`, `r5_videos.csv` | Round five tables: every direction on one scorecard, the joint rating with its points, all 3,240 channels with direction and risk flags |
| `data/handle_check.csv` | The channel handles checked and what each returned |
| `data/tables/` | Every table in this report as a CSV, plus longer versions (all new channels, all breakout titles, the full proof lists) |
| `data/notes/` | Full notes for Step 1 (earnings) and Step 8 (policy), including rejected sources |
| `scripts/` | The code that collected and analysed the data, numbered in the order it was run |
