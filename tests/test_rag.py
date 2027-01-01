import unittest, tempfile
from unittest.mock import patch
from pathlib import Path
import pymupdf, numpy as np
from src.rag import (
    chunks_from_pdf,
    validate_answer,
    ranked_indices,
    bm25,
    REFUSAL,
    Assistant,
    MODEL,
    EMBED,
)


class Tests(unittest.TestCase):
    def test_page_boundaries(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.pdf"
            with pymupdf.open() as d:
                for i in range(40):
                    p = d.new_page()
                    p.insert_text((50, 50), f"Page marker {i+1}")
                d.save(path)
            c, n = chunks_from_pdf(path)
            self.assertEqual(n, 40)
            self.assertEqual(c[-1]["page"], 40)
            self.assertIn("40", c[-1]["text"])

    def test_reject_short(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "test.pdf"
            with pymupdf.open() as d:
                d.new_page()
                d.save(p)
            with self.assertRaises(ValueError):
                chunks_from_pdf(p)

    def test_guard(self):
        c = [{"id": "P1C1", "page": 1, "text": "Evidence"}]
        self.assertEqual(validate_answer("Answer [P1C1]", c)[2], "answered")
        self.assertEqual(validate_answer("Answer [P2C1]", c)[2], "unverified")
        self.assertEqual(validate_answer("Answer", c)[2], "unverified")
        self.assertEqual(validate_answer(REFUSAL, c)[2], "refusal")

    def test_mock_full_pipeline(self):
        # Mock transport ONLY; this checks control flow, not model accuracy.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "test.pdf"
            with pymupdf.open() as d:
                for i in range(40):
                    page = d.new_page()
                    page.insert_text((50, 50), f"Curriculum page {i+1} AI")
                d.save(path)

            def fake(endpoint, body=None):
                if endpoint == "/api/tags":
                    return {
                        "models": [
                            {"name": MODEL, "digest": "mock"},
                            {"name": EMBED, "digest": "mock"},
                        ]
                    }
                if endpoint == "/api/embed":
                    return {"embeddings": [[1.0, 0.0] for _ in body["input"]]}
                if endpoint == "/api/chat":
                    return {"message": {"content": "AI [P1C1]"}}
                raise AssertionError(endpoint)

            with patch("src.rag.api", side_effect=fake), patch("src.rag.ROOT", root):
                bot = Assistant(path)
                r = bot.answer("Curriculum AI", "dense")
                self.assertEqual(r["status"], "answered")
                self.assertEqual(r["cited"][0]["page"], 1)
                self.assertGreaterEqual(r["seconds"], 0)
                self.assertEqual(len(r["retrieved"]), 3)

    def test_lexical(self):
        chunks = [
            {"text": "database indexing"},
            {"text": "python programming"},
            {"text": "database SQL"},
        ]
        lex = bm25("python", chunks)
        self.assertEqual(int(np.argmax(lex)), 1)
        self.assertEqual(int(ranked_indices(np.array([0.1, 0.9, 0.2]))[0]), 1)
        self.assertEqual(int(ranked_indices(np.array([0.9, 0.8, 0.1]), lex)[0]), 1)


if __name__ == "__main__":
    unittest.main()
