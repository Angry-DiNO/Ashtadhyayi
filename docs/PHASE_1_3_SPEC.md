# Phase 1.3 specification: core language expansion

**Status: proposal. Nothing here works yet.** All names are design decisions,
not Paninian rules.

## 1. Compatibility rule
- New functions are **built-ins, not keywords**. They live in a scope outside the
  program, so a user's own variable or function with the same name wins.
- New statement words (विरम, अनुवर्त, प्रत्येक) are **contextual**: special only
  in the exact form below, ordinary names everywhere else.

## 2. Names

| Meaning | Proposed | Alternative |
|---|---|---|
| read input | `पृच्छ(प्रश्न)` | इनपुट |
| text to number | `संख्या_में(पाठ)` | |
| value to text | `पाठ_में(मान)` | |
| is it a number? | `संख्या_है(पाठ)` | |
| length | `लम्बाई(x)` | |
| integer division | `भागफल(क, ख)` | operator `//` |
| append | `योजय(सूची, मान)` | जोड़ो |
| remove at index | `अपनय(सूची, क्रमांक)` | हटाओ |
| find, -1 if absent | `स्थान(x, मान)` | |
| split | `विभाजय(पाठ, विभाजक)` | |
| join | `संयोजय(सूची, विभाजक)` | |
| trim spaces | `शोधय(पाठ)` | |
| break | `विरम` | तोड़ |
| continue | `अनुवर्त` | जारी |
| for each | `प्रत्येक (क में सूची) { }` | |

Proposed names avoid nukta letters. ड़ can be typed as one code point or two;
the lexer normalises both to two, so any future keyword or built-in containing a
nukta must be stored in that form or it will never match.

## 3. Input and conversion
- `पृच्छ(प्रश्न)` shows the prompt without a newline and returns one line of text,
  without the line ending. The prompt is optional.
- End of input, input that is not UTF-8, or a line over 1,000,000 characters is a
  runtime error at the call.
- `संख्या_में` accepts an optional `-`, digits of one script, an optional decimal
  part, and surrounding spaces. It rejects `1e5`, `inf`, `nan`, `1_000`, mixed
  scripts and empty text. A number argument is returned unchanged.
- `संख्या_है(पाठ)` is true exactly when `संख्या_में` would succeed.
- `पाठ_में` gives the same text that `मुद्रय` prints.

## 4. Strings
- Length and indexing count **aksharas** (what a reader sees as one letter), not
  code points: नमस्ते is न, म, स्ते, so its length is 3.
- Akshara here: a character plus its combining marks; a virama also joins the
  next consonant (ZWJ/ZWNJ between them included). This is this language's own
  rule, implemented in one place so every Python version agrees.
- `पाठ[०]` is the first akshara. Strings cannot be changed in place.
- `+` still joins two strings only. `विभाजय` needs a non-empty separator.
  `संयोजय` needs a list of strings.

## 5. Control flow
- `विरम` and `अनुवर्त`, alone as a statement inside a loop, leave or restart the
  nearest loop. They cannot cross a function boundary. Elsewhere they are names.
- `भागफल` rounds down, so `भागफल(क, ख) * ख + क % ख == क`. Two integers give an
  integer. Zero divisor: `division by zero`; for `%`, `modulo by zero`.
- `/` and `%` keep their current results.

## 6. Lists
    मानः फल = ["आम", "केला"]
    फल[१] = "सेब"
    योजय(फल, "अंगूर")
    मानः हटाया = अपनय(फल, ०)

- Indexes start at 0. An index must be an integer from 0 to length - 1; negative
  and decimal indexes are errors.
- Lists are shared by reference: assigning a list to a second name does not copy it.
- `==` compares contents using the language's own rule (`[सत्यम्] != [१]`).
- Strings inside a printed list are quoted: `["आम", 2]`. A list containing itself
  prints `[...]` at that point.
- `प्रत्येक` walks a copy of the list (or the aksharas of a string) taken when the
  loop starts. The loop name is new for each pass and local to the body.
- A trailing comma is allowed. Newlines inside `[ ]` are ignored.

## 7. Grammar additions
    postfix   = primary { "(" [ args ] ")" | "[" expr "]" }
    primary   = ... | "[" [ args ] "]"
    statement = ... | postfix "[" expr "]" "=" expr TERM
              | "विरम" TERM | "अनुवर्त" TERM
              | "प्रत्येक" "(" NAME "में" expr ")" block

## 8. Semantic analysis
Built-in names count as declared. New warnings: wrong argument count for a
built-in that is not shadowed. A bare विरम or अनुवर्त outside a loop, with no
variable of that name, warns that it only works inside a loop, and the runtime
error for it says the same.

## 9. Safety limits
| Limit | Value |
|---|---|
| list length | 100,000 |
| list elements created in one run | 1,000,000 |
| nesting depth when printing or comparing | 100 |
| printed or converted text | 1,000,000 characters |

Built-ins that walk data count steps per element, so `--max-steps` still applies.
No Python exception may reach the user.

## 10. Backward compatibility risks
1. A program with a variable named विरम or अनुवर्त that uses it **alone on a line
   inside a loop** would change from doing nothing to controlling the loop.
2. An undefined name that matches a built-in now refers to the built-in.
3. The message for `% 0` changes from "division by zero" to "modulo by zero".
4. `[` changes from a lexical error to valid syntax.
5. Library callers gain an optional `read=` argument to `run_source`.

## 11. Implementation order
1. built-in scope, `भागफल`, conversions  2. `पृच्छ`  3. `विरम`, `अनुवर्त`
4. lists and indexing  5. strings  6. `प्रत्येक`, docs

Each step ships with its tests. The pending tests are in `tests/test_phase_1_3.py`
and the proposed programs in `docs/proposals/phase_1_3/`.

## Not in this phase
Maps, slicing, files, modules, try/catch, `+=`, static types.
