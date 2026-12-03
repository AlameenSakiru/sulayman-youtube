"""Step 2b (repair). About 14% of /videos responses arrived without the header line that
carries the subscriber count. For those channels only, read the public /about page once
more and take the subscriber count from there. Stops on a bot check."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from ytlib import BotCheck, parse_count
import importlib
c2 = importlib.import_module("02_channels")

DATA = c2.DATA
CH = c2.CH


def main():
    rows = list(csv.DictReader(open(CH)))
    todo = [r for r in rows if not r["subscribers"]]
    print("missing subscriber counts:", len(todo), flush=True)
    fails = 0
    for i, r in enumerate(todo, 1):
        try:
            about = c2.read_page(f"https://www.youtube.com/channel/{r['channel_id']}/about?hl=en&gl=US", c2.parse_about)
        except BotCheck as e:
            print("BOT CHECK - stopping:", e, flush=True)
            break
        if about is None:
            fails += 1
            if fails >= 2:
                print("no page data twice - stopping to be safe", flush=True)
                break
            continue
        fails = 0
        if about != "gone" and about.get("subscribers_text"):
            r["subscribers_text"] = about["subscribers_text"]
            n = parse_count(about["subscribers_text"])
            r["subscribers"] = "" if n is None else n
        if i % 20 == 0 or i == len(todo):
            print(f"{i}/{len(todo)}", flush=True)
    with open(CH, "w", newline="") as f:
        w = csv.DictWriter(f, c2.CH_COLS)
        w.writeheader()
        w.writerows(rows)
    print("still missing:", sum(1 for r in rows if not r["subscribers"]), flush=True)


if __name__ == "__main__":
    main()
