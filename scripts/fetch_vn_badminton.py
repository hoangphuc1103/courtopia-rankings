"""
Fetch the newest Vietnam badminton ranking from the federation's site and
write it as JSON for the app.

caulongvietnam.vn/XepHangVDV.aspx lists the rankings, newest first; each
links a page holding the PDF. When that PDF is the one already kept (same
SHA-256), nothing is written. Otherwise the PDF is read (pdftotext -layout),
parsed, and written to data/vn/badminton/<yyyy-mm>.json and latest.json, and
index.json lists the months kept. Any line the parser cannot read stops the
run, so a changed layout never publishes a broken table.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from history import attach_previous  # noqa: E402
from parse_vbf import parse  # noqa: E402

BASE = "http://www.caulongvietnam.vn/"
LIST = BASE + "XepHangVDV.aspx"
OUT = Path(__file__).resolve().parent.parent / "data" / "vn" / "badminton"
# The federation asks that information taken from its site be credited "Lấy từ nguồn caulongvietnam.vn".
SOURCE = "caulongvietnam.vn (Liên đoàn Cầu lông Việt Nam)"
HEADERS = {"User-Agent": "courtopia-rankings/1.0 (+https://courtopia.app)"}


def get(url: str) -> bytes:
    request = urllib.request.Request(urllib.parse.quote(url, safe=":/?=&%"), headers=HEADERS)
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def newest() -> tuple[str, str]:
    """The newest ranking's page and its title."""
    page = get(LIST).decode("utf-8", "replace")
    start = page.find("Xếp hạng vận động viên Việt nam")
    match = re.search(r'<a[^>]*href="(VDVChiTiet\.aspx\?ContentID=\d+)"[^>]*>(.*?)</a>', page[start:] if start >= 0 else page, re.S)
    if not match:
        raise RuntimeError("no ranking link on the list page")
    title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", match.group(2)))).strip()
    return urllib.parse.urljoin(BASE, html.unescape(match.group(1))), title


def pdf_on(page_url: str) -> str:
    page = get(page_url).decode("utf-8", "replace")
    links = [html.unescape(m) for m in re.findall(r'(?:href|src)="([^"]+\.pdf)"', page, re.I)]
    if not links:
        raise RuntimeError(f"no PDF on {page_url}")
    return urllib.parse.urljoin(BASE, links[0])


def pdf_text(pdf: bytes) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "ranking.pdf"
        path.write_bytes(pdf)
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], check=True, capture_output=True).stdout.decode("utf-8")


def month_files() -> list[str]:
    """The months kept, oldest first."""
    return sorted(p.stem for p in OUT.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9].json"))


def read_month(month: str) -> dict:
    return json.loads((OUT / f"{month}.json").read_text("utf-8"))


def write_month(doc: dict) -> None:
    """The month's file, set against the month kept before it; latest.json and index.json follow the newest."""
    OUT.mkdir(parents=True, exist_ok=True)
    earlier = [m for m in month_files() if m < doc["month"]]
    attach_previous(doc, read_month(earlier[-1]) if earlier else None)
    body = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    (OUT / f"{doc['month']}.json").write_text(body, "utf-8")
    months = month_files()
    if doc["month"] == months[-1]:
        (OUT / "latest.json").write_text(body, "utf-8")
    (OUT / "index.json").write_text(json.dumps({"v": 1, "latest": months[-1], "months": months[::-1]}, indent=1) + "\n", "utf-8")


def main() -> int:
    page_url, title = newest()
    pdf_url = pdf_on(page_url)
    pdf = get(pdf_url)
    sha = hashlib.sha256(pdf).hexdigest()
    # Any month kept from this very PDF: nothing new (the newest kept may be one typed from the federation's images).
    if any(read_month(m)["source"].get("sha256") == sha for m in month_files()):
        print(f"unchanged: {title}")
        return 0
    parsed = parse(pdf_text(pdf))
    if parsed["unread"]:
        print("lines the parser could not read:", *parsed["unread"][:20], sep="\n  ", file=sys.stderr)
        return 1
    doc = {
        "v": 1,
        "country": "VN",
        "sport": "badminton",
        "month": parsed["month"],
        "title": title,
        "source": {"name": SOURCE, "page": page_url, "pdf": urllib.parse.quote(pdf_url, safe=":/?=&%"), "sha256": sha},
        "fetchedAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "events": parsed["events"],
    }
    write_month(doc)
    print(f"wrote {parsed['month']}: " + ", ".join(f"{k} {len(v)}" for k, v in parsed["events"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
