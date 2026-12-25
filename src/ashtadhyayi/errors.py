"""Errors reported to the author of an .ash program."""


class AshError(Exception):
    """Base error. Line and column are 1-based; columns count code points."""

    kind = "error"

    def __init__(self, message: str, line: int, column: int) -> None:
        super().__init__(f"line {line}, column {column}: {message}")
        self.message = message
        self.line = line
        self.column = column


class AshSyntaxError(AshError):
    kind = "syntax error"


class AshSemanticError(AshError):
    """A semantic warning promoted to an error by strict mode."""

    kind = "semantic error"


class AshRuntimeError(AshError):
    kind = "runtime error"
