"""
AbiLang AST Nodes.

Every construct in AbiLang maps to one of these lightweight dataclasses.
The Parser produces them; the Interpreter consumes them.

Separating AST definitions from the Parser keeps each file focused
and makes it trivial to add a pretty-printer, type-checker, or
bytecode compiler later without touching parser.py.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Expressions  (produce a value when evaluated)
# ---------------------------------------------------------------------------

@dataclass
class NumberLiteral:
    value: int | float

    def __repr__(self) -> str:
        return f"NumberLiteral({self.value})"


@dataclass
class StringLiteral:
    value: str

    def __repr__(self) -> str:
        return f"StringLiteral({self.value!r})"


@dataclass
class BooleanLiteral:
    value: bool

    def __repr__(self) -> str:
        return f"BooleanLiteral({self.value})"


@dataclass
class VariableReference:
    name: str

    def __repr__(self) -> str:
        return f"VariableReference({self.name})"


@dataclass
class BinaryExpression:
    left:     Any
    operator: str
    right:    Any

    def __repr__(self) -> str:
        return f"BinaryExpression({self.left} {self.operator} {self.right})"


@dataclass
class FunctionCall:
    name:      str
    arguments: list = field(default_factory=list)

    def __repr__(self) -> str:
        return f"FunctionCall({self.name}, args={self.arguments})"


@dataclass
class ChatInput:
    """Represents CHAT(...) — reads a line from stdin with an optional prompt."""
    prompt: Any = None  # expression or None

    def __repr__(self) -> str:
        return f"ChatInput(prompt={self.prompt})"


# ---------------------------------------------------------------------------
# Statements  (executed for side effects; do not produce a value)
# ---------------------------------------------------------------------------

@dataclass
class VariableDeclaration:
    name:  str
    value: Any  # any expression node

    def __repr__(self) -> str:
        return f"VariableDeclaration({self.name} = {self.value})"


@dataclass
class FlexStatement:
    expression: Any

    def __repr__(self) -> str:
        return f"FlexStatement({self.expression})"


@dataclass
class IfStatement:
    condition:      Any
    then_branch:    list = field(default_factory=list)
    elif_branches:  list = field(default_factory=list)  # list[(condition, body)]
    else_branch:    list = field(default_factory=list)

    def __repr__(self) -> str:
        return (
            f"IfStatement(condition={self.condition}, "
            f"then={self.then_branch}, elifs={self.elif_branches}, "
            f"else={self.else_branch})"
        )


@dataclass
class WhileStatement:
    condition: Any
    body:      list = field(default_factory=list)

    def __repr__(self) -> str:
        return f"WhileStatement(condition={self.condition}, body={self.body})"


@dataclass
class FunctionDeclaration:
    name:       str
    parameters: list = field(default_factory=list)  # list[str]
    body:       list = field(default_factory=list)

    def __repr__(self) -> str:
        return (
            f"FunctionDeclaration({self.name}, "
            f"params={self.parameters}, body={self.body})"
        )


@dataclass
class ReturnStatement:
    expression: Any

    def __repr__(self) -> str:
        return f"ReturnStatement({self.expression})"


# ---------------------------------------------------------------------------
# Root node
# ---------------------------------------------------------------------------

@dataclass
class Program:
    statements: list = field(default_factory=list)

    def __repr__(self) -> str:
        return f"Program({self.statements})"
