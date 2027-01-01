"""Check the hosted workflow without network access or Ollama."""
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest
from workspace import search, VIEWS


class WorkspaceTests(unittest.TestCase):
    def test_search(self):
        chunks = [{"page": 1, "id": "P1C1",
                   "text": "ME104ES Engineering Workshop 0 0 3 2.5"}]
        result = search("How many credits does Engineering Workshop carry?", chunks)
        self.assertIn("2.5 credits", result["answer"])
        self.assertEqual(result["cited"], chunks)
        self.assertFalse(search("Unknown cafeteria menu", chunks)["cited"])

    @patch.dict(os.environ, CAMPUSMIND_MODE="search")
    def test_review_pages(self):
        path = Path(__file__).resolve().parents[1] / "app.py"
        with patch("workspace.fetch_pdf", side_effect=AssertionError), patch("src.rag.api", side_effect=AssertionError):
            app = AppTest.from_file(str(path), default_timeout=30).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.radio(key="view").value, "Dashboard")
            for page in VIEWS[5:]:
                app.radio(key="view").set_value(page).run()
                self.assertFalse(app.exception, page)
                if page == "AI evaluation":
                    self.assertEqual(len(app.dataframe[0].value), 25)
                    app.selectbox[0].select("Unanswerable").run()
                    self.assertEqual(len(app.dataframe[0].value), 5)
