# Ashtadhyayi (अष्टाध्यायी)

An experimental programming language inspired by Pāṇini's grammar, the *Aṣṭādhyāyī*.

**Status: early prototype (0.1.0).** This is a small interpreter with Devanagari
syntax. It is **not** a Paninian compiler: it does not yet implement any Paninian
rule or derivation mechanism.

## Vision

A general-purpose language with its own specification, compiler and runtime, type
system, modules, standard library and tools, whose design is informed by careful
study of how Pāṇini organised a rule system.

## What works today

- UTF-8 `.ash` files, Devanagari identifiers and keywords
- Devanagari and ASCII numerals; integers, floats, strings, booleans, null
- Variables, block scope, arithmetic, comparison and logical operators
- Print, if / else-if / else, while
- Functions with parameters, return values, recursion and closures
- Errors with line and column

New here? Start with [Getting Started (Hindi and English)](docs/GETTING_STARTED.md).

## Install and run

Needs Python 3.10+. No runtime dependencies.

```bash
git clone https://github.com/Angry-DiNO/Ashtadhyayi.git
cd Ashtadhyayi
python -m pip install .
ashtadhyayi examples/hello.ash
```

Without installing: `PYTHONPATH=src python -m ashtadhyayi examples/hello.ash`

Tests: `python -m unittest discover -s tests`

## Warnings and strict mode

Before running, the program is checked for undefined names, use before
declaration and duplicate declarations. By default these are warnings on stderr
and the program still runs. To treat them as errors and run nothing:

```bash
ashtadhyayi --strict program.ash
```

From Python: `run_source(source, strict=True)`. In the default mode, pass
`on_warning=` to receive the warnings.

## Runtime limits

| Limit | Default | Change with |
|---|---|---|
| Executed steps | 10,000,000 | `--max-steps N` (0 = no limit) |
| Call depth | 200 | `--max-depth N` |
| String length | 1,000,000 characters | fixed |
| Integer size | 100,000 bits | fixed |

A very high `--max-depth` still stops at Python's own recursion limit, with a
language error. See [SECURITY.md](SECURITY.md).

## Syntax

```
कार्यक्रमः प्रथमः

मानः संख्या = १२

कार्यम् दुगुना(क) {
    प्रत्यर्पय क * २
}

यदि (दुगुना(संख्या) > २०) {
    मुद्रय("बड़ी संख्या")
} अन्यथा {
    मुद्रय("छोटी संख्या")
}
```

The full definition is in [docs/LANGUAGE_SPEC.md](docs/LANGUAGE_SPEC.md).

## Research versus prototype

The keywords are Sanskrit or Hindi words chosen by this project. Using them does
**not** make a construct Paninian. [docs/PANINIAN_RESEARCH.md](docs/PANINIAN_RESEARCH.md)
keeps grammar facts, computational interpretations and our design choices apart,
and records what has and has not been checked.

## Roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md). No licence has been chosen yet.
