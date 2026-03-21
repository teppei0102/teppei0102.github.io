#!/usr/bin/env python3
"""
Fetch abstracts from Semantic Scholar Graph API (open, no key required for moderate use).
Only rows with an empty Abstract column are filled; existing values are left unchanged.
Rate-limit: sleep between requests. Run: python fetch_abstracts_s2.py
"""
from __future__ import annotations

import csv
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "AcademicPagesBot/1.0 (publications sync; +https://teppei0102.github.io)"
BASE = "https://api.semanticscholar.org/graph/v1"
SLEEP_SEC = 3.0


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower().strip())


def similarity(a: str, b: str) -> float:
    """Cheap token overlap score 0..1."""
    ta, tb = set(norm(a).split()), set(norm(b).split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / max(len(ta), len(tb))


def search_paper(title: str, year: str) -> dict | None:
    q = f'{title} {year}'.strip()
    url = f"{BASE}/paper/search?{urllib.parse.urlencode({'query': q, 'limit': 5, 'fields': 'title,abstract,year,authors'})}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    hits = data.get("data") or []
    if not hits:
        return None
    best = None
    best_score = 0.0
    y = year.strip() if year else ""
    for h in hits:
        t = h.get("title") or ""
        hy = str(h.get("year") or "")
        sc = similarity(title, t)
        if y and hy and hy != y:
            sc *= 0.5
        if sc > best_score:
            best_score = sc
            best = h
    if best_score < 0.25 and hits:
        best = hits[0]
    return best


def main() -> None:
    root = Path(__file__).resolve().parent
    csv_path = root / "publications.csv"
    rows: list[list[str]] = []
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    header = rows[0]
    try:
        i_abs = header.index("Abstract")
        i_title = header.index("Title")
        i_year = header.index("Year")
    except ValueError as e:
        raise SystemExit(f"Missing column: {e}")

    for idx in range(1, len(rows)):
        row = rows[idx]
        while len(row) <= i_abs:
            row.append("")
        title = row[i_title].strip()
        year = row[i_year].strip()
        if not title:
            continue
        if row[i_abs].strip():
            print(f"[{idx}/{len(rows)-1}] {title[:60]}... -> skip (Abstract already set)")
            continue
        print(f"[{idx}/{len(rows)-1}] {title[:60]}...")
        try:
            paper = search_paper(title, year)
            time.sleep(SLEEP_SEC)
            if not paper:
                print("  -> no hit")
                continue
            ab = (paper.get("abstract") or "").strip()
            if not ab:
                print("  -> no abstract in S2")
                continue
            row[i_abs] = ab
            print(f"  -> OK ({len(ab)} chars), match: {(paper.get('title') or '')[:50]}...")
        except Exception as e:
            print(f"  -> ERROR: {e}")
            time.sleep(SLEEP_SEC)

    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    print("Wrote", csv_path)


if __name__ == "__main__":
    main()
