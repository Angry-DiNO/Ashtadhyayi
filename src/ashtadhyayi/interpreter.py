"""Tree-walking interpreter. It never uses Python's eval() or exec()."""

import operator
import sys
from collections.abc import Callable
from dataclasses import dataclass

from . import ast_nodes as ast
from .errors import AshRuntimeError, AshSemanticError
from .parser import parse
from .semantic import SemanticWarning, analyze

MAX_CALL_DEPTH = 200
MAX_STEPS = 10_000_000
MAX_STRING_LENGTH = 1_000_000
MAX_INTEGER_BITS = 100_000

ARITHMETIC = {"+": operator.add, "-": operator.sub, "*": operator.mul,
              "/": operator.truediv, "%": operator.mod}
ORDERING = {"<": operator.lt, "<=": operator.le,
            ">": operator.gt, ">=": operator.ge}


class Scope:
    def __init__(self, parent: "Scope | None" = None) -> None:
        self.values: dict[str, object] = {}
        self.parent = parent

    def declare(self, name: str, value: object, node: ast.Node) -> None:
        if name in self.values:
            raise AshRuntimeError(f"'{name}' is already declared in this block",
                                  node.line, node.column)
        self.values[name] = value

    def find(self, name: str, node: ast.Node) -> "Scope":
        scope: Scope | None = self
        while scope is not None:
            if name in scope.values:
                return scope
            scope = scope.parent
        raise AshRuntimeError(f"undefined variable '{name}'", node.line, node.column)


@dataclass(eq=False)
class UserFunction:
    declaration: ast.Function
    closure: Scope


class _Return(Exception):
    def __init__(self, value: object) -> None:
        self.value = value


def format_value(value: object) -> str:
    if value is None:
        return "रिक्तम्"
    if isinstance(value, bool):
        return "सत्यम्" if value else "असत्यम्"
    if isinstance(value, UserFunction):
        return f"<कार्यम् {value.declaration.name}>"
    return str(value)


def _is_number(value: object) -> bool:
    # bool is a subclass of int in Python, but not a number in Ashtadhyayi.
    return type(value) in (int, float)


class Interpreter:
    def __init__(self, write: Callable[[str], None] | None = None,
                 max_steps: int = MAX_STEPS, max_depth: int = MAX_CALL_DEPTH) -> None:
        self.max_steps = max_steps  # 0 means no limit
        self.max_depth = max_depth
        self.steps = 0
        self.write = write or (lambda text: print(text))
        self.globals = Scope()
        self.depth = 0
        self.position = (1, 1)

    def run(self, program: ast.Program) -> None:
        previous_limit = sys.getrecursionlimit()
        sys.setrecursionlimit(max(previous_limit, 5000))
        self.steps = 0
        try:
            for statement in program.statements:
                self.execute(statement, self.globals)
        except RecursionError:
            raise AshRuntimeError("expression or call nesting is too deep",
                                  *self.position) from None
        except MemoryError:
            raise AshRuntimeError("out of memory", *self.position) from None
        finally:
            sys.setrecursionlimit(previous_limit)
            self.depth = 0

    def step(self, node: ast.Node) -> None:
        self.steps += 1
        if self.max_steps and self.steps > self.max_steps:
            raise AshRuntimeError(f"step limit of {self.max_steps} exceeded "
                                  "(possible infinite loop)", node.line, node.column)

    def execute_block(self, block: ast.Block, scope: Scope) -> None:
        for statement in block.statements:
            self.execute(statement, scope)

    def execute(self, node: ast.Node, scope: Scope) -> None:
        self.position = (node.line, node.column)
        self.step(node)
        if isinstance(node, ast.VarDecl):
            scope.declare(node.name, self.evaluate(node.value, scope), node)
        elif isinstance(node, ast.Assign):
            value = self.evaluate(node.value, scope)
            scope.find(node.name, node).values[node.name] = value
        elif isinstance(node, ast.Print):
            values = [self.evaluate(a, scope) for a in node.arguments]
            try:
                text = " ".join(format_value(v) for v in values)
            except ValueError:
                raise AshRuntimeError("number is too large to print",
                                      node.line, node.column) from None
            self.write(text)
        elif isinstance(node, ast.ExprStatement):
            self.evaluate(node.expression, scope)
        elif isinstance(node, ast.If):
            if self.truth(node.condition, scope):
                self.execute_block(node.then_branch, Scope(scope))
            elif isinstance(node.else_branch, ast.Block):
                self.execute_block(node.else_branch, Scope(scope))
            elif node.else_branch is not None:
                self.execute(node.else_branch, scope)
        elif isinstance(node, ast.While):
            while self.truth(node.condition, scope):
                self.step(node)
                self.execute_block(node.body, Scope(scope))
        elif isinstance(node, ast.Function):
            scope.declare(node.name, UserFunction(node, scope), node)
        elif isinstance(node, ast.Return):
            raise _Return(None if node.value is None
                          else self.evaluate(node.value, scope))
        else:
            raise TypeError(f"unknown statement {type(node).__name__}")

    def truth(self, node: ast.Node, scope: Scope) -> bool:
        value = self.evaluate(node, scope)
        if not isinstance(value, bool):
            raise AshRuntimeError("expected सत्यम् or असत्यम्", node.line, node.column)
        return value

    def evaluate(self, node: ast.Node, scope: Scope) -> object:
        if isinstance(node, ast.Literal):
            return node.value
        if isinstance(node, ast.Name):
            return scope.find(node.name, node).values[node.name]
        if isinstance(node, ast.Unary):
            if node.operator == "न":
                return not self.truth(node.operand, scope)
            value = self.evaluate(node.operand, scope)
            if not _is_number(value):
                raise AshRuntimeError("'-' needs a number", node.line, node.column)
            return -value
        if isinstance(node, ast.Binary):
            return self.binary(node, scope)
        if isinstance(node, ast.Call):
            return self.call(node, scope)
        raise TypeError(f"unknown expression {type(node).__name__}")

    def binary(self, node: ast.Binary, scope: Scope) -> object:
        op = node.operator
        if op == "च":  # short-circuit
            return self.truth(node.left, scope) and self.truth(node.right, scope)
        if op == "वा":
            return self.truth(node.left, scope) or self.truth(node.right, scope)
        left = self.evaluate(node.left, scope)
        right = self.evaluate(node.right, scope)
        numbers = _is_number(left) and _is_number(right)
        strings = isinstance(left, str) and isinstance(right, str)
        if op in ("==", "!="):
            equal = left == right if numbers or type(left) is type(right) else False
            return equal if op == "==" else not equal
        if op in ORDERING:
            if numbers or strings:
                return ORDERING[op](left, right)
        elif numbers or (strings and op == "+"):
            if strings and len(left) + len(right) > MAX_STRING_LENGTH:
                raise AshRuntimeError("string is too long", node.line, node.column)
            try:
                result = ARITHMETIC[op](left, right)
                if type(result) is int and result.bit_length() > MAX_INTEGER_BITS:
                    raise OverflowError
                return result
            except ZeroDivisionError:
                raise AshRuntimeError("division by zero",
                                      node.line, node.column) from None
            except OverflowError:
                raise AshRuntimeError("number is too large",
                                      node.line, node.column) from None
        raise AshRuntimeError(f"'{op}' does not work on these types",
                              node.line, node.column)

    def call(self, node: ast.Call, scope: Scope) -> object:
        function = self.evaluate(node.callee, scope)
        if not isinstance(function, UserFunction):
            raise AshRuntimeError("only a function can be called",
                                  node.line, node.column)
        arguments = [self.evaluate(a, scope) for a in node.arguments]
        declaration = function.declaration
        if len(arguments) != len(declaration.parameters):
            raise AshRuntimeError(
                f"'{declaration.name}' takes {len(declaration.parameters)} "
                f"argument(s), got {len(arguments)}", node.line, node.column)
        if self.depth >= self.max_depth:
            raise AshRuntimeError("maximum call depth exceeded",
                                  node.line, node.column)
        local = Scope(function.closure)
        local.values.update(zip(declaration.parameters, arguments))
        self.depth += 1
        try:
            self.execute_block(declaration.body, local)
        except _Return as result:
            return result.value
        finally:
            self.depth -= 1
        return None


def run_source(source: str, write: Callable[[str], None] | None = None, *,
               strict: bool = False,
               on_warning: Callable[[SemanticWarning], None] | None = None,
               max_steps: int = MAX_STEPS, max_depth: int = MAX_CALL_DEPTH) -> None:
    """Parse, check and run. With strict=True any warning stops the run."""
    program = parse(source)
    warnings = analyze(program)
    if on_warning:
        for warning in warnings:
            on_warning(warning)
    if strict and warnings:
        first = warnings[0]
        raise AshSemanticError(first.message, first.line, first.column)
    Interpreter(write, max_steps, max_depth).run(program)
