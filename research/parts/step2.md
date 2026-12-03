## Step 2. The sample

**How it was collected.** No YouTube Data API key was available, so I read YouTube's public pages the way your brief allows: one request at a time, a pause of 2 to 3.5 seconds between requests, about 3,800 page reads spread over roughly five hours. No bot check appeared at any point. About one page in seven came back empty on the first try; each was read once more after a 30 to 45 second wait, and the collector was set to stop if that failed twice in a row (it never did).

| What | Count |
|---|---|
| Niche keywords searched | 152, in 31 lanes (`data/keywords.csv`) |
| Search pages read | 304 (two per keyword); 302 returned videos |
| Videos seen in search, with exact view counts | 5,176 different videos (`data/search_results.csv`) |
| Different channels found | 3,301 |
| Channels measured one by one | **1,348** (1,333 with mostly English titles) |
| Videos listed for those channels (latest long videos, up to 30 each) | 30,319 (`data/channel_videos.csv`) |
| Channels created in the last 92 days | 339 |
| New and restarted channels read a second time for exact upload dates | 517 (`data/young_channel_rss.csv`) |
| Extra search pages to compare states, after the format was chosen | 18 (`data/state_check_results.csv`) |

**The two search pages per keyword.** (1) videos longer than 20 minutes uploaded this month, and (2) videos of any length uploaded this year, both in YouTube's default relevance order with US settings. I could not sort by view count without an API key, so the sample is not "the most viewed"; it is what YouTube shows a US viewer who types the keyword. That is useful here, because it includes the many videos that got almost no views.

**Which channels were measured.** A random 30 channels from each lane (15 for the four comparison lanes you asked me to avoid: true crime, finance, AI tools and disasters), then a further random 35 in each of the 14 lanes that looked strongest after the first round. A channel belongs to the lane whose keywords found it most often. Lanes marked * are the ones you excluded; they are measured for comparison only.

**What was recorded for each channel.** Name, link, subscribers, number of videos, the date it joined YouTube, total views, country shown, and for its latest long videos (up to 30) the title, views, upload age and length. Channel age comes from the "Joined" date on the channel's About page, which is exact; the age of the oldest listed video is kept as a second estimate (`oldest_listed_age_text`). Shorts are not in the video lists, but they are inside "total views".

**Limits of these numbers.** View counts on channel pages are rounded by YouTube (for example "31K"); search-page counts are exact. Upload ages on channel pages are coarse ("3 weeks ago"). 56 channels hide their subscriber count and are left out of anything that needs it.

### What a search shows right now, lane by lane

Videos longer than 20 minutes uploaded in the last month, one row per lane. "Channels" is how many different channels those videos came from.

{{gen:search_month.md}}

Reading: in many "old things" lanes more than half of this month's long uploads are under 1,000 views (medieval daily life 75%, food history 64%, roads 64%, industry and mining 61%). Those lanes are full of new uploads that nobody is watching. The lanes with a high floor (sleep history, nature, true crime, AI tools) are dominated by established channels.
