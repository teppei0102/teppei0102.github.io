#!/usr/bin/env python3
"""
Fetch abstracts from OpenAlex (https://openalex.org/) — no API key, polite use.
Reconstructs abstract from abstract_inverted_index.
Run from markdown_generator: python fetch_abstracts_openalex.py
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "Mozilla/5.0 (compatible; teppei0102.github.io; mailto:minoda@tsinghua.edu.cn)"
OPENALEX = "https://api.openalex.org/works"
SLEEP_SEC = 0.35


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower().strip())


def similarity(a: str, b: str) -> float:
    ta, tb = set(norm(a).split()), set(norm(b).split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / max(len(ta), len(tb))


def abstract_from_work(work: dict) -> str | None:
    inv = work.get("abstract_inverted_index")
    if not inv:
        return None
    pairs: list[tuple[int, str]] = []
    for word, indices in inv.items():
        for i in indices:
            pairs.append((i, word))
    pairs.sort(key=lambda x: x[0])
    return " ".join(w for _, w in pairs)


def search_work(title: str, year: str) -> dict | None:
    # Shorten search string — OpenAlex full-text search
    q = title.strip()[:200]
    params: dict[str, str | int] = {
        "search": q,
        "per-page": 10,
        "filter": f"publication_year:{year}",
    }
    url = OPENALEX + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = json.load(r)
    results = data.get("results") or []
    if not results:
        # retry without year filter
        params.pop("filter", None)
        url = OPENALEX + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=90) as r:
            data = json.load(r)
        results = data.get("results") or []
    if not results:
        return None
    best, best_sc = None, 0.0
    for w in results:
        t = w.get("title") or ""
        sc = similarity(title, t)
        if sc > best_sc:
            best_sc = sc
            best = w
    if best_sc < 0.2:
        best = results[0]
    return best


def clean_abstract(text: str) -> str:
    # Light cleanup of LaTeX artifacts from OA inverted index
    t = text
    t = re.sub(r"\$\s*", "", t)
    t = re.sub(r"\\ensuremath\{[^}]*\}", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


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
        print(e, file=sys.stderr)
        sys.exit(1)

    for idx in range(1, len(rows)):
        row = rows[idx]
        while len(row) <= i_abs:
            row.append("")
        title = row[i_title].strip()
        year = row[i_year].strip()
        if not title or not year:
            continue
        msg = f"[{idx}/{len(rows)-1}] {title[:55]}..."
        try:
            print(msg.encode("ascii", "replace").decode("ascii"))
        except Exception:
            print(msg)
        try:
            work = search_work(title, year)
            time.sleep(SLEEP_SEC)
            if not work:
                print("  -> no OpenAlex hit")
                continue
            ab = abstract_from_work(work)
            if not ab:
                print("  -> no abstract in OpenAlex record")
                continue
            ab = clean_abstract(ab)
            row[i_abs] = ab
            print(f"  -> OK ({len(ab)} chars) :: {(work.get('title') or '')[:50]}...")
        except Exception as e:
            print(f"  -> ERROR: {e}")
            time.sleep(SLEEP_SEC)

    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    print("Wrote", csv_path)


if __name__ == "__main__":
    main()
