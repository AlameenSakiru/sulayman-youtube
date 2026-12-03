"""Step 2b. For a random sample of the channels found in search, read two public
pages per channel: /videos (subscribers, latest up-to-30 long-form videos with views,
upload age and length) and /about (join date, total channel views, country, exact
video count).

Usage: 02_channels.py [per_niche=30] [per_baseline_niche=15] [only_niches=a,b,c]
Resumable (channels already in data/channels.csv are skipped). Stops on a bot check."""
import csv
import datetime
import os
import random
import re
import statistics
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from ytlib import BotCheck, fetch, initial_data, parse_age_days, parse_count, parse_length, walk

DATA = os.environ.get("YT_DATA_DIR") or os.path.join(os.path.dirname(__file__), "..", "data")
CH = os.path.join(DATA, "channels.csv")
VID = os.path.join(DATA, "channel_videos.csv")
BASELINE = {"true_crime", "finance", "ai_tools", "disasters"}  # user asked to avoid these
CH_COLS = ["channel_id", "name", "url", "handle", "niche", "found_by_keywords", "search_hits",
           "subscribers", "subscribers_text", "total_videos", "total_videos_text",
           "joined_date", "days_since_joined", "total_views", "country",
           "n_listed", "n_listed_8min", "oldest_listed_age_days", "oldest_listed_age_text",
           "age_is_lower_bound", "sum_views_listed", "median_views_listed",
           "max_views_listed", "description", "fetched_at"]
VID_COLS = ["channel_id", "idx", "video_id", "title", "views", "views_text", "age_text",
            "age_days_floor", "age_days_mid", "length_text", "length_sec"]


def pick_channels(per_niche, per_base, only):
    rows = list(csv.DictReader(open(os.path.join(DATA, "search_results.csv"))))
    niche_count = defaultdict(Counter)
    kws = defaultdict(set)
    names = {}
    for r in rows:
        cid = r["channel_id"]
        if not cid.startswith("UC"):
            continue
        niche_count[cid][r["niche"]] += 1
        kws[cid].add(r["keyword"])
        names[cid] = r["channel_name"]
    by_niche = defaultdict(list)
    for cid, c in niche_count.items():
        niche = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        by_niche[niche].append(cid)
    rng = random.Random(20261203)
    chosen = []
    for niche in sorted(by_niche):
        ids = sorted(by_niche[niche])
        rng.shuffle(ids)   # shuffle before filtering so a later, deeper run extends the same random order
        if only and niche not in only:
            continue
        k = per_base if niche in BASELINE else per_niche
        for cid in ids[:k]:
            chosen.append((cid, niche, sorted(kws[cid]), sum(niche_count[cid].values())))
    return chosen


def parse_channel(html):
    d = initial_data(html)
    if d is None:
        return None
    meta = (walk(d, "channelMetadataRenderer", []) or [{}])[0]
    out = {"name": meta.get("title", ""), "handle": meta.get("vanityChannelUrl", ""),
           "description": (meta.get("description") or "").replace("\n", " ")[:300]}
    subs_text = vids_text = ""
    hdr = walk(d, "pageHeaderViewModel", [])
    if hdr:
        for part in walk(hdr[0], "metadataParts", []):
            for p in part:
                c = ((p.get("text") or {}).get("content") or "")
                if "subscriber" in c:
                    subs_text = c
                elif "video" in c:
                    vids_text = c
    out["subscribers_text"] = subs_text
    out["subscribers"] = parse_count(subs_text)
    out["total_videos_text"] = vids_text
    out["total_videos"] = parse_count(vids_text)
    selected = [t.get("title") for t in walk(d, "tabRenderer", []) if t.get("selected")]
    videos = []
    if "Videos" in selected:
        for lk in walk(d, "lockupViewModel", []):
            if lk.get("contentType") != "LOCKUP_CONTENT_TYPE_VIDEO":
                continue
            md = (lk.get("metadata") or {}).get("lockupMetadataViewModel") or {}
            title = (md.get("title") or {}).get("content", "")
            views_text = age_text = ""
            for parts in walk(md, "metadataParts", []):
                for p in parts:
                    c = ((p.get("text") or {}).get("content") or "")
                    lab = p.get("accessibilityLabel") or ""
                    if "ago" in c:
                        age_text = c
                    elif "view" in lab or "view" in c or (p.get("leadingIcon") or {}).get("name") == "PLAY_ARROW_OUTLINED":
                        views_text = c
            length_text = ""
            for b in walk(lk.get("contentImage") or {}, "thumbnailBadgeViewModel", []):
                if ":" in (b.get("text") or ""):
                    length_text = b["text"]
            fl, mid = parse_age_days(age_text)
            videos.append({"video_id": lk.get("contentId"), "title": title,
                           "views": parse_count(views_text), "views_text": views_text,
                           "age_text": age_text, "age_days_floor": fl, "age_days_mid": mid,
                           "length_text": length_text, "length_sec": parse_length(length_text)})
    out["videos"] = videos[:30]
    return out


MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def parse_about(html):
    """Join date, total views, country and exact video count from the public /about page."""
    out = {"joined_date": "", "days_since_joined": "", "total_views": "", "country": "",
           "video_count_exact": None}
    d = initial_data(html)
    if d is None:
        return None
    a = walk(d, "aboutChannelViewModel", [])
    if not a:
        return out
    a = a[0]
    j = a.get("joinedDateText")
    j = j.get("content", "") if isinstance(j, dict) else (j or "")
    m = re.search(r"Joined ([A-Z][a-z]{2}) (\d+), (\d{4})", j)
    if m:
        dt = datetime.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))
        out["joined_date"] = dt.isoformat()
        out["days_since_joined"] = (datetime.datetime.now(datetime.timezone.utc).date() - dt).days
    tv = parse_count(a.get("viewCountText") or "")
    out["total_views"] = "" if tv is None else tv
    out["country"] = a.get("country") or ""
    out["video_count_exact"] = parse_count(a.get("videoCountText") or "")
    out["subscribers_text"] = a.get("subscriberCountText") or ""
    return out


def read_page(url, parser):
    """Fetch + parse one public page. An occasional response arrives without the
    data block; wait 45 s and re-read once. Explicit bot-check pages raise BotCheck."""
    for attempt in (1, 2):
        html, code = fetch(url, pause=(1.8, 3.0))
        if html is None:
            if code == 404:
                return "gone"
        else:
            parsed = parser(html)
            if parsed is not None:
                return parsed
            if re.search(r"unusual traffic|recaptcha/api|not a robot", html, re.I):
                raise BotCheck("bot-check page for " + url)
        if attempt == 1:
            print("empty response, waiting 30s then one re-read:", url, flush=True)
            time.sleep(30)
    return None


def main():
    per_niche = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    per_base = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    chosen = pick_channels(per_niche, per_base, only)
    done = set()
    if os.path.exists(CH):
        done = {r["channel_id"] for r in csv.DictReader(open(CH))}
    new_ch, new_vid = not os.path.exists(CH), not os.path.exists(VID)
    fch, fvid = open(CH, "a", newline=""), open(VID, "a", newline="")
    wch, wvid = csv.DictWriter(fch, CH_COLS), csv.DictWriter(fvid, VID_COLS)
    if new_ch:
        wch.writeheader()
    if new_vid:
        wvid.writeheader()
    todo = [c for c in chosen if c[0] not in done]
    print(f"chosen {len(chosen)}, already done {len(chosen) - len(todo)}, to fetch {len(todo)}", flush=True)
    for i, (cid, niche, kws, hits) in enumerate(todo, 1):
        try:
            ch = read_page(f"https://www.youtube.com/channel/{cid}/videos?hl=en&gl=US", parse_channel)
            about = read_page(f"https://www.youtube.com/channel/{cid}/about?hl=en&gl=US", parse_about)
        except BotCheck as e:
            print("BOT CHECK - stopping:", e, flush=True)
            return 2
        if ch == "gone":
            print("unavailable", cid, flush=True)
            continue
        if ch is None or about is None:
            print("no page data twice in a row - stopping to be safe", cid, flush=True)
            return 2
        if about == "gone":
            about = {}
        if about.get("video_count_exact") is not None:
            ch["total_videos"] = about["video_count_exact"]
        if ch["subscribers"] is None and about.get("subscribers_text"):
            # some /videos responses arrive without the header line; /about carries the same count
            ch["subscribers_text"] = about["subscribers_text"]
            ch["subscribers"] = parse_count(about["subscribers_text"])
        vids = ch.pop("videos")
        views = [v["views"] for v in vids if v["views"] is not None]
        ages = [(v["age_days_mid"], v["age_text"]) for v in vids if v["age_days_mid"] is not None]
        oldest = max(ages) if ages else (None, "")
        tv = ch["total_videos"]
        wch.writerow({
            "channel_id": cid, "name": ch["name"],
            "url": f"https://www.youtube.com/channel/{cid}", "handle": ch["handle"],
            "niche": niche, "found_by_keywords": " | ".join(kws), "search_hits": hits,
            "subscribers": ch["subscribers"], "subscribers_text": ch["subscribers_text"],
            "total_videos": tv, "total_videos_text": ch["total_videos_text"],
            "joined_date": about.get("joined_date", ""),
            "days_since_joined": about.get("days_since_joined", ""),
            "total_views": about.get("total_views", ""), "country": about.get("country", ""),
            "n_listed": len(vids),
            "n_listed_8min": sum(1 for v in vids if (v["length_sec"] or 0) >= 480),
            "oldest_listed_age_days": oldest[0], "oldest_listed_age_text": oldest[1],
            # if the page lists fewer long videos than the channel has uploads, the
            # oldest listed video only gives a lower bound for the channel's age
            "age_is_lower_bound": int(len(vids) >= 28),
            "sum_views_listed": sum(views) if views else 0,
            "median_views_listed": statistics.median(views) if views else "",
            "max_views_listed": max(views) if views else "",
            "description": ch["description"],
            "fetched_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")})
        for idx, v in enumerate(vids, 1):
            wvid.writerow({"channel_id": cid, "idx": idx, **v})
        fch.flush()
        fvid.flush()
        if i % 10 == 0 or i == len(todo):
            print(f"{i}/{len(todo)} {niche} {ch['name']!r} subs={ch['subscribers_text']} listed={len(vids)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
