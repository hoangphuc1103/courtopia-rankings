import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from parse_vbf import parse, points_of  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "vbf-2026-10.txt"


class ParseVbf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = parse(FIXTURE.read_text("utf-8"))

    def test_month_and_every_line(self):
        self.assertEqual(self.result["month"], "2026-10")
        self.assertEqual(self.result["unread"], [])

    def test_events_and_counts(self):
        counts = {k: len(v) for k, v in self.result["events"].items()}
        self.assertEqual(counts, {"ms": 74, "ws": 44, "md": 85, "wd": 66, "xd": 93})

    def test_singles_row(self):
        first = self.result["events"]["ms"][0]
        self.assertEqual(first, {"no": 1, "rank": 1, "players": ["Nguyễn Hải Đăng"], "unit": "TP HCM", "points": 3875.36})

    def test_pairs_and_thousands(self):
        first = self.result["events"]["md"][0]
        self.assertEqual(first["players"], ["Trần Đình Mạnh", "Nguyễn Đình Hoàng"])
        self.assertEqual(first["points"], 4700.0)

    def test_ties_share_a_rank(self):
        ranks = [r["rank"] for r in self.result["events"]["ms"][20:24]]
        self.assertEqual(ranks, [21, 21, 21, 21])

    def test_points(self):
        self.assertEqual(points_of("4.700,00"), 4700.0)
        self.assertEqual(points_of("3875,36"), 3875.36)
        self.assertEqual(points_of("60,00"), 60.0)

    def test_unknown_event_stops(self):
        with self.assertRaises(ValueError):
            parse("BẢNG XẾP HẠNG ĐÔI TRẺ: THÁNG 10/2026\n1  A  Hà Nội  10,00  1\n")


if __name__ == "__main__":
    unittest.main()


class ParseAugust2026(unittest.TestCase):
    """August 2026: one pair's long names run into their unit with a single space."""

    @classmethod
    def setUpClass(cls):
        cls.result = parse((Path(__file__).parent / "fixtures" / "vbf-2026-08.txt").read_text("utf-8"))

    def test_month_and_events(self):
        self.assertEqual(self.result["month"], "2026-08")
        self.assertEqual(set(self.result["events"]), {"ms", "ws", "md", "wd", "xd"})

    def test_name_split_from_its_unit(self):
        row = next(r for r in self.result["events"]["md"] if r["no"] == 26)
        self.assertEqual(row["players"], ["Phạm Trọng Trung Kiên", "Phạm Đình Nguyên Quang"])
        self.assertEqual(row["unit"], "Hưng Yên")
