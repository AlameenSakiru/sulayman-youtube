## Step 3. Where small channels are breaking out

**Definition.** A small active channel has under 20,000 subscribers and at least 3 videos of 8 minutes or more uploaded in the last 6 months. It "broke out" if at least one of those videos has 50,000 or more views. The "95% range" is the Wilson interval: with samples this size the true share could sit anywhere inside it.

### By keyword lane

{{gen:step3.md}}

Across every lane together, 182 of 719 small active channels (25%) had a 50,000-view video.

**How to read it.**
- Most lanes cannot be told apart. With 15 to 45 small channels per lane the ranges overlap heavily; only the extremes are safe to call. Science (15 of 37), US states and relocation (15 of 42), engineering (12 of 34) and industry and mining (14 of 46) sit above the pooled 25%; roads and infrastructure (1 of 21), space (1 of 12) and general history (3 of 22) sit below it.
- **Your earlier figure of 39 to 55% for Great Lakes and places does not hold for those keyword lanes today:** Great Lakes and regional is 23% (9 of 39, range 13 to 38%) and places and geography is 16% (5 of 32, range 7 to 32%). The format cut below shows where that strength now sits.
- The last column is the sobering one: the *typical* video of a small channel gets a few hundred views in almost every lane. A breakout is one video, not a channel's normal result.
- Sleep history and nature look strong here but are set aside later: sleep history has only 16 small channels in the lane and fails the new-channel test in Step 6, and nature films depend on footage you cannot make with an AI voice and stock pictures.

### By format (the more useful cut)

Keywords are a blunt tool: the "engineering" keyword found an organised-crime channel, and US town channels turned up under six different lanes. So I also labelled every channel by what its titles are actually about, using fixed word patterns (`scripts/04b_formats.py`). A channel gets a format when at least 40% of its listed titles match. This labelling is mine and it is rough; 751 of the 1,333 channels stay "mixed / other".

{{gen:formats.md}}

**What stands out.**
- **US states, towns and regions: 32 of 73 small active channels broke out (44%, range 33 to 55%)**, against 20% (range 17 to 25%) for the mixed remainder. The two ranges do not overlap, and this is the largest sample of any format. It matches the 39 to 55% you had before; the strength is in the format, not in the "Great Lakes" keyword.
- Industry, machines and megaprojects (22 of 64, 34%) and everyday life in past decades (12 of 42, 29%) are above the remainder, but their ranges overlap it, so treat them as "probably better", not proven.
- Science and space explainers score 38%, on only 13 small channels.
- **Sleep history looks crowded:** 70 channels, 7 of 54 small ones broke out (13%), and none of the 17 new channels with 30 or fewer videos has a hit.
- Invented stories and ancient-mystery channels have the highest shares on tiny samples (8 and 4 channels). They are dropped in Step 8 for policy reasons.
