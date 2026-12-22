"""
Read older Vietnam rankings into data/vn/badminton/, oldest first, then set
every month against the one before it (latest.json follows the newest).

    python3 scripts/backfill_vn_badminton.py MONTH=URL ...

MONTH is the month the federation's list names the table by (yyyy-mm): one
table's own pages can name another (July 2026's reads June), so the list wins.
A month already kept is read again only from its URL when given.
"""
from __future__ import annotations

import hashlib
import sys
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fetch_vn_badminton import LIST, OUT, SOURCE, get, month_files, pdf_text, read_month, write_month  # noqa: E402
from parse_vbf import parse  # noqa: E402


def main(args: list[str]) -> int:
    for arg in sorted(args):
        month, url = arg.split("=", 1)
        pdf = get(url)
        parsed = parse(pdf_text(pdf))
        if parsed["unread"]:
            print(f"{month}: lines the parser could not read:", *parsed["unread"][:20], sep="\n  ", file=sys.stderr)
            return 1
        year, mm = month.split("-")
        doc = {
            "v": 1,
            "country": "VN",
            "sport": "badminton",
            "month": month,
            "title": f"Bảng xếp hạng đến tháng {int(mm)} năm {year}",
            "source": {"name": SOURCE, "page": LIST, "pdf": urllib.parse.quote(url, safe=":/?=&%"), "sha256": hashlib.sha256(pdf).hexdigest()},
            "fetchedAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "events": parsed["events"],
        }
        write_month(doc)
        print(f"wrote {month}: " + ", ".join(f"{k} {len(v)}" for k, v in parsed["events"].items()))
    # Every month again, oldest first, so each is set against the one now kept before it.
    for month in month_files():
        write_month(read_month(month))
    print("months kept:", ", ".join(month_files()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
