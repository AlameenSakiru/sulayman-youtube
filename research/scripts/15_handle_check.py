"""Check whether a YouTube handle already has a channel: read https://www.youtube.com/@Handle once.
404 = no channel with that handle today. Appends to data/handle_check.csv. Usage: 15_handle_check.py Handle1 Handle2 ..."""
import csv
import datetime
import os
import sys
import urllib.error
import urllib.request
import random
import time

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
OUT = os.path.join(DATA, "handle_check.csv")


def main():
    rows = list(csv.DictReader(open(OUT))) if os.path.exists(OUT) else []
    cols = ["handle", "status", "checked_at"]
    with open(OUT, "a", newline="") as f:
        w = csv.DictWriter(f, cols)
        if not rows:
            w.writeheader()
        for h in sys.argv[1:]:
            req = urllib.request.Request(f"https://www.youtube.com/@{h}", headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    code, body = r.status, r.read(200000).decode("utf-8", "ignore")
            except urllib.error.HTTPError as e:
                code, body = e.code, ""
            if code in (403, 429) or "unusual traffic" in body:
                print("BOT CHECK - stopping", code)
                return 2
            res = (f"no channel page at this handle (HTTP {code})" if code == 404 else
                   f"a channel exists at this handle (HTTP {code})" if code == 200 else f"unclear (HTTP {code})")
            w.writerow({"handle": "@" + h, "status": res, "checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")})
            print(h, code, res, flush=True)
            time.sleep(random.uniform(2.0, 3.5))


if __name__ == "__main__":
    sys.exit(main())
