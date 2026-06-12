from lexer import Lexer
from parser import Parser

source = """
COOK aura = 100
"""

lexer = Lexer(source)
tokens = lexer.tokenize()

print(tokens)

parser = Parser(tokens)

ast = parser.parse()

print(ast)