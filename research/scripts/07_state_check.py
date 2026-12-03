"""Light check for the final recommendation: one public search page per candidate state
("<state> towns", long videos uploaded this month) to see how much is being uploaded,
how it is doing, and how many of the uploading channels are dedicated to that state.
18 requests in total. Stops on a bot check."""
import csv
import datetime
import os
import re
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(__file__))
from ytlib import BotCheck, fetch, initial_data, parse_age_days, parse_count, parse_length, text_of, walk

DATA = os.environ.get("YT_DATA_DIR") or os.path.join(os.path.dirname(__file__), "..", "data")
OUT = os.path.join(DATA, "state_check_results.csv")
STATES = ["Michigan", "Ohio", "Pennsylvania", "Tennessee", "Georgia", "North Carolina", "Florida", "Colorado",
          "Arizona", "Minnesota", "Missouri", "Illinois", "New York", "Alabama", "Indiana", "Virginia",
          "Texas", "California"]
COLS = ["state", "rank", "video_id", "title", "channel_name", "channel_id", "views", "published_text", "length_sec", "fetched_at"]


def main():
    done = set()
    if os.path.exists(OUT):
        done = {r["state"] for r in csv.DictReader(open(OUT))}
    new = not os.path.exists(OUT)
    f = open(OUT, "a", newline="")
    w = csv.DictWriter(f, COLS)
    if new:
        w.writeheader()
    for st in STATES:
        if st in done:
            continue
        url = ("https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(st + " towns")
               + "&hl=en&gl=US&sp=EgYIBBABGAI%3D")
        vids = []
        for attempt in (1, 2):
            try:
                html, code = fetch(url)
            except BotCheck as e:
                print("BOT CHECK - stopping:", e, flush=True)
                return 2
            d = initial_data(html) if html else None
            if html and d is None and re.search(r"unusual traffic|recaptcha/api|not a robot", html, re.I):
                print("BOT CHECK page - stopping", flush=True)
                return 2
            vids = walk(d, "videoRenderer", []) if d else []
            if vids:
                break
            if attempt == 1:
                time.sleep(40)
        if not vids and d is None:
            print("no page data twice - stopping", flush=True)
            return 2
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        for rank, v in enumerate(vids, 1):
            owner = (v.get("ownerText") or {}).get("runs") or [{}]
            be = (owner[0].get("navigationEndpoint") or {}).get("browseEndpoint") or {}
            w.writerow({"state": st, "rank": rank, "video_id": v.get("videoId"), "title": text_of(v.get("title")),
                        "channel_name": owner[0].get("text", ""), "channel_id": be.get("browseId", ""),
                        "views": parse_count(text_of(v.get("viewCountText"))),
                        "published_text": text_of(v.get("publishedTimeText")),
                        "length_sec": parse_length(text_of(v.get("lengthText"))), "fetched_at": now})
        f.flush()
        print(st, len(vids), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
