# Language specification 0.1

Everything here is a **new programming-language design decision**, not a Paninian rule.

## Source text
- UTF-8, extension `.ash`, optional BOM. LF, CRLF and CR line endings.
- Comments run from `#` to the end of the line.
- Identifiers start with a Unicode letter or `_`, then letters, combining marks,
  digits (Devanagari or ASCII) or `_`. They are compared in NFC form.
- ZWJ and ZWNJ are not allowed in identifiers, to avoid invisible differences.
- Columns are 1-based and count code points, not visual characters. A tab counts as one.

## Keywords
| Keyword | Meaning |
|---|---|
| कार्यक्रमः | optional program header |
| मानः | declare variable |
| मुद्रय | print |
| यदि / अन्यथा | if / else |
| यावत् | while |
| कार्यम् | function |
| प्रत्यर्पय | return |
| सत्यम् / असत्यम् | true / false |
| रिक्तम् | null |
| च / वा / न | and / or / not |

## Grammar
`TERM` is a newline or `;`. It may be omitted before `}` or end of file.
Newlines inside `( )` are ignored.

```
program    = [ "कार्यक्रमः" NAME TERM ] { statement }
statement  = "मानः" NAME "=" expr TERM
           | NAME "=" expr TERM
           | "मुद्रय" "(" [ args ] ")" TERM
           | "प्रत्यर्पय" [ expr ] TERM
           | expr TERM
           | if
           | "यावत्" "(" expr ")" block
           | "कार्यम्" NAME "(" [ params ] ")" block
if         = "यदि" "(" expr ")" block [ "अन्यथा" ( if | block ) ]
block      = "{" { statement } "}"
args       = expr { "," expr } [ "," ]
params     = NAME { "," NAME } [ "," ]
expr       = and { "वा" and }
and        = not { "च" not }
not        = "न" not | comparison
comparison = sum [ ( "==" | "!=" | "<" | "<=" | ">" | ">=" ) sum ]
sum        = term { ( "+" | "-" ) term }
term       = unary { ( "*" | "/" | "%" ) unary }
unary      = "-" unary | call
call       = primary { "(" [ args ] ")" }
primary    = NUMBER | STRING | NAME | "सत्यम्" | "असत्यम्" | "रिक्तम्" | "(" expr ")"
```

## Literals
- Integers (`12`, `१२`) and decimals (`2.5`, `२.५`). One number cannot mix digit scripts.
- Strings use `"`, on one line, with escapes `\n \t \" \\`.

## Semantics
- Conditions and `च वा न` require booleans (no truthiness). `च` and `वा` short-circuit.
- Arithmetic needs numbers; `+` also joins two strings. `/` always gives a float.
  `%` follows Python's sign rule.
- `< <= > >=` compare two numbers or two strings (code point order, not dictionary order).
- `==` never equates different types, except integer and float.
- Each block has its own scope. Assignment changes the nearest declared variable.
- Functions are values and capture their defining scope. A name must be declared
  before the code that uses it runs.
- Call depth is limited to 200 and execution to 10,000,000 steps by default.
  Strings are limited to 1,000,000 characters and integers to 100,000 bits.
- Undefined names, use before declaration and duplicate declarations are
  reported before execution: warnings by default, errors with `--strict`.
- Numbers print with ASCII digits; booleans and null print as their keywords.
