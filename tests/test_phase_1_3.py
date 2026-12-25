"""Acceptance tests for docs/PHASE_1_3_SPEC.md, written before the code.

Skipped until Phase 1.3 is implemented. To run them anyway:
    ASH_PHASE_1_3=1 python -m unittest discover -s tests
The Compatibility tests always run: they pin behaviour that must not change.
"""

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ashtadhyayi import AshError, AshRuntimeError, analyze, parse, run_source  # noqa: E402

PENDING = unittest.skipUnless(os.environ.get("ASH_PHASE_1_3") == "1",
                              "Phase 1.3 is not implemented yet")


def run(source, *inputs, **options):
    output, lines = [], iter(inputs)
    if inputs:
        options["read"] = lambda prompt: next(lines, None)
    run_source(source, output.append, **options)
    return output


class Base(unittest.TestCase):
    def fails(self, source, text, line=None, column=None, **options):
        with self.assertRaises(AshError) as caught:
            run(source, **options)
        self.assertIn(text, caught.exception.message)
        if line:
            self.assertEqual(caught.exception.line, line)
        if column:
            self.assertEqual(caught.exception.column, column)


@PENDING
class Input(Base):
    def test_reads_text(self):
        self.assertEqual(run('मुद्रय(पृच्छ("? "))', "सीता"), ["सीता"])

    def test_prompt_is_passed_to_reader(self):
        prompts = []
        run_source('पृच्छ("नाम: ")', read=lambda p: prompts.append(p) or "x")
        self.assertEqual(prompts, ["नाम: "])

    def test_end_of_input(self):
        with self.assertRaises(AshRuntimeError) as caught:
            run_source("पृच्छ()", read=lambda p: None)
        self.assertIn("no input", caught.exception.message)

    def test_input_too_long(self):
        with self.assertRaises(AshRuntimeError):
            run_source("पृच्छ()", read=lambda p: "a" * 1_000_001)


@PENDING
class Conversion(Base):
    def test_both_digit_scripts(self):
        self.assertEqual(run('मुद्रय(संख्या_में(" १२ ") + संख्या_में("-3"), संख्या_में("२.५"))'),
                         ["9 2.5"])

    def test_rejected_text(self):
        for text in ("", "abc", "१2", "1e5", "inf", "nan", "1_000", "1."):
            with self.subTest(text):
                self.fails(f'संख्या_में("{text}")', "not a number", 1)

    def test_validation(self):
        self.assertEqual(run('मुद्रय(संख्या_है("४२"), संख्या_है("x"))'), ["सत्यम् असत्यम्"])

    def test_to_text(self):
        self.assertEqual(run('मुद्रय("आयु: " + पाठ_में(२०))'), ["आयु: 20"])


@PENDING
class Strings(Base):
    def test_akshara_length(self):
        self.assertEqual(run('मुद्रय(लम्बाई("नमस्ते"), लम्बाई("क्षत्रिय"), लम्बाई("हिन्दी"), लम्बाई(""))'),
                         ["3 3 2 0"])

    def test_akshara_index(self):
        self.assertEqual(run('मुद्रय("नमस्ते"[२])'), ["स्ते"])

    def test_index_out_of_range(self):
        self.fails('मुद्रय("क"[१])', "out of range", 1)

    def test_strings_are_immutable(self):
        self.fails('मानः क = "अब"\nक[०] = "स"', "cannot be changed", 2)

    def test_split_join_trim_find(self):
        self.assertEqual(run('मुद्रय(संयोजय(विभाजय(शोधय(" अ,ब "), ","), "+"), स्थान("नमस्ते", "म"), स्थान("अ", "ब"))'),
                         ["अ+ब 1 -1"])

    def test_empty_separator(self):
        self.fails('विभाजय("अब", "")', "separator", 1)


@PENDING
class ControlFlow(Base):
    def test_break_inner_loop_only(self):
        source = """मानः क = ०
यावत् (क < २) {
 क = क + १
 यावत् (सत्यम्) { विरम }
 मुद्रय(क)
}"""
        self.assertEqual(run(source), ["1", "2"])

    def test_continue(self):
        source = "प्रत्येक (क में [१, २, ३]) {\n यदि (क == २) { अनुवर्त }\n मुद्रय(क)\n}"
        self.assertEqual(run(source), ["1", "3"])

    def test_break_outside_loop(self):
        self.fails("विरम", "inside a loop", 1, 1)

    def test_break_does_not_cross_function(self):
        self.fails("यावत् (सत्यम्) {\n कार्यम् फ() { विरम }\n फ()\n}", "inside a loop", 2)

    def test_integer_division(self):
        self.assertEqual(run("मुद्रय(भागफल(७, २), भागफल(-७, २), -७ % २, भागफल(७.५, २))"),
                         ["3 -4 1 3.0"])

    def test_zero_divisors(self):
        self.fails("भागफल(१, ०)", "division by zero", 1)
        self.fails("मुद्रय(१ % ०)", "modulo by zero", 1)


@PENDING
class Lists(Base):
    def test_create_index_update(self):
        self.assertEqual(run("मानः क = [१, २,\n ३,]\nक[०] = ९\nमुद्रय(क, क[२])"), ["[9, 2, 3] 3"])

    def test_append_and_remove(self):
        self.assertEqual(run("मानः क = []\nयोजय(क, १)\nयोजय(क, २)\nमुद्रय(अपनय(क, ०), क)"), ["1 [2]"])

    def test_nested(self):
        self.assertEqual(run('मानः क = [["अ"], []]\nक[०][०] = "ब"\nमुद्रय(क)'), ['[["ब"], []]'])

    def test_shared_reference(self):
        self.assertEqual(run("मानः क = []\nमानः ख = क\nयोजय(ख, १)\nमुद्रय(क)"), ["[1]"])

    def test_strict_equality(self):
        self.assertEqual(run("मुद्रय([सत्यम्] == [१], [१] == [१.०])"), ["असत्यम् सत्यम्"])

    def test_bad_indexes(self):
        for index in ("१", "-१", "०.५", '"०"'):
            with self.subTest(index):
                self.fails(f"मानः क = [१]\nमुद्रय(क[{index}])", "index", 2)

    def test_iterates_over_a_copy(self):
        self.assertEqual(run("मानः क = [१, २]\nप्रत्येक (ख में क) { योजय(क, ख) }\nमुद्रय(क)"),
                         ["[1, 2, 1, 2]"])

    def test_self_containing_list(self):
        self.assertEqual(run("मानः क = []\nयोजय(क, क)\nमुद्रय(क)"), ["[[...]]"])

    def test_growth_limit(self):
        self.fails("मानः क = []\nयावत् (सत्यम्) { योजय(क, १) }", "list is too long")

    def test_deep_nesting(self):
        self.fails("मानः क = []\nमानः i = ०\nयावत् (i < २००) { क = [क]; i = i + १ }\nमुद्रय(क)",
                   "nested too deeply", 4)


@PENDING
class Analysis(Base):
    def test_builtins_are_known(self):
        self.assertEqual(analyze(parse('मुद्रय(लम्बाई("अ"))')), [])

    def test_wrong_argument_count(self):
        warnings = analyze(parse("लम्बाई()"))
        self.assertIn("argument", warnings[0].message)


class Compatibility(Base):
    def test_user_names_win_over_builtins(self):
        self.assertEqual(run("मानः लम्बाई = ५\nमुद्रय(लम्बाई)"), ["5"])
        self.assertEqual(run("कार्यम् स्थान() { प्रत्यर्पय १ }\nमुद्रय(स्थान())"), ["1"])

    def test_statement_words_remain_names(self):
        source = "मानः विरम = १\nमानः में = २\nविरम = विरम + में\nमुद्रय(विरम)"
        self.assertEqual(run(source), ["3"])

    def test_function_called_pratyek(self):
        source = "कार्यम् प्रत्येक(क) { मुद्रय(क) }\nप्रत्येक(१)"
        self.assertEqual(run(source), ["1"])


EXAMPLES = {
    "01_greet": (["सीता"], ["नमस्ते, सीता"]),
    "02_calculator": (["१२", "30"], ["योग: 42"]),
    "03_validate": (["दस", "२०"], ["कृपया संख्या लिखें", "आयु: 20"]),
    "04_guess": (["3", "9", "7"], ["बड़ा सोचें", "छोटा सोचें", "सही!"]),
    "05_odd_numbers": ([], ["1", "3", "5", "7"]),
    "06_digit_sum": ([], ["योग: 13"]),
    "07_shopping": ([], ["- चना", "- चावल", "कुल: 2"]),
    "08_average": ([], ["औसत: 82.0"]),
    "09_reverse": ([], ["स्तेमन"]),
    "10_words": ([], ['["राम", "घर", "गया"]', "शब्द: 3", "राम-घर-गया"]),
}


@PENDING
class Examples(unittest.TestCase):
    def test_proposed_programs(self):
        folder = ROOT / "docs" / "proposals" / "phase_1_3"
        self.assertEqual({p.stem for p in folder.glob("*.ash")}, set(EXAMPLES))
        for name, (inputs, expected) in EXAMPLES.items():
            with self.subTest(name):
                source = (folder / f"{name}.ash").read_text(encoding="utf-8")
                self.assertEqual(run(source, *inputs), expected)


if __name__ == "__main__":
    unittest.main()
