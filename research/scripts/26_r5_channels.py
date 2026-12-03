"""Round five, part 2: measure channels found on the round-five search pages (two public channel pages each).
A channel is a candidate when at least one of its videos on those pages has an on-topic title (word rules below)
and it was not measured before. Candidates are taken in random order (fixed seed), up to a cap per direction,
so the sample is not sorted by success. Writes r5_channels.csv and r5_channel_videos.csv.
Usage: 26_r5_channels.py [cap per direction=85] [dry]"""
import csv
import importlib
import os
import random
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
c2 = importlib.import_module("02_channels")
DATA = c2.DATA
ON = {
    "countries, maps and geography": r"geograph|countr(?:y|ies)|borders?|\bmaps?\b|nobody lives|no one lives|\bpoor\b|\brich\b|\bcit(?:y|ies)\b|islands?|population|\bempty\b|capital|continent|nations?\b",
    "companies, brands and products": r"rise and fall|what happened to|downfall|collapse|fail(?:ed|ure)?|bankrupt|compan(?:y|ies)|brands?|chains?\b|stores?\b|restaurants?|discontinued|\bceo\b|business|empire|went wrong",
    "ancient history and human origins": r"ancient|roman|rome|egypt|greek|greece|early humans|human evolution|prehistoric|stone age|bronze age|neanderthal|civili[sz]ations?|mesopotamia|sumer|pharaoh|homo |ice age humans|empire",
    "earth, oceans and prehistoric life": r"geolog|earth|ocean|deep sea|\bsea\b|dinosaurs?|prehistoric|ice age|evolution|animals?|creatures?|fossils?|volcan|continents?|species|extinct|planet",
    "mythology and legends": r"mytholog|myths?\b|gods?\b|goddess|legends?|folklore|mythical|bible|biblical|zeus|odin|thor\b|norse|greek|egyptian|king arthur|titans?|angels?|demons?",
    "psychology and human behaviour": r"psycholog|behaviou?r|\bbrain\b|\bmind\b|philosoph|stoic|jung|intelligen|personalit|narcissis|habits?|introvert|emotion|people who|manipulat|nietzsche|marcus aurelius",
    "sleep history": r"sleep|asleep|bedtime|sleepy|calm|relax",
    "inventions and everyday technology": r"how .* works?|invent|technolog|\btech\b|engineer|machines?|computers?|gadgets?|devices?|electric|engines?|mechanical|built|made",
}


def pick(cap):
    rows = list(csv.DictReader(open(os.path.join(DATA, "r5_search_results.csv"))))
    already = set()
    for name in ("channels.csv", "deep_channels.csv", "r4_channels.csv"):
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
    cap = int(sys.argv[1]) if len(sys.argv) > 1 else 85
    todo = pick(cap)
    if len(sys.argv) > 2 and sys.argv[2] == "dry":
        sys.exit(0)
    c2.CH = os.path.join(DATA, "r5_channels.csv")
    c2.VID = os.path.join(DATA, "r5_channel_videos.csv")
    c2.pick_channels = lambda per_niche, per_base, only: todo
    sys.argv = [sys.argv[0]]
    sys.exit(c2.main())
