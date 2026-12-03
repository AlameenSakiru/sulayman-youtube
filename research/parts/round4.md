## Round four. A faster pick that is still rarely copied (confirmed as the overall pick in round five)

You rejected the round-three pick (old American industry and machines) as too slow and still a worry for approval, and asked me to research three directions and choose by the numbers: physics and space explainers, everyday life in the past, and Cold War and military machines. This section is that research and it replaces the round-three recommendation.

**The pick: a channel that explains wars and military machines from start to finish**, one complete story per video in about 20 minutes, leaning toward the Cold War. It is the fastest of the three directions on most measures and the least copied. It does not make 14 days likely; nothing I measured does.

### What I collected

- **New pages, read slowly, search and channel pages only** (your choice after the bot check). 150 search pages (25 search phrases per direction, each read twice), then 653 channels found on them, then the exact upload dates of 418 of those channels.
- **No bot check appeared.** I read no video pages.
- **Sample:** 2,960 search results, 1,062 channels seen, 653 measured (647 with English titles), 12,776 video listings. Added to the earlier samples, the analysis covers 2,621 English channels.
- **How a channel is assigned to a direction:** at least half of its long-video titles match that direction's word list, and it is not a sleep channel. That gives 132 physics and space channels, 138 everyday-life channels and 157 war and military channels. The word lists are in `scripts/21_r4_analyze.py`.
- **This sample is harsher than round three's.** Round four read every search twice, once in YouTube's default ranking and once asking for the newest uploads, which brings in many more channels with few views. The first-round sample, which round three relied on, read only the default ranking. So round-four percentages are lower and are **not comparable with the 25% I gave for the industry format in round three.** The three directions are comparable with each other, and with the one-state format from round two, which was collected the same two ways.
- **For a like-for-like look at round three:** in the samples collected before round four, new channels past both thresholds were 3 of 12 for war and military, 2 of 7 for physics and space, 3 of 26 for everyday life, and 5 of 18 for the industry format. All four are too small to rank.

### 1. The three directions side by side

"Both thresholds" means 1,000 subscribers and an estimated 4,000 watch hours. Watch hours are an estimate: views times video length, **assuming** viewers watch 20% of each video.

{{gen:r4_results.md}}

- **Wars and military machines has the most new channels past both thresholds: 14 of 88 (16%, range 10 to 25%).** Physics and space: 5 of 64 (8%, range 3 to 17%). Everyday life: 5 of 57 (9%, range 4 to 19%).
- **That lead is not statistically firm.** Comparing 14 of 88 with the other two together (10 of 121), a gap this size would appear by chance about one time in eight. Treat it as the most likely ranking, not a proven one.
- **All three are slower than the one-state format** (54 of 181, 30%), which is the format with the copying problem.
- **Most new channels fail in every direction.** Between 76% and 86% of new channels have a typical video under 1,000 views.
- **Subscribers come most easily in physics** (about 0.52 per 100 views, so about 190,000 views for 1,000 subscribers) and least easily in war and military (about 0.36, so about 280,000 views; the middle half of channels ranges from 0.22 to 0.60). These rest on 13, 9 and 25 channels.

### 2. How risky each direction looks

I still cannot read approval itself. These are the things I can see on public pages that YouTube's rules name: copying, mass production, and misleading claims.

{{gen:r4_copying.md}}

{{gen:r4_flags.md}}

- **Physics is not the low-risk option it looked like in round three.** On the larger sample, 8.8% of its titles exist word for word on another channel and 23% of its channels carry three or more copied titles. The fastest new physics channels are being cloned: the same title ("The Speed of Light Was NEVER About Light…") appears on a 63-day-old channel and on a 16-day-old one.
- **Physics also has two problems the others do not.** 14% of its channels put a real scientist's name in their titles (Feynman, Brian Cox, Brian Greene, Neil deGrasse Tyson) on videos those people did not make, and 13% run "James Webb just found…" news claims. 61% of new physics channels carry at least one flag.
- **Wars and military machines is the least copied: 0.9% of 2,877 titles** word for word, 6.4% sharing six words, 2% of channels with three or more copied titles. Its one visible problem is flooding: 15% of channels upload seven or more videos a week, some of them an hour long each.
- **Everyday life is in between** (1.6% copied, 13.4% sharing six words).

Do the channels without any flag still succeed?

{{gen:r4_clean.md}}

- **In war and military, 9 of the 67 new channels with no flag are past both thresholds (13%, range 7 to 24%).** That is the number to plan on, since you would be one of these.
- Flagged channels in this direction do better still (5 of 21 new ones, four of the five flagged for flooding). I do not recommend flooding: it is the mass-production pattern the rules describe.

### 3. Speed: how old the channels were

{{gen:r4_speed.md}}

- **Inside 14 days it is rare everywhere.** Counting channels whose first upload was 14 days ago or less: war and military 1 of 17 had 1,000 subscribers, everyday life 1 of 16 (a second one is an old account with 5,290 subscribers and 785 views, which I do not count), physics 0 of 6.
- **From the third week, war and military pulls ahead.** Of its channels aged 21 days or less, 2 of 19 are past both thresholds (range 3 to 31%); aged 45 days or less, 8 of 56 (14%, range 7 to 26%). Physics: 0 of 10 and 4 of 42. Everyday life: 1 of 9 and 1 of 37.
- **No physics channel under 31 days old had 1,000 subscribers (0 of 24).**
- **The everyday-life channel that did it in 11 days is a Christmas channel in December.** Channels in that direction with 30% or more seasonal titles: 2 of 11 new ones past both thresholds; the rest: 3 of 46. Part of that direction's speed will not last past the holidays.

**The new channels past both thresholds, all three directions:**

{{gen:r4_winners.md}}

- The two youngest in the whole sample that are not seasonal are both war and military: **AWM Cold War** (15 days old, 13 videos, 5,960 subscribers, 788,197 views) and **Battle Calendar** (17 days old, 4 videos, 1,970 subscribers, 689,201 views).
- I can see that they were past the thresholds on the day I read them. I cannot see which day they crossed.

### 4. Inside the war and military direction: what works

**Sub-formats** (a channel gets a label when 40% or more of its titles match; most war channels mix several kinds, so treat this as a rough guide):

{{gen:r4_subformats.md}}

- **Channels that explain whole wars, battles or weapon families do best: 7 of 17 small channels broke out (41%) and 4 of 13 new ones are past both thresholds (range 13 to 58%).** It is 18 channels, so the range is wide.
- Machine channels (how a ship, tank or aircraft was built and worked) are the largest group and close to the direction's average: 5 of 35 new channels.
- Single battles and soldier stories do worst (4 of 36) and contain most of the flooding channels.

**Title families.** Videos are long videos from the last 92 days on channels under 20,000 subscribers. A title can be in several families.

{{gen:r4_families.md}}

- **"The whole story in N minutes" is the strongest family: 24% of 104 videos passed 10,000 views**, against 9.2% for all videos. One caution: those 25 videos came from only 4 of the 36 channels that tried it. A title family is not enough on its own.
- **"Inside the…" machine tours (18.9%) and the other side's view (18%)** are next, and both beat their own channel's typical video more than twice as often as average (22.9% and 20.9% against 10.5%). The other side's view has the widest spread of winners (6 channels).
- **Weak families:** "Why…?" questions (5.8% of 224), "Every…" roundups (3.4%), ranked and top-10 lists (4.9% of 41).

**Era and length:**

{{gen:r4_era.md}}

{{gen:r4_length.md}}

- **Cold War titles do somewhat better per video than World War Two titles (12.6% against 8.3%) and fewer channels publish them (73 against 112).** But the Cold War hits came from 8 channels, and of the 11 new channels that are mostly Cold War, only 1 is past both thresholds. So: lean toward the Cold War, do not restrict yourself to it.
- **15 to 25 minutes is the best length** (12 to 13% past 10,000 views). Under 15 minutes almost never works (2.2% of 182). New channels past both thresholds have a median length of 22 minutes; the rest, 28.

**How quickly a channel finds out.** For the 43 new channels whose whole upload history is visible: 9 have a video past 10,000 views. In 6 of the 9 it was one of the first three uploads, and in 4 it was the very first. Channels that work tend to show it early.

**Upload pace does not separate winners from the rest** (4.7 a week against 4.3). Your planned pace of one every two to three days is slightly below both.

**The best recent videos on small channels in this direction:**

{{gen:r4_top_videos.md}}

### 5. The recommendation

**Start a channel that explains wars and military machines from start to finish, leaning toward the Cold War (1945 to 1991).** Each video tells one complete story: a war, a crisis, a campaign or a machine, in 18 to 24 minutes, with an AI voice over maps, archive film and photographs.

**Why this one, on your two complaints:**

| | Wars and military machines | Physics and space | Everyday life in the past | One US state (round two) |
|---|---|---|---|---|
| New channels past both thresholds | 14 of 88 (16%) | 5 of 64 (8%) | 5 of 57 (9%) | 54 of 181 (30%) |
| Channels aged 45 days or less past both | 8 of 56 | 4 of 42 | 1 of 37 | not computed this way |
| Youngest non-seasonal channel past both | 15 days | 34 days | 70 days (a Christmas channel did it in 11) | 15 to 30 days |
| Titles copied word for word | 0.9% | 8.8% | 1.6% | 46% |
| Channels with any risk flag | 17% | 48% | 14% | 63% have 3+ copied titles |

- **Speed:** it is the only one of the three where channels in the sample were past both thresholds in their third week without seasonal help.
- **Approval:** it is the least copied, has no impersonation of real people and almost no news-style claims.

**What I am not telling you:**

- **I am not telling you 14 days is likely.** One channel in 17 had 1,000 subscribers within 14 days of its first upload. A realistic plan is four to eight weeks, with roughly a one-in-seven chance of being past both thresholds inside three months (9 of 67 for channels run without flooding, range 7 to 24%).
- **I am not telling you approval is safe.** It is unmeasured. No AI-voiced channel is guaranteed.
- **I am not telling you the lead over the other two directions is proven.** It is the best reading of small numbers.

**Your "avoid" list.** You asked me to avoid disasters and tragedy. War history touches both. Keep the channel on machines, strategy, logistics, espionage and crises that ended without fighting, and leave out atrocities and mass-casualty events. That also keeps videos away from the subjects advertisers restrict (my reading of YouTube's advertiser-friendly rules from general knowledge; I could not open the page to check).

**Approval risks that are in your control:**

- **Sources.** "What Soviet pilots really thought" only stands up if it is built on real memoirs, interviews or declassified reports. Invented quotes are the weak point of this format.
- **Pictures.** Use real archive film and photographs with a credit, and maps. Do not present AI images as photographs of real events. United States government film and photographs are generally free to use (general knowledge; check the credit line on each item). Soviet and other footage is not automatically free.
- **Pace.** Three to four videos a week, each one researched. Do not copy the channels uploading ten hour-long videos a week.
- **No conflicts still going on.** They bring ad limits and misinformation rules.

**Channel names.** A handle that returns "no channel page" is free as a handle today; another channel may still use the same display name.

| Name | Handle check on 3 December 2026 |
|---|---|
| **Steel and Strategy** (my choice) | @SteelAndStrategy: no channel page |
| The Whole Campaign | @TheWholeCampaign: no channel page |
| Flight Deck History (narrower: naval and air) | @FlightDeckHistory: no channel page |
| Map Room History | @MapRoomHistory: taken |
| Cold Front History | @ColdFrontHistory: taken |
| Start to Finish History | @StartToFinishHistory: taken |

I avoided names that imitate channels in the sample ("The Entire War", "The Operations Room").

**Title rules, from the tables above:**

1. **Promise the whole story**, in your own words. Changed in round five: do not use the "The ENTIRE History of X in N Minutes" formula (24% of such war videos passed 10,000 views against 9.2% for all, but from only 4 channels, and the formula is being cloned across subjects; see round five, section 5).
2. **Use "Inside the…" for machines** (18.9%; beats its own channel three times over 22.9% of the time).
3. **Use the other side's view only when you have a real source** (18%).
4. **Do not open with "Why".** 5.8% on 224 videos.
5. **Skip "Every…" roundups and top-10 rankings** (3.4% and 4.9%).
6. **Make every video 18 to 24 minutes.** Never under 15.
7. **Write your own titles.** Before publishing, search the title; if the same wording exists, change it.

**Ten first videos** (five titles reworded in round five so that none uses the cloned "…in N minutes" formula). None of these titles exists in my data in the same wording. The facts in brackets are from general knowledge and must be verified before scripting.

1. **The Cold War From Start to Finish: 1945 to 1991** (the channel's anchor video)
2. **How the Berlin Airlift Fed a City by Air** (June 1948 to September 1949)
3. **Inside the SR-71 Blackbird: The Jet Built to Outrun Missiles** (first flew 1964; cruised above Mach 3)
4. **The Cuban Missile Crisis Explained Day by Day** (thirteen days in October 1962; it ended without fighting)
5. **Inside a Typhoon-Class Submarine: The Largest Submarine Ever Built** (Soviet, 1980s; no title in my data mentions it)
6. **What America Found Inside the MiG-25 After a Soviet Pilot Defected** (Viktor Belenko landed in Japan in September 1976)
7. **The Space Race, From Sputnik to the Handshake in Orbit** (Sputnik 1957 to Apollo-Soyuz 1975)
8. **Inside the B-52: Why a 1950s Bomber Is Still Flying** (in service since 1955)
9. **The Battle of the Atlantic: Convoys, Codes and U-Boats** (1939 to 1945; keep it on convoys, codes and technology)
10. **How the Aircraft Carrier Replaced the Battleship** (Taranto 1940, Midway 1942)

**The first 14 days.**

- Publish seven videos, one every two days, in the order above. That is the fast end of the pace you chose.
- Rotate the three title families so you learn which one your channel is rewarded for.
- **Check after the sixth upload.** Channels that worked usually had a 10,000-view video among their first three. If nothing has passed 1,000 views after six, change the title family and thumbnails before making more. This rule is my judgement from the first-upload numbers, not a measured threshold.
- The view target for 1,000 subscribers is about 280,000 (range 170,000 to 450,000). At 22 minutes and 20% watched (an assumption), 4,000 hours needs about 55,000 views, so subscribers are the harder threshold.

### How sure I am

| Claim | Evidence | Confidence |
|---|---|---|
| War and military titles are rarely copied | 0.9% of 2,877 titles; 2% of 157 channels | High |
| Physics and space carries more copying, impersonation and news claims | 48% of 132 channels flagged | High |
| War and military is the fastest of the three | 14 of 88 against 5 of 64 and 5 of 57; chance alone gives this about 1 time in 8 | Moderate |
| "Whole story" titles work best inside it | 24% of 104 videos, from 4 channels | Moderate to low |
| A new channel reaches both thresholds in 14 days | 1 of 17 | It is unlikely; high confidence in that |
| YouTube approves the channel | Not measured | Unknown |
