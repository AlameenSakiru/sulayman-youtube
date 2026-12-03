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
| `data/handle_check.csv` | The channel handles checked and what each returned |
| `data/tables/` | Every table in this report as a CSV, plus longer versions (all new channels, all breakout titles, the full proof lists) |
| `data/notes/` | Full notes for Step 1 (earnings) and Step 8 (policy), including rejected sources |
| `scripts/` | The code that collected and analysed the data, numbered in the order it was run |
