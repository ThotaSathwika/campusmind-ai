import unittest
from src.profile import *


class ProfileTests(unittest.TestCase):
    def test_reuse(self):
        self.assertEqual(plan({"qwen2.5:1.5b", "nomic-embed-text:latest"}), [])

    def test_small(self):
        self.assertEqual(plan(set()), [MODEL, EMBED])
        self.assertEqual(plan({"qwen2.5:1.5b"}), [EMBED])
        self.assertEqual(plan({"all-minilm:latest"}), [MODEL])

    def test_storage(self):
        with self.assertRaises(RuntimeError):
            check_space(500_000_000, [MODEL])
        check_space(3 * 1024**3, [MODEL, EMBED])
