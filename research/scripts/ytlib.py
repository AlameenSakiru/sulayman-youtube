"""Shared helpers: polite fetching of public YouTube pages and parsing of the
ytInitialData block embedded in them. No API key, no login, no internal API calls."""
import gzip
import json
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")


class BotCheck(Exception):
    """Raised when YouTube shows a bot check / rate limit. We stop, never bypass."""


def fetch(url, pause=(2.0, 3.5)):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip"})
    try:
        resp = urllib.request.urlopen(req, timeout=45)
    except urllib.error.HTTPError as e:
        if e.code in (429, 403):
            raise BotCheck(f"HTTP {e.code} for {url}")
        time.sleep(random.uniform(*pause))
        return None, e.code
    final = resp.geturl()
    raw = resp.read()
    if resp.headers.get("Content-Encoding") == "gzip":
        raw = gzip.decompress(raw)
    html = raw.decode("utf-8", "replace")
    time.sleep(random.uniform(*pause))
    if "google.com/sorry" in final or "/sorry/index" in html[:5000]:
        raise BotCheck(f"sorry page for {url}")
    return html, 200


def initial_data(html):
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
    if not m:
        return None
    return json.loads(m.group(1))


def walk(o, key, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key:
                out.append(v)
            walk(v, key, out)
    elif isinstance(o, list):
        for v in o:
            walk(v, key, out)
    return out


def text_of(node):
    if not node:
        return ""
    if "simpleText" in node:
        return node["simpleText"]
    if "runs" in node:
        return "".join(r.get("text", "") for r in node["runs"])
    return node.get("content", "")


def parse_count(s):
    """'1,234 views' -> 1234 ; '31K' -> 31000 ; '1.2M subscribers' -> 1200000."""
    if not s:
        return None
    s = s.strip()
    if s.lower().startswith("no views"):
        return 0
    m = re.match(r"([\d.,]+)\s*([KMB])?", s, re.I)
    if not m:
        return None
    num = m.group(1).replace(",", "")
    try:
        v = float(num)
    except ValueError:
        return None
    mult = {"K": 1e3, "M": 1e6, "B": 1e9}.get((m.group(2) or "").upper(), 1)
    return int(round(v * mult))


def parse_length(s):
    """'1:02:03' -> seconds."""
    if not s or ":" not in s:
        return None
    try:
        parts = [int(p) for p in s.split(":")]
    except ValueError:
        return None
    sec = 0
    for p in parts:
        sec = sec * 60 + p
    return sec


_UNIT_DAYS = {
    "second": 0, "sec": 0, "minute": 0, "min": 0, "hour": 0, "h": 0, "hr": 0,
    "day": 1, "d": 1, "week": 7, "w": 7, "wk": 7, "month": 30.44, "mo": 30.44,
    "year": 365.25, "y": 365.25, "yr": 365.25,
}


def parse_age_days(s):
    """'3 weeks ago' / '3w ago' / 'Streamed 2mo ago' -> approximate days (midpoint
    of the bucket YouTube rounds down into). Returns (days_floor, days_mid)."""
    if not s:
        return None, None
    m = re.search(r"(\d+)\s*([a-zA-Z]+)\s+ago", s)
    if not m:
        return None, None
    n = int(m.group(1))
    unit = m.group(2).lower().rstrip("s") if len(m.group(2)) > 2 else m.group(2).lower()
    if unit not in _UNIT_DAYS:
        unit = unit.rstrip("s")
    if unit not in _UNIT_DAYS:
        return None, None
    per = _UNIT_DAYS[unit]
    if per == 0:
        return 0.0, 0.5
    floor = n * per
    # YouTube floors: "2 weeks ago" covers 14-20.99 days -> midpoint adds half a unit
    mid = floor + per / 2.0
    return round(floor, 1), round(mid, 1)
