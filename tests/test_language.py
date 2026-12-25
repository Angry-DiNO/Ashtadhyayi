import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ashtadhyayi import AshRuntimeError, AshSyntaxError, run_source, tokenize  # noqa: E402
from ashtadhyayi.__main__ import main  # noqa: E402


def run(source):
    output = []
    run_source(source, output.append)
    return output


class Values(unittest.TestCase):
    def test_devanagari_identifiers(self):
        self.assertEqual(run("मानः संख्या_२ = 4\nमुद्रय(संख्या_२)"), ["4"])

    def test_canonically_equivalent_names_match(self):
        # U+0958 and U+0915 U+093C are the same letter.
        self.assertEqual(run("मानः \u0958 = 1\nमुद्रय(\u0915\u093c)"), ["1"])

    def test_devanagari_numerals(self):
        self.assertEqual(run("मुद्रय(१२३ + ०, २.५)"), ["123 2.5"])

    def test_ascii_numerals(self):
        self.assertEqual(run("मुद्रय(123, 2.5)"), ["123 2.5"])

    def test_variables_and_assignment(self):
        self.assertEqual(run("मानः क = १\nक = क + २\nमुद्रय(क)"), ["3"])

    def test_arithmetic_and_precedence(self):
        self.assertEqual(run("मुद्रय(२ + ३ * ४, (२ + ३) * ४, ७ / २, ७ % ३, -२ - -३)"),
                         ["14 20 3.5 1 1"])

    def test_unicode_strings(self):
        self.assertEqual(run('मुद्रय("नमस्ते 🙏" + "\\t\\"क\\"")'), ['नमस्ते 🙏\t"क"'])

    def test_booleans_null_and_strict_equality(self):
        self.assertEqual(run("मुद्रय(सत्यम्, रिक्तम्, सत्यम् == १, १ == १.०)"),
                         ["सत्यम् रिक्तम् असत्यम् सत्यम्"])

    def test_logic_short_circuits(self):
        self.assertEqual(run("मुद्रय(असत्यम् च १/० == १, सत्यम् वा १/० == १, न असत्यम्)"),
                         ["असत्यम् सत्यम् सत्यम्"])


class ControlFlow(unittest.TestCase):
    def test_if_else_chain(self):
        source = """मानः क = ५
यदि (क > १०) { मुद्रय("अ") }
अन्यथा यदि (क == ५) { मुद्रय("ब") }
अन्यथा { मुद्रय("स") }"""
        self.assertEqual(run(source), ["ब"])

    def test_while_loop_with_local_declaration(self):
        source = "मानः क = ०\nयावत् (क < ३) { मानः ख = क; मुद्रय(ख); क = क + १ }"
        self.assertEqual(run(source), ["0", "1", "2"])

    def test_block_scope(self):
        with self.assertRaises(AshRuntimeError):
            run("यदि (सत्यम्) { मानः क = १ }\nमुद्रय(क)")

    def test_recursion(self):
        source = """कार्यम् फ(क) {
 यदि (क <= १) { प्रत्यर्पय १ }
 प्रत्यर्पय क * फ(क - १)
}
मुद्रय(फ(५))"""
        self.assertEqual(run(source), ["120"])

    def test_closure(self):
        source = """कार्यम् बाह्य(क) {
 कार्यम् आन्तर(ख) { प्रत्यर्पय क + ख }
 प्रत्यर्पय आन्तर
}
मुद्रय(बाह्य(१०)(५))"""
        self.assertEqual(run(source), ["15"])

    def test_function_without_return(self):
        self.assertEqual(run("कार्यम् फ() {}\nमुद्रय(फ())"), ["रिक्तम्"])


class Errors(unittest.TestCase):
    def assert_error(self, error_type, source, line, column, text):
        with self.assertRaises(error_type) as caught:
            run(source)
        self.assertEqual((caught.exception.line, caught.exception.column), (line, column))
        self.assertIn(text, caught.exception.message)

    def test_undefined_variable(self):
        self.assert_error(AshRuntimeError, "मानः क = १\nमुद्रय(ख)", 2, 8, "undefined")

    def test_assignment_needs_declaration(self):
        self.assert_error(AshRuntimeError, "क = १", 1, 1, "undefined")

    def test_missing_expression(self):
        self.assert_error(AshSyntaxError, "मानः क = ", 1, 10, "expression")

    def test_unclosed_block(self):
        self.assert_error(AshSyntaxError, "यदि (सत्यम्) {\n", 2, 1, "expected '}'")

    def test_unterminated_string(self):
        self.assert_error(AshSyntaxError, 'मुद्रय("क', 1, 8, "unterminated")

    def test_colon_instead_of_visarga(self):
        self.assert_error(AshSyntaxError, "मान: क = १", 1, 4, "visarga")

    def test_mixed_digit_scripts(self):
        self.assert_error(AshSyntaxError, "मुद्रय(१2)", 1, 8, "malformed")

    def test_return_outside_function(self):
        self.assert_error(AshSyntaxError, "प्रत्यर्पय १", 1, 1, "inside a function")

    def test_two_statements_on_one_line(self):
        self.assert_error(AshSyntaxError, "मानः क = १ मानः ख = २", 1, 12, "new line")

    def test_runtime_errors(self):
        for source in ("मुद्रय(१ / ०)", 'मुद्रय("क" + १)', "यदि (१) {}",
                       "मानः क = १\nक()", "कार्यम् फ(अ) {}\nफ()",
                       "कार्यम् फ() { फ() }\nफ()", "मानः क = १\nमानः क = २",
                       "मुद्रय(" + "+".join(["1"] * 20000) + ")"):
            with self.subTest(source=source[:40]), self.assertRaises(AshRuntimeError):
                run(source)

    def test_deeply_nested_source(self):
        with self.assertRaises(AshSyntaxError):
            run("मुद्रय(" + "(" * 5000 + "1" + ")" * 5000 + ")")

    def test_host_code_is_not_reachable(self):
        with self.assertRaises(AshRuntimeError):
            run('eval("1")')

    def test_crlf_positions(self):
        self.assertEqual(tokenize("क\r\nख")[2].line, 2)


class CommandLineAndExamples(unittest.TestCase):
    EXPECTED = {
        "hello": "नमस्ते संसार!\nअष्टाध्यायी\nबड़ी संख्या\n",
        "variables": "योग: 13\nभाग: 3.3333333333333335\nशेष: 1\nगुणनफल: 10.0\n11 सत्यम् रिक्तम्\n",
        "conditionals": "अच्छा\nअंक धनात्मक है\n",
        "loops": "१ से ५ तक का योग: 15\n",
        "functions": "120\nनमस्ते, पाणिनि\n",
    }

    def invoke(self, path):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main([str(path)])
        return code, out.getvalue(), err.getvalue()

    def test_examples(self):
        for name, expected in self.EXPECTED.items():
            with self.subTest(name):
                self.assertEqual(self.invoke(ROOT / "examples" / f"{name}.ash"),
                                 (0, expected, ""))

    def test_cli_failures(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder, "bad.ash")
            bad.write_text("मुद्रय(", encoding="utf-8")
            self.assertIn("bad.ash:1:8: syntax error", self.invoke(bad)[2])
            bad.write_bytes(b"\xff")
            self.assertEqual(self.invoke(bad)[0], 2)
            self.assertEqual(self.invoke(Path(folder, "missing.ash"))[0], 2)
            self.assertEqual(self.invoke(Path(folder, "x.txt"))[0], 2)


if __name__ == "__main__":
    unittest.main()
