"""Round five: every direction on one scorecard.

Directions rated together:
  - the three from round four (membership exactly as in round four: earlier samples + round-four sample),
  - one US state (round two) and old industry and machines (round three), for comparison,
  - eight new ones (round-five sample plus matching channels from the earlier samples that had no direction).
A channel joins a round-five direction when 50%+ of its long-video titles match that direction's word rule
(best match wins among the round-five rules); 'sleep history' = a sleep channel (median video 80+ minutes or
30%+ of titles say 'sleep'). Risk flags are the same four as in round four, with more names of living or
recently living speakers added to the 'real person' list.
Tables go to data/tables/r5_*.csv."""
import importlib
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
A = importlib.import_module("04_analyze")
D = importlib.import_module("10_deep_analyze")
M = importlib.import_module("21_r4_analyze")
B = importlib.import_module("22_r4_subformats")
DATA, OUT = A.DATA, A.OUT
COUNTRIES = ("china|india|japan|russia|germany|france|brazil|mexico|canada|australia|indonesia|nigeria|egypt|turkey|iran|italy|spain|argentina|chile|peru|"
             "greece|poland|ukraine|sweden|norway|finland|iceland|greenland|ireland|scotland|portugal|netherlands|switzerland|korea|vietnam|thailand|"
             "philippines|pakistan|bangladesh|saudi|israel|ethiopia|kenya|south africa|congo|mongolia|kazakhstan|new zealand|singapore|africa|europe|asia|"
             "siberia|sahara|antarctica")
R5 = {
    "countries, maps and geography": r"geograph\w*|countr(?:y|ies)|borders?|\bmaps?\b|nobody lives|no one lives|population|continents?|\b(?:" + COUNTRIES + r")\b",
    "companies, brands and products": r"rise and fall|what (?:really )?happened to|downfall|collapse[ds]?|\bfail(?:ed|ure|s)?\b|bankrupt\w*|compan(?:y|ies)|\bbrands?\b|\bchains?\b|\bstores?\b|restaurants?|discontinued|\bceo\b|business|went wrong|billion|mcdonald|walmart|sears|kmart|disney|nokia|kodak|blockbuster|boeing|tesla|apple|amazon|toys r us|costco|starbucks|\bmalls?\b|retail",
    "ancient history and human origins": r"ancient|romans?\b|\brome\b|egypt\w*|pharaohs?|greeks?\b|greece|sparta\w*|persia\w*|mesopotamia|sumer\w*|babylon\w*|early humans|human evolution|prehistoric (?:humans|people|man)|stone age|bronze age|iron age|neanderthals?|homo (?:sapiens|erectus)|caesar|gladiators?|carthage|byzantin\w*|maya\w*|aztecs?|incas?\b",
    "earth, oceans and prehistoric life": r"geolog\w*|\bearth\b|oceans?|deep sea|\bsea\b|dinosaurs?|prehistoric (?:animals?|creatures?|predators?|life|beasts?|world)|ice age|evolution of|animals?|creatures?|fossils?|volcan\w*|tectonic|species|extinct\w*|megalodon|sharks?|whales?|mammoths?|t[. -]?rex|jurassic|cretaceous|permian|cambrian|supercontinent|pangea|glaciers?|predators?",
    "mythology and legends": r"mytholog\w*|\bmyths?\b|\bgods?\b|goddess\w*|legends?\b|folklore|mythical|bible|biblical|zeus|odin|\bthor\b|norse|olympians?|titans?|hades|poseidon|hercules|heracles|achilles|odysse\w+|ragnarok|loki|anubis|osiris|king arthur|angels?|demons?|nephilim|enoch|genesis|jesus|moses|apostles?|trojan",
    "psychology and human behaviour": r"psycholog\w*|behaviou?rs?|\bbrain\b|\bmind\b|philosoph\w*|stoic\w*|\bjung\w*|intelligen\w*|personalit\w*|narcissis\w*|habits?|introverts?|emotion\w*|people who|manipulat\w*|nietzsche|marcus aurelius|schopenhauer|dopamine|trauma|lonel\w*|overthink\w*|anxiety|signs (?:you|someone|of)|machiavell\w*|alan watts",
    "inventions and everyday technology": r"how .{0,40}\bworks?\b|how it.s made|invent\w*|technolog\w*|\btech\b|engineer\w*|machines?|computers?|gadgets?|devices?|electric\w*|engines?|mechanical|transistors?|microchips?|radios?|telephones?|television|internet|clocks?|typewriters?|vacuum tubes?|batter(?:y|ies)|refrigerat\w*|light ?bulbs?",
}
SLEEP = "sleep history"
WHOLE = r"entire (?:history|story)|complete history|full (?:history|story)|whole story|(?:explained|history|story).{0,25}in (?:under )?\d+ minutes|in \d+ minutes"
SIGHT = r"|megalodon|caught on camera|(?:pilot|crew|divers?|fishermen) (?:filmed|saw|captured)|they saw a|is hiding\b|no longer makes sense"   # sighting and 'geologists just found what X is hiding' claims
WHOLE_NAME = "FORMAT: 'the whole history of X in N minutes' (any subject)"
REAL = B.REAL + r"|alan watts|jordan peterson|dolores cannon|joe dispenza|denzel|jim rohn|bob proctor|sadhguru|eckhart tolle|mel robbins|huberman|gabor mat|[|\-–—]\s*carl jung\s*$|warren buffett|morgan freeman"
P, E, W = "physics and space explainers", "everyday life in the past", "Cold War and military machines"
OLD = [P, E, W, "one US state (for comparison)", "machines and industry (for comparison)"]


def main():
    ch0, v0, lv0 = M.load()                                   # exactly the round-four membership
    keep = dict(zip(ch0.channel_id, ch0.direction))
    M.FILES = M.FILES + [("r5_channels.csv", "r5_channel_videos.csv", "round-five sample")]
    have5 = os.path.exists(os.path.join(DATA, "r5_channels.csv"))
    ch, v, lv = M.load()
    ch["direction"] = ch.channel_id.map(keep).fillna("")       # round-five channels start with no direction
    lv = lv[lv.channel_id.isin(ch.channel_id)]
    for k, pat in R5.items():
        lv[k] = lv.title.str.contains(pat, case=False, regex=True)
    sh = lv.groupby("channel_id")[list(R5)].mean()
    ch = ch.join(sh, on="channel_id", rsuffix="_r5")
    ch[list(R5)] = ch[list(R5)].fillna(0)
    free = ch.direction == ""
    best, top = ch[list(R5)].idxmax(axis=1), ch[list(R5)].max(axis=1)
    ch.loc[free & (top >= 0.5) & (ch.n_titles >= 3) & ~ch.is_sleep, "direction"] = best
    ch.loc[free & ch.is_sleep & (ch.sleep >= 0.3) & (ch.n_titles >= 3), "direction"] = SLEEP
    dirs = [d for d in OLD + list(R5) + [SLEEP]]
    print("channels", len(ch), ch.source.value_counts().to_dict())
    print(ch.direction.replace("", "(none)").value_counts().to_dict())

    lvc = M.copy_rates(ch, lv.copy())
    lvc["direction"] = lvc.channel_id.map(ch.set_index("channel_id").direction)
    lvc["real"] = lvc.title.str.contains(REAL, case=False, regex=True)
    lvc["news"] = lvc.title.str.contains(B.NEWS + SIGHT, case=False, regex=True)
    ch["dup_titles"] = ch.channel_id.map(lvc.groupby("channel_id").dup.sum()).fillna(0)
    m = lvc.groupby("channel_id")[["real", "news"]].mean()
    ch = ch.join(m, on="channel_id")
    rss = pd.concat([pd.read_csv(os.path.join(DATA, f)) for f in ("young_channel_rss.csv", "deep_young_channel_rss.csv", "r4_young_channel_rss.csv", "r5_young_channel_rss.csv")
                     if os.path.exists(os.path.join(DATA, f))], ignore_index=True).drop_duplicates(["channel_id", "video_id"])
    r = rss.groupby("channel_id").agg(n=("video_id", "size"), first=("days_ago", "max"), last=("days_ago", "min"))
    r["per_week"] = (r.n - 1) / (r["first"] - r["last"]).clip(lower=1) * 7
    ch = ch.join(r, on="channel_id")
    ch["flag_copied"] = ch.dup_titles >= 3
    ch["flag_real_name"] = ch.real.fillna(0) >= 0.2
    ch["flag_claims"] = ch.news.fillna(0) >= 0.2
    ch["flag_flood"] = (ch.per_week >= 7) | ((ch.total_videos >= 60) & (ch.days_since_joined <= 92))
    ch["clean"] = ~(ch.flag_copied | ch.flag_real_name | ch.flag_claims | ch.flag_flood)

    # a cross-topic FORMAT, rated alongside the directions: channels where 40%+ of titles promise a whole story in a stated time
    whole = lvc.title.str.contains(WHOLE, case=False, regex=True).groupby(lvc.channel_id).mean()
    ch["whole_share"] = ch.channel_id.map(whole).fillna(0)
    ch["whole_format"] = (ch.whole_share >= 0.4) & (ch.n_titles >= 3) & ~ch.is_sleep

    recent = lvc[(lvc.age_days_floor <= 92) & (lvc.age_days_floor >= 3)].merge(ch[["channel_id", "subscribers"]], on="channel_id")
    recent = recent[recent.subscribers < 20000]
    rows = []
    wid = set(ch[ch.whole_format].channel_id)
    for d in dirs + [WHOLE_NAME]:
        g = ch[ch.direction == d] if d != WHOLE_NAME else ch[ch.whole_format]
        if not len(g):
            continue
        s = D.summary(g, d)
        n = g[g.new]
        vg = lvc[lvc.direction == d] if d != WHOLE_NAME else lvc[lvc.channel_id.isin(wid)]
        rv = recent[recent.direction == d] if d != WHOLE_NAME else recent[recent.channel_id.isin(wid)]
        nt = n[n.total_views >= 50000]
        y45, y30, y21 = g[g.days_since_joined <= 45], g[g.days_since_joined <= 30], g[g.days_since_joined <= 21]
        f14 = g[(g.n < 15) & (g["first"] <= 14.99)]
        ratio = (100 * nt.subscribers / nt.total_views).median() if len(nt) else np.nan
        s.update({
            "new_clean": int(n.clean.sum()), "new_clean_at_both": int((n.clean & n.both).sum()),
            "new_clean_at_both_pct": round(100 * (n.clean & n.both).sum() / max(1, n.clean.sum()), 0), "new_clean_ci95": A.ci(int((n.clean & n.both).sum()), int(n.clean.sum())),
            "aged_45_or_less": len(y45), "aged_45_at_both": int(y45.both.sum()), "aged_30_or_less": len(y30), "aged_30_at_both": int(y30.both.sum()),
            "aged_21_or_less": len(y21), "aged_21_at_both": int(y21.both.sum()),
            "first_upload_within_14d": len(f14), "of_those_1000_subs": int((f14.subscribers >= 1000).sum()),
            "youngest_at_both_days": n[n.both].days_since_joined.min() if n.both.any() else np.nan,
            "youngest_clean_at_both_days": n[n.both & n.clean].days_since_joined.min() if (n.both & n.clean).any() else np.nan,
            "new_subs_per_100_views": round(ratio, 2), "new_with_traffic": len(nt), "views_per_1000_subs": round(100000 / ratio, -3) if ratio == ratio and ratio > 0 else np.nan,
            "recent_videos_small_channels": len(rv), "recent_past_10k_pct": round(100 * (rv.views >= 10000).mean(), 1) if len(rv) else np.nan,
            "titles": len(vg), "titles_copied_pct": round(100 * vg.dup.mean(), 1) if len(vg) else np.nan, "titles_sharing_6_words_pct": round(100 * vg.shared6.mean(), 1) if len(vg) else np.nan,
            "copied_channels_pct": round(100 * g.flag_copied.mean()), "real_name_pct": round(100 * g.flag_real_name.mean()), "claims_pct": round(100 * g.flag_claims.mean()),
            "flood_pct": round(100 * g.flag_flood.mean()), "any_flag_pct": round(100 * (~g.clean).mean()), "new_any_flag_pct": round(100 * (~n.clean).mean()) if len(n) else np.nan,
            "created_last_92d_pct": round(100 * g.new.mean()), "median_minutes": round(g.median_length_min.median(), 1),
            "new_uploads_per_week": round(n.per_week.median(), 1) if len(n) else np.nan})
        rows.append(s)
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(OUT, "r5_scorecard.csv"), index=False)
    print(t.set_index("group").T.to_string())
    ch.to_csv(os.path.join(OUT, "r5_all_channels.csv"), index=False)
    lvc[lvc.direction.isin(list(R5) + [SLEEP])][["channel_id", "video_id", "title", "views", "age_text", "age_days_floor", "length_text", "length_sec", "direction", "dup", "shared6", "real", "news"]].to_csv(
        os.path.join(OUT, "r5_videos.csv"), index=False)
    w = ch[ch.new & ch.both & ch.direction.isin(list(R5) + [SLEEP])].sort_values(["direction", "days_since_joined"])
    topv = lvc.sort_values("views", ascending=False).groupby("channel_id").title.apply(lambda s: " || ".join(list(s)[:2]))
    w = w.assign(top=w.channel_id.map(topv))
    w[["direction", "name", "url", "days_since_joined", "subscribers", "total_videos", "total_views", "est_hours", "median_length_min", "per_week",
       "flag_copied", "flag_real_name", "flag_claims", "flag_flood", "clean", "country", "top"]].to_csv(os.path.join(OUT, "r5_new_channels_past_both.csv"), index=False)
    print("\nNEW PAST BOTH (round-five directions)\n", w[["direction", "name", "days_since_joined", "subscribers", "total_videos", "total_views", "per_week", "clean", "top"]].to_string(index=False))


if __name__ == "__main__":
    pd.set_option("display.width", 340, "display.max_columns", 50, "display.max_rows", 400, "display.max_colwidth", 90)
    main()
