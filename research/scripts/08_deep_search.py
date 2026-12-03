"""Deeper pass, part 1: more public search pages for the chosen format.

For each of 34 states: four pages of long videos uploaded this month
  towns      : "<state> towns", relevance order            (17 states already read in 07_state_check)
  towns_new  : "<state> towns", with YouTube's "upload date" sort option requested
               (YouTube returns a different, lower-view mix; it is not strictly chronological)
  why        : "why <state>", relevance order
  history    : "<state> history documentary", relevance order
plus 12 Michigan / Great Lakes topic queries (this month >20 min, and this year).
Resumable. Stops on a bot check."""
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
OUT = os.path.join(DATA, "deep_search_results.csv")
PAGES = os.path.join(DATA, "deep_search_pages.csv")
MONTH_LONG = "EgYIBBABGAI%3D"
MONTH_LONG_NEW = "CAISBggEEAEYAg%3D%3D"
YEAR = "EgQIBRAB"
STATES = ["Michigan", "Ohio", "Pennsylvania", "Tennessee", "Georgia", "North Carolina", "Florida", "Colorado",
          "Arizona", "Minnesota", "Missouri", "Illinois", "New York", "Alabama", "Indiana", "Virginia",
          "Texas", "California", "Wisconsin", "Washington state", "Oregon", "Iowa", "Oklahoma", "Kentucky",
          "South Carolina", "Louisiana", "Massachusetts", "New Jersey", "Maryland", "Kansas", "Arkansas",
          "Montana", "Maine", "West Virginia",
          # the remaining 16 states, added in a second run so that all 50 are covered
          "Alaska", "Connecticut", "Delaware", "Hawaii", "Idaho", "Mississippi", "Nebraska", "Nevada",
          "New Hampshire", "New Mexico", "North Dakota", "Rhode Island", "South Dakota", "Utah", "Vermont", "Wyoming"]
MI_TOPICS = ["Great Lakes documentary", "Lake Superior", "Lake Michigan history", "Upper Peninsula Michigan",
             "Detroit history", "Michigan history", "Great Lakes freighter", "Great Lakes ships history",
             "Michigan geology", "Mackinac", "Michigan copper mining history", "Detroit auto industry history"]
COLS = ["group", "query", "variant", "rank", "video_id", "title", "channel_name", "channel_id", "views",
        "published_text", "age_days_mid", "length_sec", "fetched_at"]


def jobs():
    done17 = {"Michigan", "Ohio", "Pennsylvania", "Tennessee", "North Carolina", "Florida", "Colorado", "Arizona",
              "Minnesota", "Missouri", "Illinois", "New York", "Alabama", "Indiana", "Virginia", "Texas", "California"}
    for st in STATES:
        if st not in done17:
            yield st, f"{st} towns", "towns", MONTH_LONG
        yield st, f"{st} towns", "towns_new", MONTH_LONG_NEW
        yield st, f"why {st}", "why", MONTH_LONG
        yield st, f"{st} history documentary", "history", MONTH_LONG
    for q in MI_TOPICS:
        yield "Michigan topics", q, "month_long", MONTH_LONG
        yield "Michigan topics", q, "year", YEAR


def main():
    done = set()
    if os.path.exists(PAGES):
        done = {(r["query"], r["variant"]) for r in csv.DictReader(open(PAGES))}
    new = not os.path.exists(OUT)
    f, fp = open(OUT, "a", newline=""), open(PAGES, "a", newline="")
    w, wp = csv.DictWriter(f, COLS), csv.DictWriter(fp, ["group", "query", "variant", "url", "n_videos", "fetched_at"])
    if new:
        w.writeheader()
        wp.writeheader()
    todo = [j for j in jobs() if (j[1], j[2]) not in done]
    print("pages to read:", len(todo), flush=True)
    for group, q, variant, sp in todo:
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q) + "&hl=en&gl=US&sp=" + sp
        vids, d = [], None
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
        if d is None:
            print("no page data twice - stopping to be safe", url, flush=True)
            return 2
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        for rank, v in enumerate(vids, 1):
            owner = (v.get("ownerText") or {}).get("runs") or [{}]
            be = (owner[0].get("navigationEndpoint") or {}).get("browseEndpoint") or {}
            pub = text_of(v.get("publishedTimeText"))
            w.writerow({"group": group, "query": q, "variant": variant, "rank": rank, "video_id": v.get("videoId"),
                        "title": text_of(v.get("title")), "channel_name": owner[0].get("text", ""),
                        "channel_id": be.get("browseId", ""), "views": parse_count(text_of(v.get("viewCountText"))),
                        "published_text": pub, "age_days_mid": parse_age_days(pub)[1],
                        "length_sec": parse_length(text_of(v.get("lengthText"))), "fetched_at": now})
        wp.writerow({"group": group, "query": q, "variant": variant, "url": url, "n_videos": len(vids), "fetched_at": now})
        f.flush()
        fp.flush()
        print(f"{group:<16} {q:<38} {variant:<10} {len(vids)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
