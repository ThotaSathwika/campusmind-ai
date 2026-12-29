"""Regression checks for local setup, index recovery and literal Excel data."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pymupdf
from openpyxl import load_workbook

from evaluation.workbook import export
from setup_local import main as setup
from src.rag import Assistant, MODEL, EMBED


class RecoveryTests(unittest.TestCase):
    def test_cache_recovers_and_reuses_valid_index(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            pdf = root / "curriculum.pdf"
            with pymupdf.open() as document:
                for page in range(40):
                    document.new_page().insert_text((30, 30), f"Curriculum page {page+1}")
                document.save(pdf)

            def fake(endpoint, body=None):
                if endpoint == "/api/tags":
                    return {"models": [
                        {"name": MODEL, "digest": "mock-model"},
                        {"name": EMBED, "digest": "mock-embed"},
                    ]}
                if endpoint == "/api/embed":
                    return {"embeddings": [[1.0, 0.0] for _ in body["input"]]}
                raise AssertionError(endpoint)

            with patch("src.rag.ROOT", root), patch("src.rag.api", side_effect=fake) as api:
                bot = Assistant(pdf)
                index = next((root / ".cache").glob("*.npy"))
                expected = bot.vectors.copy()
                for corrupt in ("truncated", "wrong-shape", "nan"):
                    if corrupt == "truncated":
                        index.write_bytes(b"interrupted index write")
                    elif corrupt == "wrong-shape":
                        np.save(index, np.zeros((40, 0), dtype=np.float32))
                    else:
                        np.save(index, np.full(expected.shape, np.nan, dtype=np.float32))
                    with self.subTest(corrupt=corrupt):
                        repaired = Assistant(pdf)
                        np.testing.assert_array_equal(repaired.vectors, expected)
                        np.testing.assert_array_equal(np.load(index, allow_pickle=False), expected)
                        self.assertFalse(list((root / ".cache").glob("*.part")))
                api.reset_mock()
                reused = Assistant(pdf)
                np.testing.assert_array_equal(reused.vectors, expected)
                self.assertEqual([c.args[0] for c in api.call_args_list], ["/api/tags"])

    def test_explicit_pdf_validation_precedes_server_calls(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "missing.pdf"
            for candidate in (path, Path(folder) / "wrong.pdf"):
                if candidate != path:
                    candidate.write_bytes(b"unrelated")
                with self.subTest(path=candidate), patch("sys.argv", ["setup_local.py", "--pdf", str(candidate)]), patch("setup_local.api") as api, contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as error:
                        setup()
                    self.assertEqual(error.exception.code, 2)
                    api.assert_not_called()

    def test_workbook_raw_model_data_is_not_executable(self):
        questions = json.loads((Path(__file__).resolve().parents[1] / "evaluation/questions.json").read_text())
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = {questions[0]["id"]: {
                "answer": "=1+1", "raw_answer": "=SUM(1,2)", "status": "answered",
            }}
            (root / "dense.json").write_text(json.dumps(data))
            (root / "metadata.json").write_text(json.dumps({"platform": "=1+1"}))
            path = root / "test.xlsx"
            export(root, path)
            book = load_workbook(path)
            self.assertEqual(book["Dense"]["F2"].value, "=1+1")
            self.assertEqual(book["Dense"]["F2"].data_type, "s")
            self.assertEqual(book["Dense"]["G2"].data_type, "s")
            self.assertEqual(book["Comparison"]["B2"].data_type, "f")
            self.assertEqual(book["Protocol"][f"B{book['Protocol'].max_row}"].data_type, "s")
            book.close()
