"""
Read the Vietnam Badminton Federation's tournament calendar from its news
page (caulongvietnam.vn/TinTuc.aspx): three lists, international events,
national elite events and grassroots events, each item a date range
("24/03/2026- 29/03/2026"), a title and a link to the event's page.
"""
from __future__ import annotations

import html
import re
import unicodedata

KINDS = {
    "sự kiện quốc tế": "international",
    "sự kiện thành tích cao": "national",
    "sư kiện phong trào": "grassroots",  # the site's own spelling
    "sự kiện phong trào": "grassroots",
}

DATE = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", text))).strip()


def _iso(match: re.Match) -> str:
    d, m, y = (int(x) for x in match.groups())
    return f"{y:04d}-{m:02d}-{d:02d}"


def _title(text: str) -> str:
    """The title with its quotes tidied: no space inside them, a missing closing one added."""
    text = text.replace("\u201c", '"').replace("\u201d", '"').strip()
    if text.count('"') % 2:
        text += '"'
    return re.sub(r'"\s*([^"]*?)\s*"', r'"\1"', text)


def parse_events(page: str) -> list[dict]:
    """Every event in the three lists, newest start first, each once."""
    page = unicodedata.normalize("NFC", page)
    heads = [(m.start(), _clean(m.group(1)).lower()) for m in re.finditer(r'class="lbl">([^<]+)<', page)]
    events: dict[int, dict] = {}
    for (start, name), (end, _) in zip(heads, heads[1:] + [(len(page), "")]):
        kind = KINDS.get(name)
        if not kind:
            continue
        for item in re.findall(r"<li>(.*?)</li>", page[start:end], re.S):
            link = re.search(r'href="(SuKienChiTiet\.aspx\?ContentID=(\d+))"[^>]*>(.*?)</a>', item, re.S)
            dates = list(DATE.finditer(_clean(item)))
            if not link or not dates:
                continue
            content_id = int(link.group(2))
            title = _title(_clean(link.group(3)))
            if not title or content_id in events:
                continue
            events[content_id] = {
                "id": content_id,
                "title": title,
                "kind": kind,
                "start": _iso(dates[0]),
                "end": _iso(dates[1] if len(dates) > 1 else dates[0]),
                "page": "http://www.caulongvietnam.vn/" + html.unescape(link.group(1)),
            }
    return sorted(events.values(), key=lambda e: (e["start"], e["id"]), reverse=True)
