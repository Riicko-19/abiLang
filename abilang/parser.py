"""
AbiLang Parser — Builds an AST from a token stream.

Consumes the flat list of Tokens produced by the Lexer and builds
a tree of AST nodes (defined in abilang.ast_nodes).

The grammar implemented here is:

    program         → statement* EOF
    statement       → var_decl | flex | if_stmt | while_stmt
                    | func_decl | return_stmt
    var_decl        → COOK IDENTIFIER = expression
    flex            → FLEX expression
    if_stmt         → BET expression block
                      (HOLDUP expression block)*
                      (NAH block)?
                      FRFR
    while_stmt      → LOCKIN expression block GG
    func_decl       → CHEF IDENTIFIER ( params? ) block DONE
    return_stmt     → SERVE expression
    block           → statement*  (until stop token)

    expression      → comparison
    comparison      → additive ( ( == | != | > | < | >= | <= ) additive )*
    additive        → multiplicative ( ( + | - ) multiplicative )*
    multiplicative  → primary ( ( * | / ) primary )*
    primary         → NUMBER | STRING | W | L | IDENTIFIER ( call )?
                    | CHAT ( expression? )
    call            → ( arguments? )
    arguments       → expression ( , expression )*
"""

from abilang.lexer import Token, TokenType
from abilang.errors import FahError
from abilang.ast_nodes import (
    BinaryExpression,
    BooleanLiteral,
    ChatInput,
    FlexStatement,
    FunctionCall,
    FunctionDeclaration,
    IfStatement,
    NumberLiteral,
    Program,
    ReturnStatement,
    StringLiteral,
    VariableDeclaration,
    VariableReference,
    WhileStatement,
)


class Parser:
    """
    Recursive-descent parser for AbiLang.

    Usage::

        ast = Parser(tokens).parse()
    """

    def __init__(self, tokens: list[Token]):
        self.tokens   = tokens
        self.position = 0

    # ------------------------------------------------------------------
    # Cursor helpers
    # ------------------------------------------------------------------

    def _current(self) -> Token:
        return self.tokens[self.position]

    def _consume(self, expected: TokenType) -> Token:
        """
        Assert that the current token has the expected type, then advance.
        Raises FahError with a clear message if the token doesn't match.
        """
        token = self._current()
        if token.type != expected:
            raise FahError(
                f"Expected {expected.value!r} but got {token.type.value!r} "
                f"on line {token.line}."
            )
        self.position += 1
        return token

    def _advance(self) -> Token:
        """Consume and return the current token unconditionally."""
        token = self._current()
        self.position += 1
        return token

    # ------------------------------------------------------------------
    # Statement parsers
    # ------------------------------------------------------------------

    def parse(self) -> Program:
        """Parse the entire token stream and return the root Program node."""
        statements = []
        while self._current().type != TokenType.EOF:
            statements.append(self._parse_statement())
        return Program(statements)

    def _parse_statement(self):
        tt = self._current().type

        if tt == TokenType.COOK:
            return self._parse_variable_declaration()
        if tt == TokenType.FLEX:
            return self._parse_flex_statement()
        if tt == TokenType.BET:
            return self._parse_if_statement()
        if tt == TokenType.LOCKIN:
            return self._parse_while_statement()
        if tt == TokenType.CHEF:
            return self._parse_function_declaration()
        if tt == TokenType.SERVE:
            return self._parse_return_statement()

        # Standalone function call used as a statement, e.g.  greet()
        if tt == TokenType.IDENTIFIER:
            name = self._advance().value
            if self._current().type == TokenType.LPAREN:
                return self._finish_function_call(name)
            raise FahError(
                f"Bare identifier '{name}' on line {self._current().line}. "
                f"Did you mean to call a function?"
            )

        raise FahError(
            f"Unexpected token {self._current().type.value!r} "
            f"on line {self._current().line}."
        )

    def _parse_variable_declaration(self) -> VariableDeclaration:
        self._consume(TokenType.COOK)
        name = self._consume(TokenType.IDENTIFIER).value
        self._consume(TokenType.ASSIGN)
        return VariableDeclaration(name, self._parse_expression())

    def _parse_flex_statement(self) -> FlexStatement:
        self._consume(TokenType.FLEX)
        return FlexStatement(self._parse_expression())

    def _parse_if_statement(self) -> IfStatement:
        self._consume(TokenType.BET)
        condition   = self._parse_expression()
        then_branch = self._parse_block_until(
            (TokenType.HOLDUP, TokenType.NAH, TokenType.FRFR)
        )

        elif_branches = []
        while self._current().type == TokenType.HOLDUP:
            self._consume(TokenType.HOLDUP)
            elif_condition = self._parse_expression()
            elif_body      = self._parse_block_until(
                (TokenType.HOLDUP, TokenType.NAH, TokenType.FRFR)
            )
            elif_branches.append((elif_condition, elif_body))

        else_branch = []
        if self._current().type == TokenType.NAH:
            self._consume(TokenType.NAH)
            else_branch = self._parse_block_until((TokenType.FRFR,))

        self._consume(TokenType.FRFR)
        return IfStatement(condition, then_branch, elif_branches, else_branch)

    def _parse_while_statement(self) -> WhileStatement:
        self._consume(TokenType.LOCKIN)
        condition = self._parse_expression()
        body      = self._parse_block_until((TokenType.GG,))
        self._consume(TokenType.GG)
        return WhileStatement(condition, body)

    def _parse_function_declaration(self) -> FunctionDeclaration:
        self._consume(TokenType.CHEF)
        name = self._consume(TokenType.IDENTIFIER).value
        self._consume(TokenType.LPAREN)

        parameters = []
        if self._current().type != TokenType.RPAREN:
            parameters.append(self._consume(TokenType.IDENTIFIER).value)
            while self._current().type == TokenType.COMMA:
                self._consume(TokenType.COMMA)
                parameters.append(self._consume(TokenType.IDENTIFIER).value)

        self._consume(TokenType.RPAREN)
        body = self._parse_block_until((TokenType.DONE,))
        self._consume(TokenType.DONE)
        return FunctionDeclaration(name, parameters, body)

    def _parse_return_statement(self) -> ReturnStatement:
        self._consume(TokenType.SERVE)
        return ReturnStatement(self._parse_expression())

    def _parse_block_until(self, stop_types: tuple) -> list:
        """Parse statements until we see one of the stop tokens (or EOF)."""
        statements = []
        while self._current().type not in stop_types:
            if self._current().type == TokenType.EOF:
                raise FahError(
                    f"Unexpected end of file — did you forget a closing keyword?"
                )
            statements.append(self._parse_statement())
        return statements

    # ------------------------------------------------------------------
    # Expression parsers  (precedence climb)
    # ------------------------------------------------------------------

    def _parse_expression(self):
        return self._parse_comparison()

    def _parse_comparison(self):
        left = self._parse_additive()
        COMPARISON_OPS = {
            TokenType.EQUAL,
            TokenType.NOT_EQUAL,
            TokenType.GREATER,
            TokenType.LESS,
            TokenType.GREATER_EQUAL,
            TokenType.LESS_EQUAL,
        }
        while self._current().type in COMPARISON_OPS:
            operator = self._advance().type.value
            right    = self._parse_additive()
            left     = BinaryExpression(left, operator, right)
        return left

    def _parse_additive(self):
        left = self._parse_multiplicative()
        while self._current().type in (TokenType.PLUS, TokenType.MINUS):
            operator = self._advance().type.value
            right    = self._parse_multiplicative()
            left     = BinaryExpression(left, operator, right)
        return left

    def _parse_multiplicative(self):
        left = self._parse_primary()
        while self._current().type in (TokenType.MULTIPLY, TokenType.DIVIDE):
            operator = self._advance().type.value
            right    = self._parse_primary()
            left     = BinaryExpression(left, operator, right)
        return left

    def _parse_primary(self):
        token = self._current()

        if token.type == TokenType.NUMBER:
            self._advance()
            return NumberLiteral(token.value)

        if token.type == TokenType.STRING:
            self._advance()
            return StringLiteral(token.value)

        if token.type == TokenType.TRUE:
            self._advance()
            return BooleanLiteral(True)

        if token.type == TokenType.FALSE:
            self._advance()
            return BooleanLiteral(False)

        if token.type == TokenType.CHAT:
            return self._parse_chat_input()

        if token.type == TokenType.IDENTIFIER:
            self._advance()
            if self._current().type == TokenType.LPAREN:
                return self._finish_function_call(token.value)
            return VariableReference(token.value)

        raise FahError(
            f"Expected an expression but got {token.type.value!r} "
            f"on line {token.line}."
        )

    def _parse_chat_input(self) -> ChatInput:
        self._consume(TokenType.CHAT)
        self._consume(TokenType.LPAREN)
        prompt = None
        if self._current().type != TokenType.RPAREN:
            prompt = self._parse_expression()
        self._consume(TokenType.RPAREN)
        return ChatInput(prompt)

    def _finish_function_call(self, name: str) -> FunctionCall:
        self._consume(TokenType.LPAREN)
        arguments = []
        if self._current().type != TokenType.RPAREN:
            arguments.append(self._parse_expression())
            while self._current().type == TokenType.COMMA:
                self._consume(TokenType.COMMA)
                arguments.append(self._parse_expression())
        self._consume(TokenType.RPAREN)
        return FunctionCall(name, arguments)
