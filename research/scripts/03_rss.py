"""Step 2c. For channels that are new (joined 92 days ago or less) or look restarted
(complete video list whose first video is under ~3 months old), read the public RSS feed once to get EXACT upload dates and exact
view counts of the latest 15 uploads. Resumable. Stops on a bot check."""
import csv
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from ytlib import BotCheck, fetch

DATA = os.environ.get("YT_DATA_DIR") or os.path.join(os.path.dirname(__file__), "..", "data")
OUT = os.path.join(DATA, "young_channel_rss.csv")
COLS = ["channel_id", "video_id", "title", "published", "days_ago", "views_exact", "fetched_at"]


def main():
    # optional arguments: channels file and output file (used by the deeper pass)
    global OUT
    src = sys.argv[1] if len(sys.argv) > 1 else "channels.csv"
    if len(sys.argv) > 2:
        OUT = os.path.join(DATA, sys.argv[2])
    ch = list(csv.DictReader(open(os.path.join(DATA, src))))
    cand = []
    for r in ch:
        try:
            n = int(r["n_listed"])
            oldest = float(r["oldest_listed_age_days"]) if r["oldest_listed_age_days"] else None
        except ValueError:
            continue
        try:
            joined = float(r["days_since_joined"])
        except ValueError:
            joined = 1e9
        # new by "Joined" date, or an older account whose whole listing is under ~3 months old
        if n >= 1 and (joined <= 92 or (n < 28 and oldest is not None and oldest <= 110)):
            cand.append(r["channel_id"])
    done = set()
    if os.path.exists(OUT):
        done = {r["channel_id"] for r in csv.DictReader(open(OUT))}
    new = not os.path.exists(OUT)
    f = open(OUT, "a", newline="")
    w = csv.DictWriter(f, COLS)
    if new:
        w.writeheader()
    todo = [c for c in cand if c not in done]
    print(f"candidates {len(cand)}, to fetch {len(todo)}", flush=True)
    now = datetime.datetime.now(datetime.timezone.utc)
    for i, cid in enumerate(todo, 1):
        try:
            xml, code = fetch(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", pause=(1.5, 2.5))
        except BotCheck as e:
            print("BOT CHECK - stopping:", e, flush=True)
            return 2
        if not xml:
            print("fail", code, cid, flush=True)
            continue
        for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
            vid = re.search(r"<yt:videoId>([^<]+)", e)
            pub = re.search(r"<published>([^<]+)", e)
            title = re.search(r"<title>([^<]*)", e)
            views = re.search(r'views="(\d+)"', e)
            if not (vid and pub):
                continue
            dt = datetime.datetime.fromisoformat(pub.group(1))
            w.writerow({"channel_id": cid, "video_id": vid.group(1),
                        "title": (title.group(1) if title else "").replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'"),
                        "published": pub.group(1), "days_ago": round((now - dt).total_seconds() / 86400, 1),
                        "views_exact": views.group(1) if views else "",
                        "fetched_at": now.isoformat(timespec="seconds")})
        f.flush()
        if i % 20 == 0 or i == len(todo):
            print(f"{i}/{len(todo)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
