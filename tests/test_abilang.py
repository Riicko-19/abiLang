"""
AbiLang test suite — tests/test_abilang.py

Run with:  python -m pytest tests/ -v
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from abilang.lexer import Lexer, TokenType
from abilang.parser import Parser
from abilang.ast_nodes import ChatInput
from abilang.interpreter import Interpreter
from abilang.errors import FahError


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def run(source: str, inputs: list[str] | None = None) -> list[str]:
    """
    Execute AbiLang source and return stdout lines as a list of strings.
    Optionally mock stdin with the given ``inputs`` list.
    """
    inputs = inputs or []
    buf    = io.StringIO()

    with patch("builtins.input", side_effect=inputs):
        with redirect_stdout(buf):
            tokens = Lexer(source).tokenize()
            ast    = Parser(tokens).parse()
            Interpreter().interpret(ast)

    return buf.getvalue().strip().splitlines()


# ---------------------------------------------------------------------------
# Lexer tests
# ---------------------------------------------------------------------------

class TestLexer(unittest.TestCase):

    def test_sus_whole_line_comment_ignored(self):
        output = run("SUS This is a comment\nCOOK x = 5\nFLEX x")
        self.assertEqual(output, ["5"])

    def test_sus_inline_comment_ignored(self):
        output = run("COOK x = 5 SUS inline comment\nFLEX x")
        self.assertEqual(output, ["5"])

    def test_sus_generates_no_tokens(self):
        tokens = Lexer("SUS comment\nCOOK x = 1 SUS inline").tokenize()
        types  = [t.type for t in tokens]
        self.assertEqual(
            types,
            [TokenType.COOK, TokenType.IDENTIFIER, TokenType.ASSIGN,
             TokenType.NUMBER, TokenType.EOF],
        )

    def test_boolean_tokens(self):
        tokens = Lexer("W L").tokenize()
        self.assertEqual(tokens[0].type, TokenType.TRUE)
        self.assertEqual(tokens[1].type, TokenType.FALSE)

    def test_unterminated_string_raises(self):
        with self.assertRaises(FahError):
            Lexer('"unclosed').tokenize()

    def test_illegal_character_raises(self):
        with self.assertRaises(FahError):
            Lexer("@").tokenize()

    def test_comparison_operators(self):
        tokens = Lexer("== != >= <=").tokenize()
        types  = [t.type for t in tokens[:-1]]
        self.assertIn(TokenType.EQUAL,         types)
        self.assertIn(TokenType.NOT_EQUAL,     types)
        self.assertIn(TokenType.GREATER_EQUAL, types)
        self.assertIn(TokenType.LESS_EQUAL,    types)


# ---------------------------------------------------------------------------
# Parser / AST tests
# ---------------------------------------------------------------------------

class TestParser(unittest.TestCase):

    def test_chat_parses_as_chat_input_node(self):
        ast = Parser(Lexer('COOK name = CHAT("Name: ")').tokenize()).parse()
        self.assertIsInstance(ast.statements[0].value, ChatInput)

    def test_unexpected_eof_raises(self):
        with self.assertRaises(FahError):
            Parser(Lexer("BET x == 1").tokenize()).parse()


# ---------------------------------------------------------------------------
# Interpreter — variables & arithmetic
# ---------------------------------------------------------------------------

class TestVariablesAndArithmetic(unittest.TestCase):

    def test_variable_declaration_and_print(self):
        self.assertEqual(run("COOK x = 42\nFLEX x"), ["42"])

    def test_string_variable(self):
        self.assertEqual(run('COOK s = "hi"\nFLEX s'), ["hi"])

    def test_addition(self):
        self.assertEqual(run("FLEX 3 + 4"), ["7"])

    def test_subtraction(self):
        self.assertEqual(run("FLEX 10 - 3"), ["7"])

    def test_multiplication(self):
        self.assertEqual(run("FLEX 3 * 7"), ["21"])

    def test_division(self):
        self.assertEqual(run("FLEX 10 / 2"), ["5.0"])

    def test_division_by_zero_raises(self):
        with self.assertRaises(FahError):
            run("FLEX 1 / 0")

    def test_string_concatenation(self):
        self.assertEqual(run('FLEX "hello" + " world"'), ["hello world"])


# ---------------------------------------------------------------------------
# Interpreter — booleans
# ---------------------------------------------------------------------------

class TestBooleans(unittest.TestCase):

    def test_true_prints_as_W(self):
        self.assertEqual(run("FLEX W"), ["W"])

    def test_false_prints_as_L(self):
        self.assertEqual(run("FLEX L"), ["L"])


# ---------------------------------------------------------------------------
# Interpreter — conditionals
# ---------------------------------------------------------------------------

class TestConditionals(unittest.TestCase):

    def test_bet_true_branch(self):
        src = "BET 1 == 1\nFLEX \"yes\"\nFRFR"
        self.assertEqual(run(src), ["yes"])

    def test_bet_false_goes_to_nah(self):
        src = "BET 1 == 2\nFLEX \"yes\"\nNAH\nFLEX \"no\"\nFRFR"
        self.assertEqual(run(src), ["no"])

    def test_holdup_elif_branch(self):
        src = (
            "COOK x = 5\n"
            "BET x == 1\nFLEX \"one\"\n"
            "HOLDUP x == 5\nFLEX \"five\"\n"
            "NAH\nFLEX \"other\"\n"
            "FRFR"
        )
        self.assertEqual(run(src), ["five"])


# ---------------------------------------------------------------------------
# Interpreter — loops
# ---------------------------------------------------------------------------

class TestLoops(unittest.TestCase):

    def test_lockin_counts_to_five(self):
        src = "COOK i = 1\nLOCKIN i <= 5\nFLEX i\nCOOK i = i + 1\nGG"
        self.assertEqual(run(src), ["1", "2", "3", "4", "5"])

    def test_lockin_body_skipped_when_false(self):
        src = "COOK i = 10\nLOCKIN i < 5\nFLEX i\nGG"
        self.assertEqual(run(src), [])


# ---------------------------------------------------------------------------
# Interpreter — functions
# ---------------------------------------------------------------------------

class TestFunctions(unittest.TestCase):

    def test_basic_function_call(self):
        src = "CHEF greet()\nFLEX \"hi\"\nDONE\ngreet()"
        self.assertEqual(run(src), ["hi"])

    def test_function_with_return(self):
        src = "CHEF double(n)\nSERVE n * 2\nDONE\nFLEX double(7)"
        self.assertEqual(run(src), ["14"])

    def test_recursive_factorial(self):
        src = (
            "CHEF factorial(n)\n"
            "BET n <= 1\nSERVE 1\nFRFR\n"
            "SERVE n * factorial(n - 1)\n"
            "DONE\n"
            "FLEX factorial(5)"
        )
        self.assertEqual(run(src), ["120"])

    def test_factorial_loop_combined(self):
        """The original integration test from test_auralang_v1.py."""
        src = (
            "CHEF factorial(n)\n"
            "BET n <= 1\nSERVE 1\nFRFR\n"
            "SERVE n * factorial(n - 1)\n"
            "DONE\n"
            "COOK x = 3\n"
            "LOCKIN x < 6\nFLEX factorial(x)\nCOOK x = x + 1\nGG"
        )
        self.assertEqual(run(src), ["6", "24", "120"])

    def test_wrong_arg_count_raises(self):
        src = "CHEF add(a, b)\nSERVE a + b\nDONE\nadd(1)"
        with self.assertRaises(FahError):
            run(src)

    def test_undefined_function_raises(self):
        with self.assertRaises(FahError):
            run("foo()")

    def test_undefined_variable_raises(self):
        with self.assertRaises(FahError):
            run("FLEX z")


# ---------------------------------------------------------------------------
# Interpreter — CHAT (input)
# ---------------------------------------------------------------------------

class TestChatInput(unittest.TestCase):

    def test_chat_without_prompt(self):
        output = run("COOK name = CHAT()\nFLEX name", inputs=["Ronnie"])
        self.assertEqual(output, ["Ronnie"])

    def test_chat_with_prompt(self):
        output = run(
            'COOK name = CHAT("Name: ")\nFLEX "Hello"\nFLEX name',
            inputs=["Ronnie"],
        )
        self.assertEqual(output, ["Hello", "Ronnie"])


# ---------------------------------------------------------------------------
# REPL state persistence
# ---------------------------------------------------------------------------

class TestReplStatePersistence(unittest.TestCase):

    def test_variables_persist_across_interpret_calls(self):
        """The REPL re-uses one Interpreter instance; variables must survive."""
        interpreter = Interpreter()
        buf = io.StringIO()

        with redirect_stdout(buf):
            tokens = Lexer("COOK x = 99").tokenize()
            interpreter.interpret(Parser(tokens).parse())

            tokens = Lexer("FLEX x").tokenize()
            interpreter.interpret(Parser(tokens).parse())

        self.assertEqual(buf.getvalue().strip(), "99")


if __name__ == "__main__":
    unittest.main()
