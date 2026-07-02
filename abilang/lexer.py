"""
AbiLang Lexer — Tokenises .abi source files.

Converts a raw source string into a flat list of Token objects.
The only public API needed by the rest of the pipeline is:

    tokens = Lexer(source).tokenize()
"""

from enum import Enum, auto

from abilang.errors import FahError


# ---------------------------------------------------------------------------
# Token types
# ---------------------------------------------------------------------------

class TokenType(Enum):
    # Keywords — statements
    COOK   = "COOK"    # variable declaration
    FLEX   = "FLEX"    # print
    BET    = "BET"     # if
    HOLDUP = "HOLDUP"  # else-if
    NAH    = "NAH"     # else
    FRFR   = "FRFR"    # end-if
    LOCKIN = "LOCKIN"  # while (loop start)
    GG     = "GG"      # end-while
    CHEF   = "CHEF"    # function declaration
    SERVE  = "SERVE"   # return
    DONE   = "DONE"    # end-function
    CHAT   = "CHAT"    # input()

    # Boolean literals
    TRUE  = "W"
    FALSE = "L"

    # Value tokens
    IDENTIFIER = "IDENTIFIER"
    NUMBER     = "NUMBER"
    STRING     = "STRING"

    # Operators — assignment & grouping
    ASSIGN = "="
    LPAREN = "("
    RPAREN = ")"
    COMMA  = ","

    # Operators — arithmetic
    PLUS     = "+"
    MINUS    = "-"
    MULTIPLY = "*"
    DIVIDE   = "/"

    # Operators — comparison
    EQUAL         = "=="
    NOT_EQUAL     = "!="
    GREATER       = ">"
    LESS          = "<"
    GREATER_EQUAL = ">="
    LESS_EQUAL    = "<="

    EOF = "EOF"


# Map keyword strings → TokenType so the lexer can look them up in O(1).
KEYWORDS: dict[str, TokenType] = {
    "COOK":   TokenType.COOK,
    "FLEX":   TokenType.FLEX,
    "BET":    TokenType.BET,
    "HOLDUP": TokenType.HOLDUP,
    "NAH":    TokenType.NAH,
    "FRFR":   TokenType.FRFR,
    "LOCKIN": TokenType.LOCKIN,
    "GG":     TokenType.GG,
    "CHEF":   TokenType.CHEF,
    "SERVE":  TokenType.SERVE,
    "DONE":   TokenType.DONE,
    "CHAT":   TokenType.CHAT,
    "W":      TokenType.TRUE,
    "L":      TokenType.FALSE,
}


# ---------------------------------------------------------------------------
# Token dataclass
# ---------------------------------------------------------------------------

class Token:
    """A single lexical unit produced by the Lexer."""

    __slots__ = ("type", "value", "line")

    def __init__(self, type: TokenType, value=None, line: int = 1):
        self.type  = type
        self.value = value
        self.line  = line

    def __repr__(self) -> str:
        return f"Token({self.type}, {self.value!r}, line={self.line})"


# ---------------------------------------------------------------------------
# Lexer
# ---------------------------------------------------------------------------

class Lexer:
    """
    Converts AbiLang source code into a list of Tokens.

    Usage::

        tokens = Lexer(source_code).tokenize()
    """

    def __init__(self, source: str):
        self.source   = source
        self.position = 0
        self.line     = 1  # track line numbers for better error messages

    # ------------------------------------------------------------------
    # Internal character helpers
    # ------------------------------------------------------------------

    def _current(self) -> str | None:
        """Return the character at the current position, or None at EOF."""
        if self.position >= len(self.source):
            return None
        return self.source[self.position]

    def _advance(self) -> None:
        """Move the cursor forward one character, tracking newlines."""
        if self._current() == "\n":
            self.line += 1
        self.position += 1

    def _peek(self) -> str | None:
        """Return the *next* character without consuming it."""
        next_pos = self.position + 1
        if next_pos >= len(self.source):
            return None
        return self.source[next_pos]

    # ------------------------------------------------------------------
    # Skipping helpers
    # ------------------------------------------------------------------

    def _skip_whitespace(self) -> None:
        while self._current() is not None and self._current().isspace():
            self._advance()

    def _skip_comment(self) -> None:
        """Skip everything from SUS to end-of-line (inclusive)."""
        while self._current() is not None and self._current() not in ("\n", "\r"):
            self._advance()

    # ------------------------------------------------------------------
    # Reader helpers
    # ------------------------------------------------------------------

    def _read_identifier(self) -> str:
        result = []
        while self._current() is not None and (
            self._current().isalnum() or self._current() == "_"
        ):
            result.append(self._current())
            self._advance()
        return "".join(result)

    def _read_number(self) -> str:
        result = []
        while self._current() is not None and self._current().isdigit():
            result.append(self._current())
            self._advance()
        return "".join(result)

    def _read_string(self) -> str:
        self._advance()  # consume opening quote
        result = []
        while self._current() is not None and self._current() != '"':
            result.append(self._current())
            self._advance()
        if self._current() != '"':
            raise FahError(f"Unterminated string literal on line {self.line}.")
        self._advance()  # consume closing quote
        return "".join(result)

    # ------------------------------------------------------------------
    # Core tokeniser
    # ------------------------------------------------------------------

    def _next_token(self) -> Token:
        self._skip_whitespace()

        ch = self._current()
        line = self.line  # snapshot the line for this token

        if ch is None:
            return Token(TokenType.EOF, line=line)

        # Identifiers and keywords (including SUS comments and booleans)
        if ch.isalpha() or ch == "_":
            word = self._read_identifier()
            if word == "SUS":
                self._skip_comment()
                return self._next_token()
            if word in KEYWORDS:
                return Token(KEYWORDS[word], line=line)
            return Token(TokenType.IDENTIFIER, word, line=line)

        # Numbers (integers only in v1.0)
        if ch.isdigit():
            return Token(TokenType.NUMBER, int(self._read_number()), line=line)

        # String literals
        if ch == '"':
            return Token(TokenType.STRING, self._read_string(), line=line)

        # Two-character operators that start with '='
        if ch == "=":
            self._advance()
            if self._current() == "=":
                self._advance()
                return Token(TokenType.EQUAL, line=line)
            return Token(TokenType.ASSIGN, line=line)

        # Two-character '!='
        if ch == "!":
            self._advance()
            if self._current() == "=":
                self._advance()
                return Token(TokenType.NOT_EQUAL, line=line)
            raise FahError(f"Illegal character '!' on line {line}.")

        # Comparison operators
        if ch == ">":
            self._advance()
            if self._current() == "=":
                self._advance()
                return Token(TokenType.GREATER_EQUAL, line=line)
            return Token(TokenType.GREATER, line=line)

        if ch == "<":
            self._advance()
            if self._current() == "=":
                self._advance()
                return Token(TokenType.LESS_EQUAL, line=line)
            return Token(TokenType.LESS, line=line)

        # Arithmetic operators
        SINGLE: dict[str, TokenType] = {
            "+": TokenType.PLUS,
            "-": TokenType.MINUS,
            "*": TokenType.MULTIPLY,
            "/": TokenType.DIVIDE,
            "(": TokenType.LPAREN,
            ")": TokenType.RPAREN,
            ",": TokenType.COMMA,
        }
        if ch in SINGLE:
            self._advance()
            return Token(SINGLE[ch], line=line)

        raise FahError(f"Illegal character {ch!r} on line {line}.")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def tokenize(self) -> list[Token]:
        """
        Tokenise the entire source string.

        Returns a list of Token objects ending with a single EOF token.
        Raises FahError on any lexical error.
        """
        tokens: list[Token] = []
        while True:
            token = self._next_token()
            tokens.append(token)
            if token.type == TokenType.EOF:
                break
        return tokens
