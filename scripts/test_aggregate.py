import unittest
from aggregate import extract


class TeamOrderTests(unittest.TestCase):
    def test_away_perspective(self):
        for labels in ["主胜 50% / 平局 30% / 客胜 20%", "巴萨胜 50% / 皇马胜 20% / 平局 30%"]:
            answer = "【概率】" + labels + "\n【最可能比分】巴萨 2-1 皇马"
            self.assertEqual(extract(answer, "皇马", "巴萨", "巴萨"), ([20, 30, 50], "1-2", ""))

    def test_ambiguous_order(self):
        for labels, goals in [("50% / 30% / 20%", "巴萨 2-1 皇马"),
                              ("巴萨胜50% / 平30% / 皇马胜20%", "2-1")]:
            self.assertTrue(extract("【概率】" + labels + "\n【最可能比分】" + goals,
                                    "皇马", "巴萨", "巴萨")[2])
        self.assertTrue(extract("【概率】主胜50% / 平30% / 客胜20%", "皇马", "巴萨")[2])


if __name__ == "__main__":
    unittest.main()
