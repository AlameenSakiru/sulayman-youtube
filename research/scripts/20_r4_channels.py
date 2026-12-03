"""Round four, part 2: measure channels found on the round-four search pages (two public channel pages each).
A channel is a candidate when at least one of its videos on those pages has an on-topic title (word rules below)
and it was not measured before. Candidates are taken in random order (fixed seed), up to a cap per direction,
so that the sample is not sorted by success. Writes r4_channels.csv and r4_channel_videos.csv.
Usage: 20_r4_channels.py [cap per direction=230] [dry]"""
import csv
import importlib
import os
import random
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
c2 = importlib.import_module("02_channels")
DATA = c2.DATA if hasattr(c2, "DATA") else (os.environ.get("YT_DATA_DIR") or os.path.join(os.path.dirname(__file__), "..", "data"))
ON = {
    "physics and space": r"physic|quantum|universe|black hole|\bspace\b|cosmo|galax|planet|\bstars?\b|speed of light|\btime\b|gravity|relativity|proton|electron|\batoms?\b|particle|big bang|einstein|dark matter|dark energy|entropy|dimension|solar system|nasa|webb|telescope|scientists?",
    "everyday life in the past": r"\b(?:18|19)\d\d\b|\b\d0s\b|years ago|life (?:was|in|before|inside)|\blived\b|forgotten|vanished|old[- ]house|old stores?|grandparents|victorian|great depression|childhood|growing up|nostalg|\bdecade|century",
    "cold war and military machines": r"cold war|soviet|ww2|wwii|world war|\btanks?\b|aircraft|pilots?|navy|carriers?|destroyers?|battleships?|submarines?|bombers?|fighters?|generals?|soldiers?|\barmy\b|\bwar\b|military|luftwaffe|german|japanese|vietnam|korea",
}


def pick(cap):
    rows = list(csv.DictReader(open(os.path.join(DATA, "r4_search_results.csv"))))
    already = set()
    for name in ("channels.csv", "deep_channels.csv"):
        q = os.path.join(DATA, name)
        if os.path.exists(q):
            already |= {r["channel_id"] for r in csv.DictReader(open(q))}
    hits, queries = defaultdict(Counter), defaultdict(set)
    for r in rows:
        cid = r.get("channel_id", "")
        if cid.startswith("UC") and re.search(ON[r["group"]], r["title"], re.I):
            hits[cid][r["group"]] += 1
            queries[cid].add(r["query"])
    by = defaultdict(list)
    for cid, c in hits.items():
        by[c.most_common(1)[0][0]].append(cid)
    todo = []
    for g in ON:
        ids = sorted(by[g])
        random.Random(20261203).shuffle(ids)
        new = [i for i in ids if i not in already]
        print(f"{g}: candidates {len(ids)}, measured before {len(ids) - len(new)}, taking {min(cap, len(new))} of {len(new)} new", flush=True)
        todo += [(cid, g, sorted(queries[cid]), sum(hits[cid].values())) for cid in new[:cap]]
    return todo


if __name__ == "__main__":
    cap = int(sys.argv[1]) if len(sys.argv) > 1 else 230
    todo = pick(cap)
    if len(sys.argv) > 2 and sys.argv[2] == "dry":
        sys.exit(0)
    c2.CH = os.path.join(DATA, "r4_channels.csv")
    c2.VID = os.path.join(DATA, "r4_channel_videos.csv")
    c2.pick_channels = lambda per_niche, per_base, only: todo
    sys.argv = [sys.argv[0]]
    sys.exit(c2.main())
