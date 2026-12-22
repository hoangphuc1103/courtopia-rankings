import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from parse_vbf_events import parse_events  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "vbf-tintuc-2026-12.html"


class ParseVbfEvents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = parse_events(FIXTURE.read_text("utf-8"))

    def test_three_lists(self):
        kinds = {e["kind"] for e in self.events}
        self.assertEqual(kinds, {"international", "national", "grassroots"})
        self.assertEqual(len(self.events), 152)

    def test_an_event(self):
        first = self.events[0]
        self.assertEqual(first["title"], "Đại hội Thể thao toàn quốc lần thứ X năm 2026 - Môn Cầu lông")
        self.assertEqual((first["start"], first["end"], first["kind"]), ("2026-11-15", "2026-11-25", "national"))
        self.assertTrue(first["page"].startswith("http://www.caulongvietnam.vn/SuKienChiTiet.aspx?ContentID="))

    def test_newest_first_and_each_once(self):
        starts = [e["start"] for e in self.events]
        self.assertEqual(starts, sorted(starts, reverse=True))
        ids = [e["id"] for e in self.events]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(e["end"] >= e["start"] for e in self.events))

    def test_quotes_tidied(self):
        titles = {e["id"]: e["title"] for e in self.events}
        self.assertEqual(titles[24799], 'Giải quốc tế "Ciputra Hanoi - Yonex Sunrise Vietnam International Challenge 2026"')
        self.assertEqual(titles[16749], 'Giải Cầu lông quốc tế "Felet Vietnam International Series 2023"')
        self.assertEqual(titles[16722], 'Giải Cầu lông quốc tế "Ciputra Hanoi - Yonex Sunrise Vietnam International Challenge 2023"')


if __name__ == "__main__":
    unittest.main()
