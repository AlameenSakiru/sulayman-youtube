"""Step 2a. Read public YouTube search result pages for every niche keyword.

Two pages per keyword:
  month_long : uploaded this month, videos only, longer than 20 minutes (relevance order)
  year       : uploaded this year, videos only (relevance order)
Resumable: pages already logged in data/search_pages.csv are skipped.
Stops immediately on a bot check."""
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
VARIANTS = {"month_long": "EgYIBBABGAI%3D", "year": "EgQIBRAB"}
RES = os.path.join(DATA, "search_results.csv")
PAGES = os.path.join(DATA, "search_pages.csv")
RES_COLS = ["niche", "keyword", "variant", "rank", "video_id", "title", "channel_name",
            "channel_id", "channel_handle", "views", "published_text", "age_days_mid",
            "length_text", "length_sec", "fetched_at"]
PAGE_COLS = ["niche", "keyword", "variant", "url", "n_videos", "fetched_at"]


def main():
    kws = list(csv.DictReader(open(os.path.join(DATA, "keywords.csv"))))
    done = set()
    if os.path.exists(PAGES):
        for r in csv.DictReader(open(PAGES)):
            done.add((r["keyword"], r["variant"]))
    new_res = not os.path.exists(RES)
    new_pages = not os.path.exists(PAGES)
    fres = open(RES, "a", newline="")
    fpages = open(PAGES, "a", newline="")
    wres = csv.DictWriter(fres, RES_COLS)
    wpages = csv.DictWriter(fpages, PAGE_COLS)
    if new_res:
        wres.writeheader()
    if new_pages:
        wpages.writeheader()
    for kw in kws:
        for variant, sp in VARIANTS.items():
            if (kw["keyword"], variant) in done:
                continue
            url = ("https://www.youtube.com/results?search_query="
                   + urllib.parse.quote_plus(kw["keyword"]) + "&hl=en&gl=US&sp=" + sp)
            vids = None
            for attempt in (1, 2):
                try:
                    html, code = fetch(url)
                except BotCheck as e:
                    print("BOT CHECK - stopping:", e, flush=True)
                    return 2
                d = initial_data(html) if html else None
                if html and re.search(r"unusual traffic|recaptcha/api|not a robot", html, re.I) and d is None:
                    print("BOT CHECK page - stopping", url, flush=True)
                    return 2
                vids = walk(d, "videoRenderer", []) if d else []
                if vids:
                    break
                # an occasional response arrives without results; wait and re-read once
                if attempt == 1:
                    print("empty response, waiting 45s then one re-read:", kw["keyword"], variant, flush=True)
                    time.sleep(45)
            now = datetime.datetime.utcnow().isoformat(timespec="seconds")
            if d is None:
                print("no page data twice in a row - stopping to be safe", url, flush=True)
                return 2
            n = 0
            for rank, v in enumerate(vids, 1):
                owner = (v.get("ownerText") or {}).get("runs") or [{}]
                be = (owner[0].get("navigationEndpoint") or {}).get("browseEndpoint") or {}
                pub = text_of(v.get("publishedTimeText"))
                ln = text_of(v.get("lengthText"))
                wres.writerow({
                    "niche": kw["niche"], "keyword": kw["keyword"], "variant": variant,
                    "rank": rank, "video_id": v.get("videoId"),
                    "title": text_of(v.get("title")),
                    "channel_name": owner[0].get("text", ""),
                    "channel_id": be.get("browseId", ""),
                    "channel_handle": be.get("canonicalBaseUrl", ""),
                    "views": parse_count(text_of(v.get("viewCountText"))),
                    "published_text": pub, "age_days_mid": parse_age_days(pub)[1],
                    "length_text": ln, "length_sec": parse_length(ln), "fetched_at": now})
                n += 1
            wpages.writerow({"niche": kw["niche"], "keyword": kw["keyword"],
                             "variant": variant, "url": url, "n_videos": n,
                             "fetched_at": now})
            fres.flush()
            fpages.flush()
            print(f"{kw['niche']:<24} {kw['keyword']:<45} {variant:<10} {n}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
