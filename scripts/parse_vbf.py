"""
Read the Vietnam Badminton Federation's monthly ranking PDF, as text from
`pdftotext -layout`, into events and rows.

The PDF is an Excel export: one table per event, split over pages, each page
headed "BẢNG XẾP HẠNG <EVENT>: THÁNG <m>/<yyyy>" and a column row (TT or STT,
Vận động viên, Đơn vị, Tổng điểm, Xếp hạng). A row is the running number, the
player (or "A - B" for a pair), the unit, the points ("3875,36" or
"4.700,00") and the rank (shared on a tie).
"""
from __future__ import annotations

import re
import unicodedata

EVENTS = {
    "ĐƠN NAM": "ms",
    "ĐƠN NỮ": "ws",
    "ĐÔI NAM NỮ": "xd",
    "ĐÔI NAM": "md",
    "ĐÔI NỮ": "wd",
}

HEADING = re.compile(r"BẢNG XẾP HẠNG\s+(.+?)\s*:\s*THÁNG\s*(\d{1,2})\s*/\s*(\d{4})")
# number, name, two or more spaces, unit, points, rank
POINTS = r"(\d{1,3}(?:\.\d{3})*(?:,\d+)?|\d+(?:,\d+)?)"
ROW = re.compile(r"^\s*(\d+)\s+(.+?)\s{2,}(\S.*?)\s+" + POINTS + r"\s+(\d+)\s*$")
# The same row when the name runs into its unit with no wide gap between them: the unit is split off later.
ROW_JOINED = re.compile(r"^\s*(\d+)\s+()(\S.*?)\s+" + POINTS + r"\s+(\d+)\s*$")
# A pair's names, "A - B", sometimes typed "A- B" or "A -B".
PAIR = re.compile(r"\s*-\s+|\s+-\s*")


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def points_of(text: str) -> float:
    return float(text.replace(".", "").replace(",", "."))


def parse(text: str) -> dict:
    """Events (ms, ws, md, wd, xd) with their rows, and the month "yyyy-mm"."""
    events: dict[str, list[dict]] = {}
    unread: list[str] = []
    months: list[str] = []
    current = None
    for raw in _nfc(text).splitlines():
        line = raw.replace("\f", "").rstrip()
        if not line.strip():
            continue
        heading = HEADING.search(line)
        if heading:
            name = re.sub(r"\s+", " ", heading.group(1).strip().upper())
            current = EVENTS.get(name)
            if current is None:
                raise ValueError(f"unknown event: {name}")
            events.setdefault(current, [])
            # Each page names the month; one heading can carry a typo (September 2025's men's doubles reads 06/2025), so the month most pages name wins.
            months.append(f"{heading.group(3)}-{int(heading.group(2)):02d}")
            continue
        if re.match(r"^\s*S?TT\s", line):
            continue
        row = ROW.match(line) or ROW_JOINED.match(line)
        if not row or current is None:
            unread.append(line.strip())
            continue
        name = re.sub(r"\s+", " ", row.group(2).strip())
        unit = re.sub(r"\s+", " ", row.group(3).strip())
        if not name:
            # A long name runs into its unit with one space between (pdftotext's layout): the unit is split off below, from the units other rows name.
            name, unit = unit, None
        events[current].append({"no": int(row.group(1)), "rank": int(row.group(5)), "name": name, "unit": unit, "points": points_of(row.group(4))})
    if not months:
        raise ValueError("no ranking heading found")
    month = max(set(months), key=lambda m: (months.count(m), m))
    units = sorted({r["unit"] for rows in events.values() for r in rows if r["unit"]}, key=len, reverse=True)
    for key, rows in events.items():
        for r in rows:
            if r["unit"] is None:
                unit = next((u for u in units if r["name"].endswith(" " + u)), None)
                if unit is None:
                    raise ValueError(f"{key} {r['no']}: name and unit run together: {r['name']}")
                r["name"], r["unit"] = r["name"][: -len(unit)].strip(), unit
            name = r.pop("name")
            r["players"] = [p.strip() for p in PAIR.split(name)] if key in ("md", "wd", "xd") else [name]
    for key, rows in events.items():
        numbers = [r["no"] for r in rows]
        if numbers != list(range(1, len(rows) + 1)):
            raise ValueError(f"{key}: rows out of order or missing ({len(rows)} rows)")
        if any(len(r["players"]) != (1 if key in ("ms", "ws") else 2) for r in rows):
            raise ValueError(f"{key}: a row without the right number of players")
    return {"month": month, "events": events, "unread": unread}
