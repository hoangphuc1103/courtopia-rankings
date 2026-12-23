#!/usr/bin/env python3
"""
A month typed by hand from the federation's own images (scripts/manual/YYYY-MM.tsv),
for when the federation posts the table on its page before its PDF reaches
caulongvietnam.vn. The rows are checked (numbering, ties, falling points) and
written like a fetched month; the PDF, once it is up, replaces the file.

    python3 scripts/manual_month.py 2026-12 "https://www.facebook.com/caulongvietnamvbf"
"""
from __future__ import annotations

import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_vn_badminton import SOURCE, write_month  # noqa: E402

EVENTS = ("ms", "ws", "md", "wd", "xd")
TITLE = "Bảng xếp hạng tháng {m} năm {y}"


def read(path: Path) -> dict[str, list[dict]]:
    events: dict[str, list[dict]] = {e: [] for e in EVENTS}
    for line_no, line in enumerate(path.read_text("utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        event, no, players, unit, points, rank = line.split("\t")
        events[event].append({
            "no": int(no),
            "rank": int(rank),
            "players": [p.strip() for p in players.split(" - ")],
            "unit": unit.strip(),
            "points": float(points.replace(".", "").replace(",", ".")),
        })
    return events


def problems(events: dict[str, list[dict]]) -> list[str]:
    out = []
    for event, rows in events.items():
        size = 1 if event in ("ms", "ws") else 2
        for i, row in enumerate(rows):
            where = f"{event} {row['no']}"
            if row["no"] != i + 1:
                out.append(f"{where}: numbered out of order")
            if len(row["players"]) != size:
                out.append(f"{where}: {len(row['players'])} players")
            if i and row["points"] > rows[i - 1]["points"]:
                out.append(f"{where}: more points than the row above")
            tied = i and row["points"] == rows[i - 1]["points"]
            expected = rows[i - 1]["rank"] if tied else row["no"]
            if row["rank"] != expected:
                out.append(f"{where}: rank {row['rank']}, expected {expected}")
    return out


def main() -> int:
    month, page = sys.argv[1], sys.argv[2]
    path = Path(__file__).resolve().parent / "manual" / f"{month}.tsv"
    events = read(path)
    found = problems(events)
    if found:
        print(*found, sep="\n", file=sys.stderr)
        return 1
    y, m = month.split("-")
    doc = {
        "v": 1,
        "country": "VN",
        "sport": "badminton",
        "month": month,
        "title": TITLE.format(m=int(m), y=y),
        # The app opens `pdf` from the table's source line: here the page the images were posted on.
        "source": {"name": SOURCE, "page": page, "pdf": page, "sha256": "manual:" + hashlib.sha256(path.read_bytes()).hexdigest()},
        "fetchedAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "events": events,
    }
    write_month(doc)
    print(f"wrote {month}: " + ", ".join(f"{k} {len(v)}" for k, v in events.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
