"""
Fetch the Vietnam Badminton Federation's tournament calendar and write it to
data/vn/badminton/events.json, only when an event was added or changed.
An empty or unreadable calendar stops the run instead of publishing nothing.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fetch_vn_badminton import BASE, OUT, SOURCE, get  # noqa: E402
from parse_vbf_events import parse_events  # noqa: E402

PAGE = BASE + "TinTuc.aspx"


def main() -> int:
    events = parse_events(get(PAGE).decode("utf-8", "replace"))
    if len(events) < 10:
        print(f"only {len(events)} events read; the page may have changed", file=sys.stderr)
        return 1
    path = OUT / "events.json"
    if path.exists() and json.loads(path.read_text("utf-8")).get("events") == events:
        print(f"unchanged: {len(events)} events")
        return 0
    doc = {
        "v": 1,
        "country": "VN",
        "sport": "badminton",
        "source": {"name": SOURCE, "page": PAGE},
        "fetchedAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "events": events,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"wrote {len(events)} events, newest {events[0]['start']}: {events[0]['title']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
