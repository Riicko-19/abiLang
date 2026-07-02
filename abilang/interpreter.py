"""
AbiLang Interpreter — Tree-walk evaluator for the AbiLang AST.

Walks the Program tree produced by the Parser and executes each node.
Maintains a scope stack to handle nested function scopes correctly.

Design decisions
----------------
* Variables live on a scope stack (list of dicts).  Global scope is scopes[0].
* Functions are stored in a flat dict (no closures in v1.0).
* ReturnSignal is a private exception used to implement SERVE (return).
  It is never exposed to the user.
"""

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


class _ReturnSignal(Exception):
    """Internal signal raised by SERVE statements to unwind the call stack."""

    def __init__(self, value):
        self.value = value


class Interpreter:
    """
    Tree-walk interpreter for AbiLang.

    Usage::

        interpreter = Interpreter()
        interpreter.interpret(ast)

    A single Interpreter instance persists state (variables + functions)
    across multiple ``interpret()`` calls, which is useful for the REPL.
    """

    def __init__(self):
        # Stack of variable scopes.  scopes[-1] is the innermost (current) scope.
        self.scopes: list[dict] = [{}]
        # Function registry — name → FunctionDeclaration node.
        self.functions: dict[str, FunctionDeclaration] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def interpret(self, program: Program) -> None:
        """Execute the given Program AST in the current interpreter state."""
        if not isinstance(program, Program):
            raise FahError("Interpreter expected a Program node.")
        self._exec_statements(program.statements)

    # ------------------------------------------------------------------
    # Scope helpers
    # ------------------------------------------------------------------

    def _current_scope(self) -> dict:
        return self.scopes[-1]

    def _lookup_variable(self, name: str):
        """Walk the scope stack from innermost to outermost."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise FahError(f"Undefined variable '{name}'.")

    # ------------------------------------------------------------------
    # Statement execution
    # ------------------------------------------------------------------

    def _exec_statements(self, statements: list) -> None:
        for stmt in statements:
            self._exec(stmt)

    def _exec(self, stmt) -> None:
        if isinstance(stmt, VariableDeclaration):
            self._current_scope()[stmt.name] = self._eval(stmt.value)
            return

        if isinstance(stmt, FlexStatement):
            value = self._eval(stmt.expression)
            # Print booleans as W/L to stay in-language.
            if isinstance(value, bool):
                print("W" if value else "L")
            else:
                print(value)
            return

        if isinstance(stmt, FunctionDeclaration):
            self.functions[stmt.name] = stmt
            return

        if isinstance(stmt, ReturnStatement):
            raise _ReturnSignal(self._eval(stmt.expression))

        if isinstance(stmt, IfStatement):
            if self._eval(stmt.condition):
                self._exec_statements(stmt.then_branch)
                return
            for elif_condition, elif_body in stmt.elif_branches:
                if self._eval(elif_condition):
                    self._exec_statements(elif_body)
                    return
            self._exec_statements(stmt.else_branch)
            return

        if isinstance(stmt, WhileStatement):
            while self._eval(stmt.condition):
                self._exec_statements(stmt.body)
            return

        # Standalone function call as a statement — discard return value.
        if isinstance(stmt, FunctionCall):
            self._call_function(stmt)
            return

        raise FahError(f"Unknown statement type: {type(stmt).__name__}.")

    # ------------------------------------------------------------------
    # Expression evaluation
    # ------------------------------------------------------------------

    def _eval(self, expr):
        if isinstance(expr, NumberLiteral):
            return expr.value

        if isinstance(expr, StringLiteral):
            return expr.value

        if isinstance(expr, BooleanLiteral):
            return expr.value

        if isinstance(expr, VariableReference):
            return self._lookup_variable(expr.name)

        if isinstance(expr, BinaryExpression):
            left  = self._eval(expr.left)
            right = self._eval(expr.right)
            return self._eval_binary(left, expr.operator, right)

        if isinstance(expr, FunctionCall):
            return self._call_function(expr)

        if isinstance(expr, ChatInput):
            prompt = ""
            if expr.prompt is not None:
                prompt = str(self._eval(expr.prompt))
            return input(prompt)

        raise FahError(f"Unknown expression type: {type(expr).__name__}.")

    def _eval_binary(self, left, operator: str, right):
        try:
            if operator == "+":
                return left + right
            if operator == "-":
                return left - right
            if operator == "*":
                return left * right
            if operator == "/":
                if right == 0:
                    raise FahError("Division by zero.")
                return left / right
            if operator == "==":
                return left == right
            if operator == "!=":
                return left != right
            if operator == ">":
                return left > right
            if operator == "<":
                return left < right
            if operator == ">=":
                return left >= right
            if operator == "<=":
                return left <= right
        except TypeError as exc:
            raise FahError(
                f"Type error with operator '{operator}': {exc}"
            ) from exc

        raise FahError(f"Unknown operator '{operator}'.")

    # ------------------------------------------------------------------
    # Function calls
    # ------------------------------------------------------------------

    def _call_function(self, call: FunctionCall):
        if call.name not in self.functions:
            raise FahError(f"Undefined function '{call.name}'.")

        func = self.functions[call.name]
        if len(call.arguments) != len(func.parameters):
            raise FahError(
                f"Function '{call.name}' expects {len(func.parameters)} "
                f"argument(s), got {len(call.arguments)}."
            )

        arg_values  = [self._eval(arg) for arg in call.arguments]
        local_scope = dict(zip(func.parameters, arg_values))
        self.scopes.append(local_scope)

        try:
            self._exec_statements(func.body)
        except _ReturnSignal as signal:
            return signal.value
        finally:
            self.scopes.pop()

        return None
