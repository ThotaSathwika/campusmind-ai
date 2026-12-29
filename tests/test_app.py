"""Exercise the actual Streamlit entry point with a synthetic PDF and mock Ollama."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pymupdf
from streamlit.testing.v1 import AppTest
from src import rag


class AppTests(unittest.TestCase):
    def test_question_save_and_offline_search(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            pdf = root / "curriculum.pdf"
            with pymupdf.open() as doc:
                for i in range(40):
                    doc.new_page().insert_text((30, 30), f"Curriculum page {i+1}: Python Lab")
                doc.save(pdf)

            real_assistant = rag.Assistant

            def fake(endpoint, body=None):
                if endpoint == "/api/tags":
                    return {"models": [
                        {"name": rag.MODEL, "digest": "mock"},
                        {"name": rag.EMBED, "digest": "mock"},
                    ]}
                if endpoint == "/api/embed":
                    return {"embeddings": [[1.0, 0.0] for _ in body["input"]]}
                if endpoint == "/api/chat":
                    return {"message": {"content": "Python Lab [S1]"}}
                raise AssertionError(endpoint)

            with patch("src.rag.PDF", pdf), patch("setup_local.SHA", rag.digest(pdf)), patch("src.rag.ROOT", root), patch("src.rag.api", side_effect=fake) as transport, patch("src.rag.Assistant", side_effect=lambda: real_assistant(pdf)):
                app = AppTest.from_file(
                    str(Path(__file__).resolve().parents[1] / "app.py"),
                    default_timeout=20,
                ).run()
                self.assertFalse(app.exception)
                app.text_input(key="draft").input("Which lab?")
                next(b for b in app.button if b.label.startswith("Ask")).click().run()
                self.assertFalse(app.exception)
                self.assertEqual(len(app.session_state["turns"]), 1)
                result = app.session_state["turns"][0][1]
                self.assertEqual(result["cited"][0]["page"], 1)
                next(b for b in app.button if b.label == "Save answer").click().run()
                self.assertFalse(app.exception)
                self.assertEqual(len(app.session_state["saved"]), 1)

                transport.reset_mock()
                app.radio(key="view").set_value("Find in PDF").run()
                app.text_input[0].input("Python Lab").run()
                self.assertFalse(app.exception)
                self.assertTrue(any("40 matching pages" in m.value for m in app.markdown))
                transport.assert_not_called()
