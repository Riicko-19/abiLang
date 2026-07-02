from lexer import Lexer, TokenType
from errors import AuraError




class NumberLiteral:
    def __init__(self, value = None):
        self.value = value
    def __repr__(self):
        return f"NumberLiteral({self.value})"


class StringLiteral:
    def __init__(self, value=None):
        self.value = value

    def __repr__(self):
        return f"StringLiteral({self.value})"


class BooleanLiteral:
    def __init__(self, value=None):
        self.value = value

    def __repr__(self):
        return f"BooleanLiteral({self.value})"


class VariableReference:
    def __init__(self, name=None):
        self.name = name

    def __repr__(self):
        return f"VariableReference({self.name})"


class BinaryExpression:
    def __init__(self, left=None, operator=None, right=None):
        self.left = left
        self.operator = operator
        self.right = right

    def __repr__(self):
        return f"BinaryExpression({self.left} {self.operator} {self.right})"


class FunctionCall:
    def __init__(self, name=None, arguments=None):
        self.name = name
        self.arguments = arguments or []

    def __repr__(self):
        return f"FunctionCall({self.name}, args={self.arguments})"


class ChatInput:
    def __init__(self, prompt=None):
        self.prompt = prompt

    def __repr__(self):
        return f"ChatInput(prompt={self.prompt})"


class FlexStatement:
    def __init__(self, expression=None):
        self.expression = expression

    def __repr__(self):
        return f"FlexStatement({self.expression})"


class IfStatement:
    def __init__(
        self,
        condition=None,
        then_branch=None,
        elif_branches=None,
        else_branch=None
    ):
        self.condition = condition
        self.then_branch = then_branch or []
        self.elif_branches = elif_branches or []
        self.else_branch = else_branch or []

    def __repr__(self):
        return (
            f"IfStatement(condition={self.condition}, "
            f"then={self.then_branch}, elifs={self.elif_branches}, "
            f"else={self.else_branch})"
        )


class WhileStatement:
    def __init__(self, condition=None, body=None):
        self.condition = condition
        self.body = body or []

    def __repr__(self):
        return f"WhileStatement(condition={self.condition}, body={self.body})"


class FunctionDeclaration:
    def __init__(self, name=None, parameters=None, body=None):
        self.name = name
        self.parameters = parameters or []
        self.body = body or []

    def __repr__(self):
        return (
            f"FunctionDeclaration({self.name}, "
            f"params={self.parameters}, body={self.body})"
        )


class ReturnStatement:
    def __init__(self, expression=None):
        self.expression = expression

    def __repr__(self):
        return f"ReturnStatement({self.expression})"
    
class VariableDeclaration:
    def __init__(self, name=None, value=None):
        self.name = name
        self.value = value

    def __repr__(self):
        return f"VariableDeclaration({self.name} = {self.value})"
    
class Program:
    def __init__(self, statements = None):
        self.statements = statements or []

    def __repr__(self):
        return f"Program({self.statements})"
    
    
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def current_token(self):
        return self.tokens[self.position]

    def consume(self, expected_type):
        token = self.current_token()

        if token.type != expected_type:
            raise AuraError(
                f"FAH: Expected {expected_type}, got {token.type}."
            )

        self.position += 1
        return token

    def parse_variable_declaration(self):
        self.consume(TokenType.COOK)

        name_token = self.consume(
            TokenType.IDENTIFIER
        )

        self.consume(TokenType.ASSIGN)

        return VariableDeclaration(
            name_token.value,
            self.parse_expression()
        )

    def parse_flex_statement(self):
        self.consume(TokenType.FLEX)
        return FlexStatement(self.parse_expression())

    def parse_statement(self):
        token_type = self.current_token().type

        if token_type == TokenType.COOK:
            return self.parse_variable_declaration()

        if token_type == TokenType.FLEX:
            return self.parse_flex_statement()

        if token_type == TokenType.BET:
            return self.parse_if_statement()

        if token_type == TokenType.LOCKIN:
            return self.parse_while_statement()

        if token_type == TokenType.CHEF:
            return self.parse_function_declaration()

        if token_type == TokenType.SERVE:
            return self.parse_return_statement()

        raise AuraError(f"FAH: Unexpected token: {self.current_token()}.")

    def parse_if_statement(self):
        self.consume(TokenType.BET)
        condition = self.parse_expression()

        then_branch = self.parse_block_until((
            TokenType.HOLDUP,
            TokenType.NAH,
            TokenType.FRFR
        ))

        elif_branches = []
        while self.current_token().type == TokenType.HOLDUP:
            self.consume(TokenType.HOLDUP)
            elif_condition = self.parse_expression()
            elif_body = self.parse_block_until((
                TokenType.HOLDUP,
                TokenType.NAH,
                TokenType.FRFR
            ))
            elif_branches.append((elif_condition, elif_body))

        else_branch = []
        if self.current_token().type == TokenType.NAH:
            self.consume(TokenType.NAH)
            else_branch = self.parse_block_until((
                TokenType.FRFR,
            ))

        self.consume(TokenType.FRFR)
        return IfStatement(
            condition,
            then_branch,
            elif_branches,
            else_branch
        )

    def parse_while_statement(self):
        self.consume(TokenType.LOCKIN)
        condition = self.parse_expression()
        body = self.parse_block_until((
            TokenType.GG,
        ))

        self.consume(TokenType.GG)
        return WhileStatement(condition, body)

    def parse_function_declaration(self):
        self.consume(TokenType.CHEF)
        name_token = self.consume(TokenType.IDENTIFIER)
        self.consume(TokenType.LPAREN)

        parameters = []
        if self.current_token().type != TokenType.RPAREN:
            parameters.append(
                self.consume(TokenType.IDENTIFIER).value
            )

            while self.current_token().type == TokenType.COMMA:
                self.consume(TokenType.COMMA)
                parameters.append(
                    self.consume(TokenType.IDENTIFIER).value
                )

        self.consume(TokenType.RPAREN)
        body = self.parse_block_until((
            TokenType.DONE,
        ))

        self.consume(TokenType.DONE)
        return FunctionDeclaration(name_token.value, parameters, body)

    def parse_return_statement(self):
        self.consume(TokenType.SERVE)
        return ReturnStatement(self.parse_expression())

    def parse_block_until(self, stop_types):
        statements = []

        while self.current_token().type not in stop_types:
            if self.current_token().type == TokenType.EOF:
                raise AuraError("FAH: Unexpected EOF while parsing block.")
            statements.append(self.parse_statement())

        return statements

    def parse_expression(self):
        return self.parse_comparison_expression()

    def parse_comparison_expression(self):
        left = self.parse_additive_expression()

        while self.current_token().type in (
            TokenType.EQUAL,
            TokenType.NOT_EQUAL,
            TokenType.GREATER,
            TokenType.LESS,
            TokenType.GREATER_EQUAL,
            TokenType.LESS_EQUAL
        ):
            operator = self.current_token().type.value
            self.position += 1
            right = self.parse_additive_expression()
            left = BinaryExpression(left, operator, right)

        return left

    def parse_additive_expression(self):
        left = self.parse_multiplicative_expression()

        while self.current_token().type in (
            TokenType.PLUS,
            TokenType.MINUS
        ):
            operator = self.current_token().type.value
            self.position += 1
            right = self.parse_multiplicative_expression()
            left = BinaryExpression(left, operator, right)

        return left

    def parse_multiplicative_expression(self):
        left = self.parse_primary_expression()

        while self.current_token().type in (
            TokenType.MULTIPLY,
            TokenType.DIVIDE
        ):
            operator = self.current_token().type.value
            self.position += 1
            right = self.parse_primary_expression()
            left = BinaryExpression(left, operator, right)

        return left

    def parse_primary_expression(self):
        token = self.current_token()

        if token.type == TokenType.NUMBER:
            self.position += 1
            return NumberLiteral(token.value)

        if token.type == TokenType.STRING:
            self.position += 1
            return StringLiteral(token.value)

        if token.type == TokenType.TRUE:
            self.position += 1
            return BooleanLiteral(True)

        if token.type == TokenType.FALSE:
            self.position += 1
            return BooleanLiteral(False)

        if token.type == TokenType.CHAT:
            return self.parse_chat_input()

        if token.type == TokenType.IDENTIFIER:
            self.position += 1
            if self.current_token().type == TokenType.LPAREN:
                return self.finish_function_call(token.value)
            return VariableReference(token.value)

        raise AuraError(f"FAH: Expected expression, got {token.type}.")

    def parse_chat_input(self):
        self.consume(TokenType.CHAT)
        self.consume(TokenType.LPAREN)

        prompt = None
        if self.current_token().type != TokenType.RPAREN:
            prompt = self.parse_expression()

        self.consume(TokenType.RPAREN)
        return ChatInput(prompt)

    def finish_function_call(self, name):
        self.consume(TokenType.LPAREN)

        arguments = []
        if self.current_token().type != TokenType.RPAREN:
            arguments.append(self.parse_expression())

            while self.current_token().type == TokenType.COMMA:
                self.consume(TokenType.COMMA)
                arguments.append(self.parse_expression())

        self.consume(TokenType.RPAREN)
        return FunctionCall(name, arguments)

    def parse(self):
        statements = []

        while (
            self.current_token().type
            != TokenType.EOF
        ):
            statements.append(
                self.parse_statement()
            )

        return Program(statements)

        
