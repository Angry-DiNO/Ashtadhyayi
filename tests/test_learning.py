"""Runs every learning example and every program in the beginner guide."""

import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ashtadhyayi.__main__ import main  # noqa: E402

EXPECTED = {
    "01_hello": ["नमस्ते संसार!", "Hello, World!"],
    "02_variables_types": ["नाम: सीता", "आयु: 20", "ऊँचाई: 5.4", "छात्र: सत्यम्",
                           "पता: रिक्तम्", "अगले वर्ष: 21"],
    "03_arithmetic": ["जोड़: 22", "घटाव: 12", "गुणा: 85", "भाग: 3.4", "शेष: 2",
                      "क्रम: 14 20", "नमस्ते, मित्र"],
    "04_conditions": ["श्रेणी: ब", "72 सम है"],
    "05_logic": ["असत्यम्", "सत्यम्", "सत्यम्", "कृपया टिकट लें"],
    "06_loop": [f"गिनती: {n}" for n in range(1, 6)] + ["योग: 15"],
    "07_table": [f"7 x {n} = {7 * n}" for n in range(1, 11)],
    "08_functions": ["नमस्ते, राम", "क्षेत्रफल: 24", "बड़ी संख्या: 30"],
    "09_recursion": ["५ का क्रमगुणित: 120", "१०वीं फिबोनाची संख्या: 55"],
    "10_primes": "2 3 5 7 11 13 17 19 23 29".split(),
    "11_digit_sum": ["अंकों का योग: 13.0"],
    "12_counter": ["1", "2", "3"],
}


def run_file(path, *options):
    """Return everything the command prints, errors and warnings included."""
    both = io.StringIO()
    with contextlib.redirect_stdout(both), contextlib.redirect_stderr(both):
        main([*options, str(path)])
    return both.getvalue()


class Examples(unittest.TestCase):
    def test_every_file_is_listed(self):
        files = {p.stem for p in (ROOT / "examples" / "learn").glob("*.ash")}
        self.assertEqual(files, set(EXPECTED))

    def test_outputs_in_strict_mode(self):
        for name, lines in EXPECTED.items():
            with self.subTest(name):
                path = ROOT / "examples" / "learn" / f"{name}.ash"
                self.assertEqual(run_file(path, "--strict").splitlines(), lines)


class Guide(unittest.TestCase):
    def test_programs_print_what_the_guide_says(self):
        guide = (ROOT / "docs" / "GETTING_STARTED.md").read_text(encoding="utf-8")
        pairs = re.findall(r"```ash\n(.*?)```\s*```text\n(.*?)```", guide, re.S)
        self.assertEqual(len(pairs), guide.count("```ash\n"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "a.ash")
            for source, expected in pairs:
                with self.subTest(source=source[:60]):
                    path.write_text(source, encoding="utf-8")
                    output = run_file(path).replace(str(path), "a.ash")
                    self.assertEqual(output, expected)


if __name__ == "__main__":
    unittest.main()
