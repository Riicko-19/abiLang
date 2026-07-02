import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from interpreter import Interpreter
from lexer import Lexer, TokenType
from parser import ChatInput, Parser


def run_auralang(source, inputs=None):
    inputs = inputs or []
    output = io.StringIO()

    with patch("builtins.input", side_effect=inputs):
        with redirect_stdout(output):
            tokens = Lexer(source).tokenize()
            ast = Parser(tokens).parse()
            Interpreter().interpret(ast)

    return output.getvalue().strip().splitlines()


class AuraLangV1Tests(unittest.TestCase):
    def test_sus_whole_line_comment_is_ignored(self):
        output = run_auralang(
            """
            SUS Entire line comment
            COOK x = 5
            FLEX x
            """
        )

        self.assertEqual(output, ["5"])

    def test_sus_inline_comment_is_ignored(self):
        output = run_auralang(
            """
            COOK x = 5 SUS variable declaration
            FLEX x
            """
        )

        self.assertEqual(output, ["5"])

    def test_sus_does_not_generate_tokens(self):
        tokens = Lexer("SUS comment\nCOOK x = 1 SUS inline").tokenize()
        token_types = [token.type for token in tokens]

        self.assertEqual(
            token_types,
            [
                TokenType.COOK,
                TokenType.IDENTIFIER,
                TokenType.ASSIGN,
                TokenType.NUMBER,
                TokenType.EOF,
            ],
        )

    def test_chat_without_prompt_returns_input_string(self):
        output = run_auralang(
            """
            COOK name = CHAT()
            FLEX name
            """,
            inputs=["Ronnie"],
        )

        self.assertEqual(output, ["Ronnie"])

    def test_chat_with_prompt_returns_input_string(self):
        output = run_auralang(
            """
            COOK name = CHAT("Name: ")
            FLEX "Hello"
            FLEX name
            """,
            inputs=["Ronnie"],
        )

        self.assertEqual(output, ["Hello", "Ronnie"])

    def test_chat_parses_as_expression_node(self):
        ast = Parser(Lexer('COOK name = CHAT("Name: ")').tokenize()).parse()

        self.assertIsInstance(ast.statements[0].value, ChatInput)

    def test_existing_functions_conditionals_and_loops_still_work(self):
        output = run_auralang(
            """
            CHEF factorial(n)
            BET n <= 1
            SERVE 1
            FRFR
            SERVE n * factorial(n - 1)
            DONE

            COOK x = 3
            LOCKIN x < 6
            FLEX factorial(x)
            COOK x = x + 1
            GG
            """
        )

        self.assertEqual(output, ["6", "24", "120"])


if __name__ == "__main__":
    unittest.main()
