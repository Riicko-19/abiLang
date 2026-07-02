from enum import Enum
from errors import AuraError
class TokenType(Enum):
    COOK = "COOK"
    FLEX = "FLEX"
    BET = "BET"
    NAH = "NAH"
    FRFR = "FRFR"
    LOCKIN = "LOCKIN"
    GG = "GG"
    HOLDUP = "HOLDUP"
    CHEF = "CHEF"
    SERVE = "SERVE"
    DONE = "DONE"
    CHAT = "CHAT"

    TRUE = "W"
    FALSE = "L"

    IDENTIFIER = "IDENTIFIER"
    NUMBER = "NUMBER"
    STRING = "STRING"

    ASSIGN = "="
    LPAREN = "("
    RPAREN = ")"
    COMMA = ","

    PLUS = "+"
    MINUS = "-"
    MULTIPLY = "*"
    DIVIDE = "/"

    EQUAL = "=="
    NOT_EQUAL = "!="

    GREATER = ">"
    LESS = "<"

    GREATER_EQUAL = ">="
    LESS_EQUAL = "<="

    EOF = "EOF"

class Token:
    def __init__(self, type: TokenType, value = None, line = 1):
        self.type = type
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.type}, {self.value}, line = {self.line})"
    
KEYWORDS = {
    "COOK": TokenType.COOK,
    "FLEX": TokenType.FLEX,
    "BET": TokenType.BET,
    "NAH": TokenType.NAH,
    "FRFR": TokenType.FRFR,
    "LOCKIN": TokenType.LOCKIN,
    "GG": TokenType.GG,
    "HOLDUP": TokenType.HOLDUP,
    "CHEF": TokenType.CHEF,
    "SERVE": TokenType.SERVE,
    "DONE": TokenType.DONE,
    "CHAT": TokenType.CHAT,

    "W": TokenType.TRUE,
    "L": TokenType.FALSE
}

class Lexer:
    def __init__(self, source):
        self.source = source
        self.position = 0

    def current_char(self):
        if self.position >= len(self.source):
            return None
        return self.source[self.position]
    def advance(self):
        self.position += 1
    def skip_whitespace(self):
        while (
            self.current_char() is not None
            and self.current_char().isspace()
        ):
            self.advance()
    def read_identifier(self):
        result = ""

        while (
        self.current_char() is not None
        and (
            self.current_char().isalnum()
            or self.current_char() == "_"
        )
    ):
            result += self.current_char()
            self.advance()

        return result

    def read_string(self):
        result = ""
        self.advance()

        while (
            self.current_char() is not None
            and self.current_char() != '"'
        ):
            result += self.current_char()
            self.advance()

        if self.current_char() != '"':
            raise AuraError("FAH: Unterminated string literal.")

        self.advance()
        return result

    def skip_comment(self):
        while (
            self.current_char() is not None
            and self.current_char() not in ("\n", "\r")
        ):
            self.advance()
        
    def next_token(self):
        self.skip_whitespace()

        current = self.current_char()

        if current is None:
            return Token(TokenType.EOF)

        if current.isalpha() or current == "_":
            word = self.read_identifier()
            if word == "SUS":
                self.skip_comment()
                return self.next_token()
            if word in KEYWORDS:
                return Token(KEYWORDS[word])
            return Token(TokenType.IDENTIFIER, word)

        if current.isdigit():
            number = self.read_number()
            return Token(TokenType.NUMBER, int(number))

        if current == '"':
            string = self.read_string()
            return Token(TokenType.STRING, string)

        if current == "=":
            self.advance()
            if self.current_char() == "=":
                self.advance()
                return Token(TokenType.EQUAL)
            return Token(TokenType.ASSIGN)

        if current == "(":
            self.advance()
            return Token(TokenType.LPAREN)

        if current == ")":
            self.advance()
            return Token(TokenType.RPAREN)

        if current == ",":
            self.advance()
            return Token(TokenType.COMMA)

        if current == "!":
            self.advance()
            if self.current_char() == "=":
                self.advance()
                return Token(TokenType.NOT_EQUAL)
            raise AuraError("FAH: Illegal character: !")

        if current == ">":
            self.advance()
            if self.current_char() == "=":
                self.advance()
                return Token(TokenType.GREATER_EQUAL)
            return Token(TokenType.GREATER)

        if current == "<":
            self.advance()
            if self.current_char() == "=":
                self.advance()
                return Token(TokenType.LESS_EQUAL)
            return Token(TokenType.LESS)

        if current == "+":
            self.advance()
            return Token(TokenType.PLUS)

        if current == "-":
            self.advance()
            return Token(TokenType.MINUS)

        if current == "*":
            self.advance()
            return Token(TokenType.MULTIPLY)

        if current == "/":
            self.advance()
            return Token(TokenType.DIVIDE)

        raise AuraError(f"FAH: Illegal character: {current}")


    def read_number(self):
        result = ""

        while (
            self.current_char() is not None
            and self.current_char().isdigit()
        ):
            result += self.current_char()
            self.advance()

        return result
    
    def tokenize(self):
        tokens = []

        while True:
            token = self.next_token()
            tokens.append(token)

            if token.type == TokenType.EOF:
                break

        return tokens

"""lexer = Lexer("COOK aura = 100")

print(lexer.current_char())


lexer = Lexer("COOK aura = 100")

print(lexer.current_char())

lexer.advance()

print(lexer.current_char())

lexer = Lexer("   COOK")

lexer.skip_whitespace()

print(lexer.current_char())

lexer = Lexer("COOK aura = 100")

word = lexer.read_identifier()

print(word)

lexer = Lexer("aura")

print(lexer.read_identifier())

lexer = Lexer("COOK aura")

print(lexer.next_token())
print(lexer.next_token())

lexer = Lexer("COOK aura")

print(lexer.next_token())
print(lexer.next_token())
print(lexer.next_token())"""

"""print(KEYWORDS["COOK"])
print(KEYWORDS["W"])"""

