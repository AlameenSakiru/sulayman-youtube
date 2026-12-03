"""Deeper pass, part 2: measure the state-dedicated channels found by the extra search
pages (08_deep_search.py and 07_state_check.py) that were not measured before.

A channel is picked for a state when its name contains the state's name, or when at
least two of its videos on that state's pages name the state in the title. For the
Michigan / Great Lakes topic pages a channel is picked when its name contains
Michigan, Great Lakes, Detroit or Mitten, or it has two or more on-topic videos.
Same two public pages per channel as 02_channels.py, same pauses, same stop rules.
Writes deep_channels.csv and deep_channel_videos.csv."""
import csv
import importlib
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
c2 = importlib.import_module("02_channels")
DATA = c2.DATA
MI = re.compile(r"michigan|great lakes|detroit|mitten|lake superior|lake huron|lake erie|upper peninsula|mackinac", re.I)


def pick(max_n):
    rows = []
    p = os.path.join(DATA, "deep_search_results.csv")
    rows += list(csv.DictReader(open(p)))
    p2 = os.path.join(DATA, "state_check_results.csv")
    if os.path.exists(p2):
        for r in csv.DictReader(open(p2)):
            rows.append({"group": r["state"], "query": r["state"] + " towns", "variant": "towns", **r})
    already = set()
    for name in ("channels.csv",):
        q = os.path.join(DATA, name)
        if os.path.exists(q):
            already |= {r["channel_id"] for r in csv.DictReader(open(q))}
    hits = defaultdict(Counter)       # channel -> group -> on-topic videos
    names, queries = {}, defaultdict(set)
    for r in rows:
        cid = r.get("channel_id", "")
        if not cid.startswith("UC"):
            continue
        g = r["group"]
        key = g.replace(" state", "")
        on_topic = bool(MI.search(r["title"])) if g == "Michigan topics" else key.lower() in r["title"].lower()
        if on_topic:
            hits[cid][g] += 1
        names[cid] = r["channel_name"]
        queries[cid].add(r["query"])
    chosen = []
    for cid, c in hits.items():
        g, n = c.most_common(1)[0]
        key = g.replace(" state", "")
        named = bool(MI.search(names[cid])) if g == "Michigan topics" else key.lower() in names[cid].lower()
        if named or n >= 2:
            chosen.append((cid, g, sorted(queries[cid]), sum(c.values()), named, n))
    chosen.sort(key=lambda x: (not x[4], -x[5], x[0]))
    new = [x for x in chosen if x[0] not in already]
    print(f"candidates {len(chosen)}, already measured in the main sample {len(chosen) - len(new)}, new {len(new)}", flush=True)
    return [(cid, g, q, h) for cid, g, q, h, _, _ in new[:max_n]]


if __name__ == "__main__":
    max_n = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    todo = pick(max_n)
    if len(sys.argv) > 2 and sys.argv[2] == "dry":
        print(Counter(t[1] for t in todo).most_common())
        sys.exit(0)
    c2.CH = os.path.join(DATA, "deep_channels.csv")
    c2.VID = os.path.join(DATA, "deep_channel_videos.csv")
    c2.pick_channels = lambda per_niche, per_base, only: todo
    sys.argv = [sys.argv[0]]
    sys.exit(c2.main())
