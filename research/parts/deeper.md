## Round two. The pick tested harder

You said the first recommendation did not sound confident. It was not: the format rested on 73 small channels, the state on one search page each, and the advice to avoid lists on a few hundred titles. So I collected a second, larger sample aimed only at one-state channels and re-tested each part. **The format came out much firmer. The state and the kind of video I had suggested did not survive, and both are changed below.**

**What was added (same public pages, same slow single-stream reading, no bot check):**
- 207 more search pages: for each of the 50 states, "[State] towns" (ranked and newest-uploads versions), "why [State]" and "[State] history documentary", all limited to long videos from the last month; plus 24 pages of Michigan and Great Lakes topics.
- 642 more channels measured (every channel on those pages whose name contains the state, or that had two or more videos about it, and that was not already in the first sample), with 13,309 of their videos.
- Exact upload dates and view counts from the public feed for 356 of them.
- A channel is called **one-state** when at least half of its long-video titles name the same state. After removing 58 sports shows, radio and TV stations, estate agents and similar by name and size (listed in `data/tables/deep2_removed_not_explainer.csv`), 369 one-state channels remain, in all 50 states.

### 1. The format holds on a sample ten times larger

{{gen:deep_replication.md}}

- The first sample had 35 such channels; the new one has 334 that were not in it. The two agree: small-channel breakout share 44% then 34%, new-channel hit share 40% then 37%.
- The last column is the fairest comparison: channels on other subjects that were found the same way (on this-month search pages). One-state channels beat them on every line, and the ranges do not overlap.
- **A new one-state channel was about two and a half times as likely to be past both thresholds as a new channel on another subject: 54 of 181 (30%) against 30 of 251 (12%).**
- Half of the new one-state channels are still "struggling" (no hit, typical video under 1,000 views). The format raises the odds; it does not remove the risk.

**How much of this is because I found the channels through search?** Search shows winners first. The newest-uploads pages are less tilted, so I split the new sample by where each channel appeared:

{{gen:deep_how_found.md}}

Among channels that appeared **only** on a newest-uploads page, 7 of 40 new ones (18%) were past both thresholds and 72% were struggling. That is the pessimistic end. The honest range for "a new one-state channel reaches both thresholds within three months" is **about 18% to 30%**, against about 12% elsewhere.

### 2. How long it takes, and what 14 days looks like

By days since the channel was created:

{{gen:deep_fast_start.md}}

By days since the **first upload** (exact dates; only channels whose whole history fits in the feed, which is nearly all of them at this age):

{{gen:deep_first_upload.md}}

- **Inside two weeks of the first upload, 3 of 36 one-state channels had 1,000 subscribers (8%, range 3 to 22%), and 1 of them also had the estimated watch hours.** Inside 30 days: 8 of 86 (9%).
- **Among channels two to three months old, 28 of 36 had both (78%).** This figure flatters: a channel that gave up after a month no longer uploads, so it does not show on this-month search pages and is not counted.
- The typical successful channel therefore gets there in **six to ten weeks**, not two. Two weeks has been done ([Iowa Views](https://www.youtube.com/channel/UCrft5lwwlZwOXvXllwNzyiA): 5 videos, 1,470 subscribers and 286,000 views 15 days after its first upload), and it is the exception.
- Subscribers per 100 views for new one-state channels with real traffic: **0.49** (middle half 0.37 to 0.64, 87 channels). So 1,000 subscribers takes about 200,000 views (156,000 to 270,000). Of the 49 new channels past 240,000 views, 45 had their 1,000 subscribers.

**What the new channels that got there did, against those that have not (yet):**

{{gen:deep_winners.md}}

Video length is the same in both groups (24 minutes). Among channels of the same age (31 to 92 days) the ones past the thresholds publish 3.5 videos a week against 2.6, and have 23 videos out against 13. Your plan of one video every two to three days is 2.3 to 3.5 a week; **every two days is the measured pace of the channels that got there.**

### 3. Lists against other videos: my earlier advice was wrong

In round one I advised a "why" documentary channel and treated numbered lists as something to limit. Tested on the larger sample:

{{gen:deep_lists.md}}

- **Channels that mix the two do best** (41% broke out, range 32 to 50%; 39% of new ones are past both thresholds). All-list channels come in at 32% and 26%. Channels with almost no lists are too few to judge (30 small channels, 33%).
- **Inside the same channel, a list video and a non-list video do equally well.** In 158 small channels that have at least four of each, the non-list videos had the higher median in 67 (42%, range 35 to 50%). Pooled: 24.3% of list videos pass 10,000 views, 23.9% of the others.
- So the measured answer is: **about half to two thirds lists, the rest single-subject videos.** Not "avoid lists".

### 4. Which video ideas work in state after state

I grouped 5,310 long videos from 352 small one-state channels into idea families by their titles (rules in `scripts/12_title_families.py`; a video can be in more than one family; 1,650 fit none). "Beat own channel 3x" is the Step 7 breakout test.

{{gen:deep_families.md}}

- **Food leads by volume and consistency:** 541 restaurant videos across all 50 states, 39% past 10,000 views against 25% for all videos.
- **"Forbidden places"** is the strongest single idea (54% past 10,000; half of them beat their own channel threefold), on 48 videos in 29 states.
- **"Why…" explainers hold up** (36.5%, 167 videos, 35 states), so that part of the first recommendation stands.
- **The subjects I recommended in round one are near the bottom:** lakes, rivers and land 18%; history of a place 26% with only 13% beating their own channel. The round-one finding that "hidden / secret" titles help did not repeat either (13% beat their own channel against 20% for all titles, 223 titles).
- **Ideas that do not work even though many channels make them:** retiring cheaply (14.5%, 441 videos), new laws (14.4%, median 199 views), dying and ghost towns (18%), dangerous places (19.5%).
- **Two ideas work and I still advise against them:** "most hated towns" (35.5%, and 43% beat their own channel) ranks real places on no source, and "places the mob controlled" (30.6%) is the true-crime subject you ruled out.

### 5. Which state: not Michigan

Michigan was the weakest-supported part of the first recommendation, and the larger sample goes against it:

- It has **more one-state channels than any other state** (18 found; 13 started recently, 5 of them already past both thresholds).
- Its new channels' videos have a median of **1,700 views** (126 videos), against 16,500 in Oregon and 7,900 in Washington.
- On the search pages, videos naming Michigan had a median of 2,883 views (57 videos, 41 channels); it ranks about 26th of 50 states when four measures are combined.
- The Great Lakes topic pages are healthier than the Michigan state pages ("Lake Superior" this month: median 21,170; "Detroit history": 17,268) but "Michigan geology", "Michigan copper mining history" and "Detroit auto industry history" all have medians under 400.

**No state is empty.** Every one of the 50 already has at least one channel of this kind, so the choice is between occupied states.

**How much does the state matter?** Less than the channel. Of the spread in views between videos of new one-state channels, about 72% is between channels and at most 23% between states (2,678 videos). Neither a state's population nor the number of channels already in it predicts views (rank correlations of about zero across 37 states). So the state is a second-order choice, and I looked for the one signal that is harder to fake: **states where every recent entrant gets views, not just one.**

{{gen:deep_state_choice.md}}

States with at least four recently started channels that have five or more long videos. Population is the 2020 census figure from memory, rounded. The score is the state's average rank (0 to 1) on four medians: videos of its new channels, all search-page videos naming it, its two "towns" pages, and its "why" page. "Started recently" means joined in the last 92 days, or an older account whose whole video list is under about three months old. Across all states, 89 of 267 such channels (33%) have a typical video above 2,000 views.

- **Oregon and Washington are the only states near the top on both this table and the search pages.** Together, 9 of their 13 recent entrants have a typical video above 2,000 views (69%, range 42 to 87%), against 80 of 254 everywhere else (31%, range 26 to 37%).
- **Oregon has the best numbers of any state:** 4 of 5 recent channels above 2,000 views per typical video, a median typical video of 14,000 views, and all four of its channels under three months old are past both thresholds. The most recent of them (29 days old, the fourth to arrive) is also the largest, so the state was not full a month ago.
- Colorado scores as well on this table but poorly on the search pages (median 1,735), so I trust it less. Maryland, Kansas, Alabama and Iowa look good on three to five channels each.
- This is still thin: five channels in Oregon and eight in Washington. It is better evidence than the single page behind Michigan, and it is not proof.

The recent channels in the two states and in Michigan:

{{gen:deep_channels_three_states.md}}

### 6. The risk that grew: this is a copied format

- **211 of the 369 one-state channels share the rest of their name with a channel in another state**, and 110 of the 181 new ones do:

{{gen:deep_names.md}}

- The titles repeat too, often word for word: "… Places in [State] the Mob Used to Control" appears on 107 videos from 101 channels in 48 states; "… Locals Drive [3] Hours For" on 160 videos in all 50 states; "FORBIDDEN Places in [State] You're Not Allowed To Visit" on 35 videos in 24 states.
- Country shown on the 181 new channels: United States 84, not shown 73, Pakistan 7, Brazil 5, and eight other countries with one or two each. This is what the owner declares.
- **This is the pattern YouTube's July 2026 wording describes** ("mimics existing formats or stories to a degree that the videos feel interchangeable", "giving the impression of mass production"; see Step 8). I cannot see from outside whether any of these channels has been accepted for monetization, refused, or will be removed. The 62-to-92-day group being at 78% says they survive at least three months.
- **Crowding is rising but has not yet clearly cut results.** 146 of the 369 channels were created in the last 61 days. Among channels 31 to 61 days old, 12 of 41 that entered a state with one or two earlier recent channels are past both thresholds (29%), against 10 of 41 that entered a state with three or more (24%): a small difference on small numbers.

### What round two changed

| Part of the recommendation | Round one | Round two | How sure now |
|---|---|---|---|
| Format: a channel about one US state | 32 of 73 small channels broke out | 123 of 354; new channels 2.5 times as likely to reach both thresholds as others | **Firm** |
| Reaching both thresholds in 14 days | Rare (3 examples) | Rare: 3 of 36 had the subscribers, 1 had both | **Firm that it is rare** |
| Reaching them in about three months | 8 of 29 | 54 of 181 (18% to 30% depending on how found) | Fairly firm |
| Kind of video | "Why" documentaries on land and water; limit lists | A mix; food, forbidden places, local habits, "why"; land and history do poorly | Fairly firm; my earlier advice is withdrawn |
| State | Michigan (one search page) | Oregon, with Washington as the alternative (all 50 states compared) | Moderate: small numbers per state, and the state matters less than the channel |
| Monetization approval for this format | My reading of the rules | Unchanged, and the copying is more visible than I first reported | **Unknown: the main risk** |
