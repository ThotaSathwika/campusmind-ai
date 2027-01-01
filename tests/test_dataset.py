"""Guard the benchmark ordering used by the workbook formulas."""

import json
import unittest
from pathlib import Path


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "evaluation/questions.json"
        cls.rows = json.loads(path.read_text(encoding="utf-8"))

    def test_categories_and_order(self):
        self.assertEqual(
            [q["difficulty"] for q in self.rows],
            ["Easy"] * 10 + ["Hard"] * 10 + ["Unanswerable"] * 5,
        )

    def test_unique_ids_and_questions(self):
        for key in ("id", "question"):
            self.assertEqual(len({q[key].strip().lower() for q in self.rows}), 25)

    def test_reference_pages(self):
        for row in self.rows:
            self.assertTrue(row["gold"].strip())
            self.assertEqual(bool(row["pages"]), row["difficulty"] != "Unanswerable")
            self.assertTrue(all(1 <= p <= 145 for p in row["pages"]))
