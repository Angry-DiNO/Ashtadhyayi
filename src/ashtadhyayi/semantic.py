"""Static scope checks. Finds problems without running the program.

Scoping mirrors the interpreter: each if/while block and each function call
gets its own scope. A function may use an outer name declared later, because
only the time of the call matters. The walk uses an explicit stack, so long
expressions cannot overflow Python's recursion limit.
"""

from dataclasses import dataclass

from . import ast_nodes as ast


@dataclass(frozen=True)
class SemanticWarning:
    message: str
    line: int
    column: int


class _Scope:
    def __init__(self, parent: "_Scope | None", statements: tuple[ast.Node, ...],
                 parameters: tuple[str, ...] = (), is_function: bool = False) -> None:
        self.parent = parent
        self.is_function = is_function
        self.declared = set(parameters)  # declared so far
        self.eventual = set(parameters) | {  # declared anywhere in this block
            s.name for s in statements if isinstance(s, (ast.VarDecl, ast.Function))
        }


def _lookup(scope: _Scope | None, name: str) -> str:
    """Return 'ok', 'early' or 'missing'."""
    outside_function = False
    early = False
    while scope is not None:
        if name in (scope.eventual if outside_function else scope.declared):
            return "ok"
        early = early or (not outside_function and name in scope.eventual)
        outside_function = outside_function or scope.is_function
        scope = scope.parent
    return "early" if early else "missing"


def analyze(program: ast.Program) -> list[SemanticWarning]:
    """Return all warnings, ordered by position."""
    found: list[SemanticWarning] = []
    elsewhere: set[str] = set()  # every name declared anywhere
    uses: list[tuple[str, ast.Node]] = []
    root = _Scope(None, program.statements)
    stack: list = [(s, root) for s in reversed(program.statements)]

    def warn(node: ast.Node, message: str) -> None:
        found.append(SemanticWarning(message, node.line, node.column))

    def declare(name: str, node: ast.Node, scope: _Scope) -> None:
        if name in scope.declared:
            warn(node, f"'{name}' is already declared in this block")
        scope.declared.add(name)
        elsewhere.add(name)

    def use(name: str, node: ast.Node, scope: _Scope) -> None:
        status = _lookup(scope, name)
        if status == "early":
            warn(node, f"'{name}' is used before it is declared")
        elif status == "missing":
            uses.append((name, node))

    def push(items, scope: _Scope) -> None:
        stack.extend((item, scope) for item in reversed(items))

    while stack:
        node, scope = stack.pop()
        if isinstance(node, tuple):  # deferred action after a sub-expression
            kind, target = node
            if kind == "declare":
                declare(target.name, target, scope)
            else:
                use(target.name, target, scope)
        elif isinstance(node, ast.VarDecl):
            push([node.value, ("declare", node)], scope)
        elif isinstance(node, ast.Assign):
            push([node.value, ("use", node)], scope)
        elif isinstance(node, ast.Name):
            use(node.name, node, scope)
        elif isinstance(node, ast.Print):
            push(node.arguments, scope)
        elif isinstance(node, ast.ExprStatement):
            push([node.expression], scope)
        elif isinstance(node, ast.Return):
            if node.value is not None:
                push([node.value], scope)
        elif isinstance(node, ast.Unary):
            push([node.operand], scope)
        elif isinstance(node, ast.Binary):
            push([node.left, node.right], scope)
        elif isinstance(node, ast.Call):
            push([node.callee, *node.arguments], scope)
        elif isinstance(node, ast.Block):
            push(node.statements, _Scope(scope, node.statements))
        elif isinstance(node, ast.If):
            branches = [] if node.else_branch is None else [node.else_branch]
            push([node.condition, node.then_branch, *branches], scope)
        elif isinstance(node, ast.While):
            push([node.condition, node.body], scope)
        elif isinstance(node, ast.Function):
            declare(node.name, node, scope)
            body = node.body.statements
            push(body, _Scope(scope, body, node.parameters, is_function=True))

    for name, node in uses:
        if name in elsewhere:
            warn(node, f"'{name}' is not visible here; it is declared in another block")
        else:
            warn(node, f"undefined variable '{name}'")
    return sorted(found, key=lambda w: (w.line, w.column))
