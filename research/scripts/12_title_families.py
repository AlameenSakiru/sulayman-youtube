"""Deeper pass, part 5: which video ideas travel from state to state.

For every long video (8+ min, 7+ days old) of a one-state explainer channel under 20,000 subscribers,
tag the title with a 'family' (regexes below, written after reading the most-viewed titles), then measure
each family across states: videos, channels, states, median views, share with 10,000+ / 50,000+,
and the within-channel breakout rate (video has 3x its own channel's median or more).
Also writes, per state, how many videos of each family already exist (the gap table)."""
import importlib
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
A = importlib.import_module("04_analyze")
DATA, OUT = A.DATA, A.OUT
FAM = {
    "Food places locals drive hours for": r"drive \d+ hours|driv\w+ hours|worth the drive|worth driving",
    "Restaurants, diners, burger / pizza / BBQ joints (other)": r"\brestaurants?\b|\beater(?:y|ies)\b|\bdiners?\b|\bjoints?\b|\bsteakhouses?\b|\bbuffets?\b|\bbakery|\bbakeries\b|\bbbq\b|\bbarbecue\b|\bpizza\b|\bburgers?\b|\bhot dogs?\b|\bseafood\b|\bdrive-?ins?\b",
    "Foods only this state eats": r"\bfoods?\b|\bdish(?:es)?\b|\bsnacks?\b|\bcandy\b|\beats?\b",
    "Places the mob controlled / mafia": r"\bmob\b|\bmafia\b|\bmobsters?\b|\bgangsters?\b",
    "Forbidden places / not allowed to visit": r"\bforbidden\b|not allowed|\boff.limits\b|\bbanned\b|\brestricted\b",
    "Most hated towns": r"\bhated?\b",
    "New laws / things now illegal": r"\blaws?\b|\billegal\b|\bbanned\b",
    "Megaprojects / construction that will change the state": r"megaprojects?|\btransform\w*|\bconstruction\b|\bbeing built\b|\bbillion\b",
    "Winter / weather outlook": r"\bwinter\b|\bsnow\w*|\bweather\b|\balmanac\b|\bforecast\b|\bblizzards?\b",
    "State is hiding something / nobody notices": r"\bis hiding\b|hiding something|never notice|nobody notices|no one notices",
    "People are leaving / exodus": r"\bleaving\b|\bexodus\b|\bfleeing\b|\bmoving out\b|\bmoving away\b|\bescap\w+",
    "Nobody wants to live here / empty towns / cheap homes": r"nobody wants|no one wants|\bempty\b|homes? (?:cost|for|under)|\$\s?\d",
    "Dying / disappearing / ghost towns": r"\bdying\b|\bdisappear\w*|\bghost towns?\b|\bshrinking\b|\bcollaps\w+|\bdeclin\w+",
    "Abandoned places": r"\babandoned\b",
    "Weird / strange / bizarre things": r"\bweird\w*|\bstrange\w*|\bbizarre\b|\bcreepy\b|\bmysterious\b|\bunexplained\b",
    "Only locals know / tourists never see": r"\blocals?\b|\btourists?\b|\boutsiders?\b",
    "Rich towns / old money / mansions": r"\brich\w*|\bwealth\w*|\bbillionaires?\b|\bmillionaires?\b|\bmansions?\b|old money",
    "Poorest / struggling towns": r"\bpoor\w*|\bpoverty\b|\bstruggl\w+|\bbroke\b",
    "Dangerous / safest places": r"\bdangerous\b|\bsafest\b|\bcrime\b|\bviolent\b",
    "Retire here / cheap living / off grid": r"\bretire\w*|\bcheap\w*|\baffordable\b|off.grid|almost nothing|cost of living",
    "Stores, malls and chains that closed or vanished": r"\bstores?\b|\bmalls?\b|\bchains?\b|\bgrocery\b|\bsupermarkets?\b|\bshops?\b",
    "Things that are gone / remember when": r"\bvanish\w*|\bno longer\b|\bremember\b|\bgone\b|\bclosed\b|\bused to\b|\bmiss\b|\bforgotten\b|\blost\b",
    "Best / most beautiful / charming small towns": r"\bbest\b|\bbeautiful\b|\bcharming\b|\bcoziest\b|\bprettiest\b|\bhidden gems?\b",
    "How people here talk / things only they say or do": r"\bsay\b|\bwords?\b|\bslang\b|\baccents?\b|\bpronounc\w+|\bnormal in\b|nowhere else|\bonly in\b",
    "Lakes, rivers, parks, land": r"\blakes?\b|\brivers?\b|\bwaterfalls?\b|\bstate parks?\b|\bmountains?\b|\bcaves?\b|\bislands?\b|\bbeach\w*|\bgeolog\w+|\bbeneath\b|\bunderground\b",
    "History of a place / rise and fall / what happened to": r"\bhistory\b|rise and fall|what happened|\bbuilt\b|\bcentury\b|\b1[89]\d\d\b|\bstory of\b",
    "Roads and highways": r"\bhighways?\b|\broads?\b|\binterstates?\b|\broutes?\b|\bbridges?\b",
    "Why ... (explainer question)": r"^\W*why\b",
}
ORDER = list(FAM)


def load():
    ex = pd.read_csv(os.path.join(OUT, "deep2_explainer_channels.csv"))
    v = pd.concat([pd.read_csv(os.path.join(DATA, f)) for f in ("channel_videos.csv", "deep_channel_videos.csv")],
                  ignore_index=True).drop_duplicates(["channel_id", "video_id"])
    small = ex[ex.subscribers.fillna(0) < 20000]
    v = v[v.channel_id.isin(small.channel_id) & (v.length_sec >= 480) & v.views.notna()].copy()
    v = v[pd.to_numeric(v.age_days_floor, errors="coerce") >= 7]
    m = small.set_index("channel_id")
    v["state"] = v.channel_id.map(m.state)
    v["new_channel"] = v.channel_id.map(m.new)
    v["ch_median"] = v.groupby("channel_id").views.transform("median")
    v["n_ch"] = v.groupby("channel_id").views.transform("size")
    v["eligible"] = (v.n_ch >= 8) & (v.ch_median > 0)
    v["breakout"] = v.eligible & (v.views >= 3 * v.ch_median)
    v["title"] = v.title.fillna("")
    for k, pat in FAM.items():
        v[k] = v.title.str.contains(pat, case=False, regex=True)
    return ex, v


def main():
    ex, v = load()
    base = {"family": "ALL VIDEOS", "videos": len(v), "channels": v.channel_id.nunique(), "states": v.state.nunique(),
            "median_views": v.views.median(), "pct_10k": round(100 * (v.views >= 10000).mean(), 1), "pct_10k_ci95": "",
            "pct_50k": round(100 * (v.views >= 50000).mean(), 1),
            "breakout_rate_pct": round(100 * v[v.eligible].breakout.mean(), 1), "breakout_ci95": "",
            "states_with_a_50k_video": v[v.views >= 50000].state.nunique()}
    rows = [base]
    for k in ORDER:
        g = v[v[k]]
        e = g[g.eligible]
        rows.append({"family": k, "videos": len(g), "channels": g.channel_id.nunique(), "states": g.state.nunique(),
                     "median_views": g.views.median(), "pct_10k": round(100 * (g.views >= 10000).mean(), 1),
                     "pct_10k_ci95": A.ci(int((g.views >= 10000).sum()), len(g)),
                     "pct_50k": round(100 * (g.views >= 50000).mean(), 1),
                     "breakout_rate_pct": round(100 * e.breakout.mean(), 1) if len(e) else np.nan,
                     "breakout_ci95": A.ci(int(e.breakout.sum()), len(e)),
                     "states_with_a_50k_video": g[g.views >= 50000].state.nunique()})
    t = pd.DataFrame(rows)
    t = pd.concat([t.iloc[:1], t.iloc[1:].sort_values("pct_10k", ascending=False)])
    t.to_csv(os.path.join(OUT, "deep3_title_families.csv"), index=False)
    print(t.to_string(index=False))
    untagged = v[~v[ORDER].any(axis=1)]
    print("videos in no family:", len(untagged), "of", len(v), "| their median", untagged.views.median(), "| 10k+ %", round(100 * (untagged.views >= 10000).mean(), 1))

    # gap table: videos per family per state, and best video
    cnt = pd.DataFrame({k: v[v[k]].groupby("state").size() for k in ORDER}).fillna(0).astype(int).T
    cnt.to_csv(os.path.join(OUT, "deep3_family_counts_by_state.csv"))
    best = pd.DataFrame({k: v[v[k]].groupby("state").views.max() for k in ORDER}).T
    best.to_csv(os.path.join(OUT, "deep3_family_best_views_by_state.csv"))
    # top examples per family
    ex_rows = []
    for k in ORDER:
        for r in v[v[k]].sort_values("views", ascending=False).head(5).itertuples():
            ex_rows.append({"family": k, "title": r.title, "views": r.views, "state": r.state, "video_id": r.video_id})
    pd.DataFrame(ex_rows).to_csv(os.path.join(OUT, "deep3_family_examples.csv"), index=False)
    v[["channel_id", "video_id", "title", "views", "age_text", "length_text", "state", "new_channel", "breakout"] + ORDER].to_csv(
        os.path.join(OUT, "deep3_videos_tagged.csv"), index=False)


if __name__ == "__main__":
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 400, "display.max_colwidth", 70)
    main()
