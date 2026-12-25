"""Turns source text into tokens.

Identifiers are classified by Unicode general category, not by code point
ranges, so vowel signs, virama, anusvara and visarga need no special cases.
"""

import unicodedata
from dataclasses import dataclass

from .errors import AshSyntaxError

KEYWORDS = frozenset({
    "कार्यक्रमः", "मानः", "मुद्रय", "यदि", "अन्यथा", "यावत्",
    "कार्यम्", "प्रत्यर्पय", "सत्यम्", "असत्यम्", "रिक्तम्", "च", "वा", "न",
})

# Longest operators first, so that "==" is not read as "=" "=".
SYMBOLS = ("==", "!=", "<=", ">=", "+", "-", "*", "/", "%", "<", ">",
           "=", "(", ")", "{", "}", ",", ";")

DIGIT_SETS = ("0123456789", "०१२३४५६७८९")
ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}


@dataclass(frozen=True)
class Token:
    # "NUMBER", "STRING", "IDENT", "NEWLINE", "EOF", a keyword or a symbol
    kind: str
    value: object
    line: int
    column: int


def _is_identifier_start(char: str) -> bool:
    return char == "_" or unicodedata.category(char).startswith("L")


def _is_identifier_part(char: str) -> bool:
    return char == "_" or unicodedata.category(char)[0] in "LM" or _is_digit(char)


def _is_digit(char: str) -> bool:
    return any(char in digits for digits in DIGIT_SETS)


def tokenize(source: str) -> list[Token]:
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    tokens: list[Token] = []
    pos, line, column, depth = 0, 1, 1, 0
    length = len(source)

    def peek(offset: int = 0) -> str:
        index = pos + offset
        return source[index] if index < length else ""

    def advance() -> str:
        nonlocal pos, line, column
        char = source[pos]
        pos += 1
        if char == "\n":
            line, column = line + 1, 1
        else:
            column += 1
        return char

    while pos < length:
        char, start_line, start_column = peek(), line, column

        def emit(kind: str, value: object = None) -> None:
            tokens.append(Token(kind, value, start_line, start_column))

        def fail(message: str) -> AshSyntaxError:
            return AshSyntaxError(message, start_line, start_column)

        if char in " \t":
            advance()
        elif char == "\n":
            advance()
            if depth == 0:  # line breaks inside parentheses are ignored
                emit("NEWLINE")
        elif char == "#":
            while peek() not in ("", "\n"):
                advance()
        elif char == '"':
            advance()
            parts: list[str] = []
            while True:
                if peek() in ("", "\n"):
                    raise fail("unterminated string")
                current = advance()
                if current == '"':
                    break
                if current == "\\":
                    if peek() not in ESCAPES:
                        raise AshSyntaxError(
                            "unknown escape sequence", line, column - 1)
                    current = ESCAPES[advance()]
                parts.append(current)
            emit("STRING", "".join(parts))
        elif _is_digit(char):
            digits = next(d for d in DIGIT_SETS if char in d)
            text = ""
            while peek() and peek() in digits:
                text += str(digits.index(advance()))
            is_float = peek() == "." and peek(1) != "" and peek(1) in digits
            if is_float:
                advance()
                text += "."
                while peek() and peek() in digits:
                    text += str(digits.index(advance()))
            if peek() and (_is_identifier_part(peek()) or peek() == "."):
                raise fail("malformed number (do not mix digit scripts, "
                           "or join a number to a name)")
            try:
                number = float(text) if is_float else int(text)
            except ValueError:
                raise fail("number literal is too long") from None
            if number == float("inf"):
                raise fail("number literal is too large")
            emit("NUMBER", number)
        elif _is_identifier_start(char):
            text = ""
            while peek() and _is_identifier_part(peek()):
                text += advance()
            # NFC makes canonically equivalent spellings the same name.
            name = unicodedata.normalize("NFC", text)
            emit(name if name in KEYWORDS else "IDENT", name)
        else:
            symbol = next((s for s in SYMBOLS if source.startswith(s, pos)), None)
            if symbol is None:
                if char == ":":
                    raise fail("unexpected ':' (to type a visarga use 'ः', U+0903)")
                if unicodedata.category(char) == "Cf":
                    raise fail(f"invisible character U+{ord(char):04X} "
                               f"({unicodedata.name(char, 'unnamed')}) is not allowed here")
                raise fail(f"unexpected character U+{ord(char):04X} "
                           f"({unicodedata.name(char, 'unnamed')})")
            for _ in symbol:
                advance()
            if symbol == "(":
                depth += 1
            elif symbol == ")":
                depth = max(0, depth - 1)
            emit(symbol, symbol)

    tokens.append(Token("EOF", None, line, column))
    return tokens
