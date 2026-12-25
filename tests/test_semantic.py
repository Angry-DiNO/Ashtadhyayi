import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ashtadhyayi import AshRuntimeError, AshSemanticError, analyze, parse, run_source  # noqa: E402
from ashtadhyayi.__main__ import main  # noqa: E402


def warnings(source):
    return [(w.line, w.column, w.message) for w in analyze(parse(source))]


class Analysis(unittest.TestCase):
    def assert_one(self, source, line, column, text):
        found = warnings(source)
        self.assertEqual(len(found), 1, found)
        self.assertEqual(found[0][:2], (line, column))
        self.assertIn(text, found[0][2])

    def test_undefined_in_dead_branch(self):
        self.assert_one("यदि (असत्यम्) { मुद्रय(ख) }", 1, 24, "undefined")

    def test_undefined_assignment(self):
        self.assert_one("क = १", 1, 1, "undefined")

    def test_used_before_declared(self):
        self.assert_one("मुद्रय(क)\nमानः क = १", 1, 8, "before")

    def test_self_reference(self):
        self.assert_one("मानः क = क", 1, 10, "before")

    def test_block_scope(self):
        self.assert_one("यदि (सत्यम्) { मानः क = १ }\nमुद्रय(क)", 2, 8, "another block")

    def test_duplicate(self):
        self.assert_one("मानः क = १\nमानः क = २", 2, 1, "already declared")

    def test_parameter_redeclared(self):
        self.assert_one("कार्यम् फ(क) { मानः क = १ }", 1, 16, "already declared")

    def test_no_false_positives(self):
        for source in (
            "कार्यम् फ() { प्रत्यर्पय ग }\nमानः ग = १\nमुद्रय(फ())",
            "कार्यम् अ() { प्रत्यर्पय ब() }\nकार्यम् ब() { प्रत्यर्पय १ }",
            "कार्यम् फ(क) { प्रत्यर्पय फ(क) }",
            "मानः क = १\nयदि (सत्यम्) { मुद्रय(क); मानः क = २ }",
            "मानः क = ०\nयावत् (क < २) { मानः ख = क; क = ख + १ }",
        ):
            with self.subTest(source=source):
                self.assertEqual(warnings(source), [])

    def test_examples_are_clean(self):
        for path in (ROOT / "examples").glob("*.ash"):
            with self.subTest(path.name):
                self.assertEqual(warnings(path.read_text(encoding="utf-8")), [])

    def test_very_long_expression(self):
        self.assertEqual(warnings("मुद्रय(" + "+".join(["१"] * 20000) + ")"), [])


class Modes(unittest.TestCase):
    SOURCE = 'मुद्रय("चला")\nयदि (असत्यम्) { मुद्रय(ख) }'

    def test_library_default_runs_and_reports(self):
        output, found = [], []
        run_source(self.SOURCE, output.append, on_warning=found.append)
        self.assertEqual((output, len(found)), (["चला"], 1))

    def test_library_strict_runs_nothing(self):
        output = []
        with self.assertRaises(AshSemanticError):
            run_source(self.SOURCE, output.append, strict=True)
        self.assertEqual(output, [])

    def invoke(self, *options):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "a.ash")
            path.write_text(self.SOURCE, encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = main([*options, str(path)])
            return code, out.getvalue(), err.getvalue()

    def test_cli_warning_mode(self):
        code, out, err = self.invoke()
        self.assertEqual((code, out), (0, "चला\n"))
        self.assertIn("a.ash:2:24: warning:", err)

    def test_cli_strict_mode(self):
        code, out, err = self.invoke("--strict")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("a.ash:2:24: semantic error:", err)

    def test_runtime_error_still_raised(self):
        with self.assertRaises(AshRuntimeError):
            run_source("मुद्रय(ख)")


if __name__ == "__main__":
    unittest.main()
