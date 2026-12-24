import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from history import attach_previous, fold  # noqa: E402


def row(rank, players, unit="Hà Nội", points=100.0):
    return {"no": rank, "rank": rank, "players": players, "unit": unit, "points": points}


class History(unittest.TestCase):
    def test_fold(self):
        self.assertEqual(fold("Nguyễn  Hải Đăng"), "nguyen hai dang")

    def test_rank_and_points_before(self):
        before = {"month": "2026-08", "events": {"ms": [row(1, ["Lê Đức Phát"], points=4350), row(2, ["Nguyễn Hải Đăng"], points=3575.36)]}}
        now = {"month": "2026-10", "events": {"ms": [row(1, ["Nguyễn Hải Đăng"], points=3875.36), row(2, ["Lê Đức Phát"]), row(3, ["Người Mới"])]}}
        attach_previous(now, before)
        self.assertEqual(now["previous"], "2026-08")
        self.assertEqual(now["events"]["ms"][0]["prev"], {"rank": 2, "points": 3575.36})
        self.assertIsNone(now["events"]["ms"][2]["prev"])

    def test_pair_in_any_order_and_same_name_by_unit(self):
        before = {"month": "a", "events": {"md": [row(4, ["B", "A"])], "ms": [row(5, ["Trùng Tên"], "Huế"), row(9, ["Trùng Tên"], "TP HCM")]}}
        now = {"month": "b", "events": {"md": [row(1, ["A", "B"])], "ms": [row(1, ["Trùng Tên"], "TP HCM")]}}
        attach_previous(now, before)
        self.assertEqual(now["events"]["md"][0]["prev"]["rank"], 4)
        self.assertEqual(now["events"]["ms"][0]["prev"]["rank"], 9)

    def test_same_name_and_unit_is_unclear_not_new(self):
        before = {"month": "a", "events": {"ws": [row(12, ["Trùng Tên"], "TP HCM"), row(31, ["Trùng Tên"], "TP HCM")]}}
        now = {"month": "b", "events": {"ws": [row(11, ["Trùng Tên"], "TP HCM")]}}
        attach_previous(now, before)
        prev = now["events"]["ws"][0]["prev"]
        self.assertNotIn("rank", prev)
        self.assertEqual([r["rank"] for r in prev["unclear"]], [12, 31])

    def test_first_table(self):
        now = {"month": "a", "events": {"ms": [row(1, ["X"])]}}
        attach_previous(now, None)
        self.assertIsNone(now["previous"])
        self.assertIsNone(now["events"]["ms"][0]["prev"])


if __name__ == "__main__":
    unittest.main()
