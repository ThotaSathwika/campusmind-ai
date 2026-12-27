import unittest
from src.evidence import resolve


class EvidenceTests(unittest.TestCase):
    sources = [
        dict(
            id="P43C1",
            page=43,
            text="AD303PC: DATA STRUCTURES\nPrerequisites: Programming for Problem Solving\n\nCourse Objectives",
        ),
        dict(
            id="P1C3", page=1, text="6. CS206ES Python Programming Laboratory 0 1 2 2"
        ),
    ]

    def test_formats(self):
        for tag in ["[S1]", "[1]", "[Page 43]", "[p43c1]"]:
            self.assertEqual(
                resolve("Data Structures " + tag, self.sources)[0],
                "Data Structures [P43C1]",
            )

    def test_bad_reference(self):
        for answer in ["Guess", "Guess [S9]", "Guess [S1] [P99C2]", "99 credits [S2]"]:
            self.assertEqual(resolve(answer, self.sources)[2], "unverified")

    def test_table(self):
        answer, cited, status = resolve(
            "Wrong [S1]",
            self.sources,
            "What is the course code for Python Programming Lab?",
        )
        self.assertIn("CS206ES", answer)
        self.assertEqual(cited[0]["page"], 1)
        self.assertEqual(status, "lookup")

    def test_requirement(self):
        self.assertIn(
            "Programming for Problem Solving",
            resolve(
                "Not found in the document.", self.sources, "Prerequisites for AD303PC?"
            )[0],
        )

    def test_excerpt(self):
        answer, cited, status = resolve("Guess [S9]", self.sources, "Data Structures")
        self.assertEqual(status, "excerpt")
        self.assertNotIn("Guess", answer)
        self.assertIn(cited[0]["text"], answer)

    def test_negative(self):
        self.assertEqual(
            resolve(
                "Not found in the document.", self.sources, "What is the tuition fee?"
            )[2],
            "refusal",
        )

    def test_ambiguous_page(self):
        self.assertEqual(
            resolve(
                "Guess [Page 1]", self.sources + [dict(id="P1C1", page=1, text="Other")]
            )[2],
            "unverified",
        )

    def test_plain_row_number(self):
        row = dict(
            id="P3C1", page=3, text="2 AD702PC Web and Social Media Analytics 3 0 0 3"
        )
        self.assertIn(
            "AD702PC", resolve("", [row], "Code of Web and Social Media Analytics?")[0]
        )

    def test_quoted(self):
        self.assertEqual(
            resolve(
                "Programming for Problem Solving",
                self.sources,
                "Which class covers problem solving?",
            )[2],
            "excerpt",
        )
