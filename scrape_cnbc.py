#!/usr/bin/env python3
"""Scrape CNBC Indonesia /tech (Jan 2026 - Nov 2026) per RENCANA_UAS_6_SUMBER.md.

Phase 1 (index):   /tech/indeks/12?date=YYYY/MM/DD&tipe=artikel&page=N  -> data/cnbc_work/urls.csv
Phase 2 (article): fetch every URL, extract body                         -> data/cnbc_work/raw.jsonl
Phase 3 (build):   dedup + length filter                                 -> data/cnbc.csv, data/cnbc_rejected.csv,
                                                                            data/scrape_log.csv (appended)

Both crawl phases are resumable: re-running skips days/URLs already done.
Rate limit: >= 1 s between requests; aborts after repeated 403/429.

Usage:
  python scrape_cnbc.py                       # all phases, 2026-01-01 .. 2026-11-30 (capped at today)
  python scrape_cnbc.py --start 2026-02-01    # plan's window
  python scrape_cnbc.py --phase build         # only rebuild CSV from raw.jsonl
"""
import argparse
import csv
import json
import re
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE = "https://www.cnbcindonesia.com"
INDEX = BASE + "/tech/indeks/12"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
MIN_CHARS = 600
MIN_INTERVAL = 1.0
MAX_BLOCKS = 5  # consecutive 403/429 before abort

DATA = Path("data")
WORK = DATA / "cnbc_work"
URLS_CSV = WORK / "urls.csv"
DAYS_DONE = WORK / "days_done.txt"
RAW = WORK / "raw.jsonl"
OUT = DATA / "cnbc.csv"
REJECTED = DATA / "cnbc_rejected.csv"
LOG = DATA / "scrape_log.csv"

LINK_RE = re.compile(r'href="(https://www\.cnbcindonesia\.com/tech/(\d{14})-\d+-(\d+)/[^"#?]+)"')

sess = requests.Session()
sess.headers.update({"User-Agent": UA, "Accept-Language": "id,en;q=0.8"})
_last = 0.0
_blocks = 0


class Blocked(Exception):
    pass


NOT_FOUND = object()  # distinguishes a real 404 (e.g. page past the end) from a transient failure


def get(url, params=None):
    """Rate-limited GET with retries. Returns Response, NOT_FOUND (404) or None (persistent failure)."""
    global _last, _blocks
    for attempt in range(4):
        wait = MIN_INTERVAL - (time.time() - _last)
        if wait > 0:
            time.sleep(wait)
        _last = time.time()
        try:
            r = sess.get(url, params=params, timeout=30)
        except requests.RequestException as e:
            print(f"  ! {type(e).__name__} {url} (try {attempt + 1})", file=sys.stderr)
            time.sleep(2 ** attempt * 3)
            continue
        if r.status_code in (403, 429):
            _blocks += 1
            if _blocks >= MAX_BLOCKS:
                raise Blocked(f"{r.status_code} x{_blocks}")
            time.sleep(30 * _blocks)
            continue
        _blocks = 0
        if r.status_code == 200:
            return r
        if r.status_code == 404:
            return NOT_FOUND
        time.sleep(2 ** attempt * 3)
    return None


# ---------------------------------------------------------------- phase 1
def day_urls(d: date):
    """All tech article URLs published on day d. Returns (urls, ok)."""
    found = {}
    page = 1
    while True:
        params = {"date": d.strftime("%Y/%m/%d"), "tipe": "artikel"}
        if page > 1:
            params["page"] = page
        r = get(INDEX, params)
        if r is NOT_FOUND and page > 1:
            break
        if r is None or r is NOT_FOUND:
            return list(found), False
        new = 0
        for url, ts, _aid in LINK_RE.findall(r.text):
            if url not in found:
                found[url] = ts
                new += 1
        if new == 0:
            break
        page += 1
        if page > 60:  # safety
            break
    return list(found), True


def phase_index(start: date, end: date):
    WORK.mkdir(parents=True, exist_ok=True)
    done = set(DAYS_DONE.read_text().split()) if DAYS_DONE.exists() else set()
    new_file = not URLS_CSV.exists()
    d, total = start, 0
    with open(URLS_CSV, "a", newline="", encoding="utf-8") as fu, open(DAYS_DONE, "a") as fd:
        w = csv.writer(fu)
        if new_file:
            w.writerow(["day", "link"])
        while d <= end:
            key = d.isoformat()
            if key not in done:
                urls, ok = day_urls(d)
                if ok:
                    for u in urls:
                        w.writerow([key, u])
                    fu.flush()
                    fd.write(key + "\n")
                    fd.flush()
                    total += len(urls)
                    print(f"[index] {key}: {len(urls)} urls", flush=True)
                else:
                    print(f"[index] {key}: FAILED (will retry on re-run)", flush=True)
            d += timedelta(days=1)
    print(f"[index] done, +{total} urls")


# ---------------------------------------------------------------- phase 2
def parse_article(html: str):
    s = BeautifulSoup(html, "html.parser")
    title = None
    m = s.find("meta", property="og:title")
    if m and m.get("content"):
        title = m["content"].strip()
    if not title:
        h1 = s.find("h1")
        title = h1.get_text(" ", strip=True) if h1 else ""
    kanal = s.find("meta", attrs={"name": "dtk:namakanal"})
    kanal = kanal["content"].strip() if kanal and kanal.get("content") else ""

    body = s.select_one("div.detail-text div.detail-text") or s.select_one("div.detail-text")
    paras = []
    if body:
        for t in body(["script", "style", "figure", "table", "iframe", "noscript"]):
            t.decompose()
        for p in body.find_all("p"):
            txt = re.sub(r"\s+", " ", p.get_text(" ", strip=True)).strip()
            if not txt or re.match(r"^(baca juga|simak juga|pilihan redaksi|\(.{1,40}\)$)", txt, re.I):
                continue
            paras.append(txt)
    return title, kanal, "\n".join(paras)


def phase_article():
    if not URLS_CSV.exists():
        sys.exit("run index phase first")
    have = set()
    if RAW.exists():
        with open(RAW, encoding="utf-8") as f:
            for line in f:
                have.add(json.loads(line)["link"])
    with open(URLS_CSV, newline="", encoding="utf-8") as f:
        todo = [r["link"] for r in csv.DictReader(f)]
    todo = [u for u in dict.fromkeys(todo) if u not in have]
    print(f"[article] {len(todo)} to fetch ({len(have)} cached)")
    with open(RAW, "a", encoding="utf-8") as out:
        for i, url in enumerate(todo, 1):
            r = get(url)
            rec = {"link": url, "ok": False}
            if r is None:
                continue  # transient failure: leave uncached so a re-run retries it
            if r is not NOT_FOUND:
                title, kanal, text = parse_article(r.text)
                rec.update(ok=True, title=title, kanal=kanal, text=text)
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out.flush()
            if i % 50 == 0:
                print(f"[article] {i}/{len(todo)}", flush=True)


# ---------------------------------------------------------------- phase 3
def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def url_date(url):
    ts = re.search(r"/tech/(\d{14})-", url).group(1)
    return datetime.strptime(ts[:8], "%Y%m%d").date().isoformat()


def phase_build(start: date, end: date):
    raw = [json.loads(l) for l in open(RAW, encoding="utf-8")]
    seen_id, seen_title = set(), set()
    kept, rejected = [], []
    funnel = {"tried": len(raw), "failed": 0, "outside_window": 0, "not_tech": 0,
              "dup_id": 0, "dup_title": 0, "too_short": 0}
    for r in raw:
        link = r["link"]
        if not r["ok"]:
            funnel["failed"] += 1
            rejected.append((link, "fetch_failed"))
            continue
        d = url_date(link)
        if not (start.isoformat() <= d <= end.isoformat()):
            funnel["outside_window"] += 1
            rejected.append((link, "outside_window"))
            continue
        if r["kanal"].lower() != "tech":
            funnel["not_tech"] += 1
            rejected.append((link, f"kanal={r['kanal']}"))
            continue
        aid = re.search(r"/tech/\d{14}-\d+-(\d+)/", link).group(1)
        if aid in seen_id:
            funnel["dup_id"] += 1
            rejected.append((link, "dup_id"))
            continue
        nt = norm_title(r["title"])
        if nt in seen_title:
            funnel["dup_title"] += 1
            rejected.append((link, "dup_title"))
            continue
        if len(r["text"]) < MIN_CHARS:
            funnel["too_short"] += 1
            rejected.append((link, f"too_short({len(r['text'])})"))
            continue
        seen_id.add(aid)
        seen_title.add(nt)
        kept.append((d, link, r["title"], r["text"], "cnbc"))

    kept.sort()
    DATA.mkdir(exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "link", "title", "text", "source"])
        w.writerows(kept)
    with open(REJECTED, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["link", "reason"])
        w.writerows(rejected)

    new_log = not LOG.exists()
    with open(LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_log:
            w.writerow(["source", "scrape_date", "first_article_date", "last_article_date",
                        "urls_tried", "docs_final", "failed"])
        w.writerow(["cnbc", date.today().isoformat(),
                    kept[0][0] if kept else "", kept[-1][0] if kept else "",
                    funnel["tried"], len(kept), funnel["failed"]])
    print("[build] funnel:", funnel)
    print(f"[build] {len(kept)} docs -> {OUT}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2026-01-01")
    ap.add_argument("--end", default="2026-11-30")
    ap.add_argument("--phase", choices=["all", "index", "article", "build"], default="all")
    a = ap.parse_args()
    start = date.fromisoformat(a.start)
    end = min(date.fromisoformat(a.end), date.today())
    try:
        if a.phase in ("all", "index"):
            phase_index(start, end)
        if a.phase in ("all", "article"):
            phase_article()
        if a.phase in ("all", "build"):
            phase_build(start, end)
    except Blocked as e:
        sys.exit(f"Blocked by server ({e}); stopping. Re-run later to resume.")


if __name__ == "__main__":
    main()
