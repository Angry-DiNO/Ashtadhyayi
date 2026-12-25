import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ashtadhyayi import AshError, AshRuntimeError, AshSyntaxError, run_source  # noqa: E402


def run(source, **limits):
    output = []
    run_source(source, output.append, **limits)
    return output


class Limits(unittest.TestCase):
    def assert_stops(self, source, text, **limits):
        with self.assertRaises(AshRuntimeError) as caught:
            run(source, **limits)
        self.assertIn(text, caught.exception.message)
        self.assertGreaterEqual(caught.exception.line, 1)

    def test_empty_infinite_loop(self):
        self.assert_stops("यावत् (सत्यम्) {}", "step limit", max_steps=1000)

    def test_exponential_recursion(self):
        source = "कार्यम् फ(क) { यदि (क > ०) { फ(क - १); फ(क - १) } }\nफ(१००)"
        self.assert_stops(source, "step limit", max_steps=1000)

    def test_zero_means_no_step_limit(self):
        source = "मानः क = ०\nयावत् (क < २०००) { क = क + १ }\nमुद्रय(क)"
        self.assertEqual(run(source, max_steps=0), ["2000"])

    def test_call_depth(self):
        source = "कार्यम् फ(क) { यदि (क > ०) { फ(क - १) } }\nफ(५०)"
        self.assert_stops(source, "call depth", max_depth=10)

    def test_string_growth(self):
        self.assert_stops('मानः क = "अ"\nयावत् (सत्यम्) { क = क + क }', "string is too long")

    def test_integer_growth(self):
        self.assert_stops("मानः क = २\nयावत् (सत्यम्) { क = क * क }", "number is too large")


class Robustness(unittest.TestCase):
    def test_invisible_character_message(self):
        with self.assertRaises(AshSyntaxError) as caught:
            run("मानः क्\u200dष = १")
        self.assertIn("invisible", caught.exception.message)

    def test_only_language_errors_escape(self):
        pieces = ["मानः", "कार्यम्", "यदि", "अन्यथा", "यावत्", "प्रत्यर्पय", "मुद्रय", "न",
                  "च", "क", "१", "2.5", '"', "(", ")", "{", "}", ",", ";", "=", "+",
                  "-", "/", "<", "\n", " ", "#", "\\", "\u200d", "\ud800", ":"]
        rng = random.Random(1)
        for _ in range(3000):
            source = " ".join(rng.choice(pieces) for _ in range(rng.randint(1, 25)))
            with self.subTest(source=source):
                try:
                    run(source, max_steps=500)
                except AshError:
                    pass


if __name__ == "__main__":
    unittest.main()
