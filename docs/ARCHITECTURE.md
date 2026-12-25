# Architecture

```
source -> lexer.py -> tokens -> parser.py -> AST (ast_nodes.py) -> interpreter.py
                                             \-> semantic.py (warnings)
```

- **Lexer**: classifies characters by Unicode category; normalises identifiers to NFC.
- **Parser**: recursive descent; no evaluation.
- **AST**: immutable dataclasses carrying line and column.
- **Interpreter**: tree-walking, lexical scopes; no `eval()` or `exec()`.
- **Errors**: `AshSyntaxError` and `AshRuntimeError`, both with positions.

Keywords live in the lexer and the parser only, so the interpreter does not depend
on the surface language.
