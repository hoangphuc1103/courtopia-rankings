# Courtopia rankings

Badminton rankings collected for the Courtopia app, as JSON.

## Vietnam (badminton)

From the Vietnam Badminton Federation (Liên đoàn Cầu lông Việt Nam), which posts a monthly ranking as a PDF on [caulongvietnam.vn](http://www.caulongvietnam.vn/XepHangVDV.aspx). A GitHub Action checks twice a week; when a new PDF is up, it reads it and writes:

- `data/vn/badminton/latest.json`: the newest ranking
- `data/vn/badminton/<yyyy-mm>.json`: each month kept
- `data/vn/badminton/index.json`: `{ "latest": "yyyy-mm", "months": [...] }`

Each ranking holds `month`, `title`, `source` (the federation's page and PDF, and the PDF's SHA-256) and `events`: `ms`, `ws`, `md`, `wd`, `xd` (men's and women's singles and doubles, mixed doubles). Each row is `{ no, rank, players, unit, points }`; tied players share a rank; a pair has two players.

If the PDF's layout changes and a line cannot be read, the run fails and nothing is published.

## Vietnam tournament calendar (badminton)

From the same federation's news page ([TinTuc.aspx](http://www.caulongvietnam.vn/TinTuc.aspx)): its international, national elite and grassroots event lists, read into `data/vn/badminton/events.json`. Each event is `{ id, title, kind, start, end, page }`: `kind` is `international`, `national` or `grassroots`, dates are `yyyy-mm-dd`, `page` is the event's page on the federation's site. Only titles, dates and links are kept; the app opens the federation's page for the rest. The file is rewritten only when an event is added or changes.

## History

Every month file is set against the month kept before it: the document names that month as `previous`, and each row carries `prev`, the rank and points the same player (or pair, in any order) had then, or `null` when they were not in that table. Players are matched by name with accents folded; two rows with the same name are told apart by unit, and when even the unit is the same, `prev` is `{"unclear": [...]}` listing both, with no rank of its own. Older tables are read with:

```
python3 scripts/backfill_vn_badminton.py 2026-08=<pdf url> ...
```

The month is the one the federation's list names the table by. Kept so far: August 2024, June, September and October 2025, May, July, August and October 2026. Three months were published only as Excel files (July and December 2024, April 2025) and are not read yet.

## Credit

The federation's site asks that information taken from it be credited "Lấy từ nguồn caulongvietnam.vn". Every file here names its source as `caulongvietnam.vn (Liên đoàn Cầu lông Việt Nam)` with links to the federation's page and the original PDF; show that credit wherever the data is shown.

## World

Not collected here. The app opens BWF's own ranking pages.

## Source and use

The rankings belong to the Vietnam Badminton Federation; anything that shows them names it as the source. The code here is MIT licensed.

## Run it

```bash
python3 -m unittest discover -s tests
python3 scripts/fetch_vn_badminton.py   # needs pdftotext (poppler)
python3 scripts/fetch_vn_events.py
```
