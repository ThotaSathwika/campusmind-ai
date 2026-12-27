"""Check the packaged evidence without downloading models or the curriculum."""
import json
from pathlib import Path
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"


class ReleaseTests(unittest.TestCase):
    def test_universities(self):
        data = json.loads((REPORTS / "university_scored.json").read_text())
        self.assertEqual(len(data), 25)
        self.assertEqual(len({u["name"] for u in data}), 25)
        for u in data:
            self.assertEqual(len(u["ratings"]), 5)
            self.assertEqual(len(u["evidence"]), 5)
            self.assertTrue(all(u["evidence"]) and u["urls"] and u["elig"])
            weights = [30, 25, 20, 15, 10]
            self.assertEqual(sum(v*w for v,w in zip(u["ratings"], weights))/2, u["score"])

    def test_reports(self):
        for file in ["AI_Evaluation.xlsx", "University_Scoring.xlsx"]:
            with ZipFile(REPORTS / file) as z:
                self.assertIsNone(z.testzip())
                self.assertIn("xl/workbook.xml", z.namelist())
        self.assertTrue((ROOT / "docs/Tools-Time-Week-One.pdf").read_bytes().startswith(b"%PDF"))
        self.assertEqual((ROOT / "demo/CampusMind-AI-Thota-Sathwika.mp4").read_bytes()[4:8], b"ftyp")

    def test_reference(self):
        root = REPORTS / "reference"
        ids = {row["id"] for row in json.loads((ROOT / "evaluation/questions.json").read_text())}
        scores = json.loads((root / "review.json").read_text())
        self.assertEqual(len(scores["failures"]), 3)
        for name in ("dense", "hybrid"):
            data = json.loads((root / (name+".json")).read_text())
            self.assertEqual(set(data), ids)
            self.assertEqual(set(scores[name]), ids)
            for key, row in data.items():
                self.assertNotEqual(row["status"], "error")
                self.assertGreater(row["seconds"], 0)
                self.assertGreater(row["host_peak_mib"], 0)
                self.assertTrue(all(c in row["retrieved"] for c in row["cited"]))
                self.assertEqual(len(scores[name][key]), 4)
