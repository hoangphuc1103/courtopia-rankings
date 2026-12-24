"""
Each table set against the one before it: every row gets `prev`, the rank and
points the same player (or pair) had in the previous table, or null when they
were not in it, and the document names that table's month as `previous`.

A player is matched by their name with accents and case folded (a pair by
both names, in any order); when two rows share a name, the unit decides.
"""
from __future__ import annotations

import unicodedata


def fold(text: str) -> str:
    text = unicodedata.normalize("NFD", text.replace("đ", "d").replace("Đ", "D"))
    return " ".join("".join(c for c in text if unicodedata.category(c) != "Mn").lower().split())


def _key(row: dict) -> tuple[str, ...]:
    return tuple(sorted(fold(p) for p in row["players"]))


def attach_previous(doc: dict, previous: dict | None) -> dict:
    """The document with `previous` and every row's `prev` set (in place, and returned)."""
    doc["previous"] = previous["month"] if previous else None
    for event, rows in doc["events"].items():
        before = (previous or {}).get("events", {}).get(event, [])
        by_name: dict[tuple[str, ...], list[dict]] = {}
        for row in before:
            by_name.setdefault(_key(row), []).append(row)
        for row in rows:
            found = by_name.get(_key(row), [])
            if len(found) > 1:
                found = [r for r in found if fold(r["unit"]) == fold(row["unit"])]
            if len(found) > 1 and previous:
                # Two players of the same name and unit before: which one this is can't be told, so neither
                # an arrow nor "new" is claimed. Readers that look for `rank` see no change at all.
                row["prev"] = {"unclear": [{"rank": r["rank"], "points": r["points"]} for r in found]}
            else:
                row["prev"] = {"rank": found[0]["rank"], "points": found[0]["points"]} if len(found) == 1 and previous else None
    return doc
