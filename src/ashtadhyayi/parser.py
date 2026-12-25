"""Recursive descent parser. The grammar is in docs/LANGUAGE_SPEC.md."""

from . import ast_nodes as ast
from .errors import AshSyntaxError
from .lexer import Token, tokenize

COMPARISONS = ("==", "!=", "<", "<=", ">", ">=")


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.position = 0
        self.function_depth = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.position]

    def advance(self) -> Token:
        token = self.current
        if token.kind != "EOF":
            self.position += 1
        return token

    def match(self, *kinds: str) -> Token | None:
        return self.advance() if self.current.kind in kinds else None

    def error(self, message: str) -> AshSyntaxError:
        token = self.current
        found = {"EOF": "end of file", "NEWLINE": "end of line"}.get(
            token.kind, f"'{token.value}'")
        return AshSyntaxError(f"{message}, found {found}", token.line, token.column)

    def expect(self, kind: str, message: str) -> Token:
        if self.current.kind != kind:
            raise self.error(message)
        return self.advance()

    def skip_separators(self) -> None:
        while self.match("NEWLINE", ";"):
            pass

    def skip_newlines(self) -> None:
        while self.match("NEWLINE"):
            pass

    def end_statement(self) -> None:
        if self.current.kind not in ("NEWLINE", ";", "}", "EOF"):
            raise self.error("expected a new line or ';' after statement")

    def parse(self) -> ast.Program:
        self.skip_separators()
        name = None
        if self.match("कार्यक्रमः"):
            name = self.expect("IDENT", "expected a program name").value
            self.end_statement()
        statements = []
        self.skip_separators()
        while self.current.kind != "EOF":
            statements.append(self.statement())
            self.skip_separators()
        return ast.Program(1, 1, name, tuple(statements))

    def statement(self) -> ast.Node:
        token = self.current
        where = (token.line, token.column)
        if self.match("यदि"):
            return self.if_statement(where)
        if self.match("यावत्"):
            condition = self.condition()
            return ast.While(*where, condition, self.block())
        if self.match("कार्यम्"):
            return self.function(where)

        if self.match("मानः"):
            name = self.expect("IDENT", "expected a variable name").value
            self.expect("=", "expected '=' after variable name")
            node: ast.Node = ast.VarDecl(*where, name, self.expression())
        elif self.match("मुद्रय"):
            self.expect("(", "expected '(' after मुद्रय")
            node = ast.Print(*where, self.arguments())
        elif self.match("प्रत्यर्पय"):
            if not self.function_depth:
                raise AshSyntaxError("प्रत्यर्पय is only allowed inside a function", *where)
            value = None
            if self.current.kind not in ("NEWLINE", ";", "}", "EOF"):
                value = self.expression()
            node = ast.Return(*where, value)
        else:
            expression = self.expression()
            if self.current.kind == "=":
                if not isinstance(expression, ast.Name):
                    raise self.error("only a variable name can be assigned to")
                self.advance()
                node = ast.Assign(*where, expression.name, self.expression())
            else:
                node = ast.ExprStatement(*where, expression)
        self.end_statement()
        return node

    def condition(self) -> ast.Node:
        self.expect("(", "expected '(' before condition")
        expression = self.expression()
        self.expect(")", "expected ')' after condition")
        return expression

    def block(self) -> ast.Block:
        self.skip_newlines()
        opening = self.expect("{", "expected '{'")
        statements = []
        self.skip_separators()
        while self.current.kind not in ("}", "EOF"):
            statements.append(self.statement())
            self.skip_separators()
        self.expect("}", f"expected '}}' to close block opened on line {opening.line}")
        return ast.Block(opening.line, opening.column, tuple(statements))

    def if_statement(self, where: tuple[int, int]) -> ast.If:
        condition = self.condition()
        then_branch = self.block()
        saved = self.position
        self.skip_newlines()
        else_branch: ast.Node | None = None
        if self.match("अन्यथा"):
            token = self.current
            if self.match("यदि"):
                else_branch = self.if_statement((token.line, token.column))
            else:
                else_branch = self.block()
        else:
            self.position = saved
        return ast.If(*where, condition, then_branch, else_branch)

    def function(self, where: tuple[int, int]) -> ast.Function:
        name = self.expect("IDENT", "expected a function name").value
        self.expect("(", "expected '(' after function name")
        parameters: list[str] = []
        while self.current.kind != ")":
            token = self.expect("IDENT", "expected a parameter name")
            if token.value in parameters:
                raise AshSyntaxError(f"duplicate parameter '{token.value}'",
                                     token.line, token.column)
            parameters.append(token.value)
            if not self.match(","):
                break
        self.expect(")", "expected ')' after parameters")
        self.function_depth += 1
        body = self.block()
        self.function_depth -= 1
        return ast.Function(*where, name, tuple(parameters), body)

    def arguments(self) -> tuple[ast.Node, ...]:
        """Parse arguments up to ')'; the '(' is already consumed."""
        arguments: list[ast.Node] = []
        while self.current.kind != ")":
            arguments.append(self.expression())
            if not self.match(","):
                break
        self.expect(")", "expected ')' after arguments")
        return tuple(arguments)

    # Expressions, lowest precedence first.
    def expression(self) -> ast.Node:
        return self.left_associative(("वा",), self.and_expression)

    def and_expression(self) -> ast.Node:
        return self.left_associative(("च",), self.not_expression)

    def not_expression(self) -> ast.Node:
        token = self.match("न")
        if token:
            return ast.Unary(token.line, token.column, "न", self.not_expression())
        return self.comparison()

    def comparison(self) -> ast.Node:
        left = self.additive()
        token = self.match(*COMPARISONS)
        if token:
            left = ast.Binary(token.line, token.column, token.kind, left, self.additive())
            if self.current.kind in COMPARISONS:
                raise self.error("comparisons cannot be chained; use च")
        return left

    def additive(self) -> ast.Node:
        return self.left_associative(("+", "-"), self.term)

    def term(self) -> ast.Node:
        return self.left_associative(("*", "/", "%"), self.unary)

    def left_associative(self, operators, operand) -> ast.Node:
        left = operand()
        while token := self.match(*operators):
            left = ast.Binary(token.line, token.column, token.kind, left, operand())
        return left

    def unary(self) -> ast.Node:
        token = self.match("-")
        if token:
            return ast.Unary(token.line, token.column, "-", self.unary())
        return self.call()

    def call(self) -> ast.Node:
        node = self.primary()
        while token := self.match("("):
            node = ast.Call(token.line, token.column, node, self.arguments())
        return node

    def primary(self) -> ast.Node:
        token = self.current
        where = (token.line, token.column)
        if self.match("NUMBER", "STRING"):
            return ast.Literal(*where, token.value)
        constants = {"सत्यम्": True, "असत्यम्": False, "रिक्तम्": None}
        if token.kind in constants:
            self.advance()
            return ast.Literal(*where, constants[token.kind])
        if self.match("IDENT"):
            return ast.Name(*where, token.value)
        if self.match("("):
            expression = self.expression()
            self.expect(")", "expected ')'")
            return expression
        raise self.error("expected an expression")


def parse(source: str) -> ast.Program:
    parser = Parser(tokenize(source))
    try:
        return parser.parse()
    except RecursionError:
        token = parser.current
        raise AshSyntaxError("code is nested too deeply",
                             token.line, token.column) from None
