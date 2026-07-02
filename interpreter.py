from parser import (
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
from errors import AuraError


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class Interpreter:
    def __init__(self):
        self.scopes = [{}]
        self.functions = {}

    def current_scope(self):
        return self.scopes[-1]

    def interpret(self, program):
        if not isinstance(program, Program):
            raise Exception("Interpreter expected a Program node")

        self.execute_statements(program.statements)

    def execute_statements(self, statements):
        for statement in statements:
            self.execute(statement)

    def execute(self, statement):
        if isinstance(statement, VariableDeclaration):
            self.current_scope()[statement.name] = self.evaluate(
                statement.value
            )
            return

        if isinstance(statement, FlexStatement):
            print(self.evaluate(statement.expression))
            return

        if isinstance(statement, FunctionDeclaration):
            self.functions[statement.name] = statement
            return

        if isinstance(statement, ReturnStatement):
            raise ReturnSignal(self.evaluate(statement.expression))

        if isinstance(statement, IfStatement):
            if self.evaluate(statement.condition):
                self.execute_statements(statement.then_branch)
                return

            for condition, branch in statement.elif_branches:
                if self.evaluate(condition):
                    self.execute_statements(branch)
                    return

            self.execute_statements(statement.else_branch)
            return

        if isinstance(statement, WhileStatement):
            while self.evaluate(statement.condition):
                self.execute_statements(statement.body)
            return

        raise AuraError(f"FAH: Unknown statement: {statement}.")

    def evaluate(self, expression):
        if isinstance(expression, NumberLiteral):
            return expression.value

        if isinstance(expression, StringLiteral):
            return expression.value

        if isinstance(expression, BooleanLiteral):
            return expression.value

        if isinstance(expression, VariableReference):
            return self.lookup_variable(expression.name)

        if isinstance(expression, BinaryExpression):
            left = self.evaluate(expression.left)
            right = self.evaluate(expression.right)
            return self.evaluate_binary_expression(
                left,
                expression.operator,
                right
            )

        if isinstance(expression, FunctionCall):
            return self.call_function(expression)

        if isinstance(expression, ChatInput):
            prompt = ""
            if expression.prompt is not None:
                prompt = str(self.evaluate(expression.prompt))
            return input(prompt)

        raise AuraError(f"FAH: Unknown expression: {expression}.")

    def lookup_variable(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]

        raise AuraError(f"FAH: Undefined variable: {name}.")

    def call_function(self, function_call):
        if function_call.name not in self.functions:
            raise AuraError(
                f"FAH: Undefined function: {function_call.name}."
            )

        function = self.functions[function_call.name]
        if len(function_call.arguments) != len(function.parameters):
            raise AuraError(
                f"Function {function_call.name} expected "
                f"{len(function.parameters)} arguments, got "
                f"{len(function_call.arguments)}."
            )

        argument_values = [
            self.evaluate(argument)
            for argument in function_call.arguments
        ]

        local_scope = dict(zip(function.parameters, argument_values))
        self.scopes.append(local_scope)

        try:
            self.execute_statements(function.body)
        except ReturnSignal as signal:
            return signal.value
        finally:
            self.scopes.pop()

        return None

    def evaluate_binary_expression(self, left, operator, right):
        if operator == "+":
            return left + right

        if operator == "-":
            return left - right

        if operator == "*":
            return left * right

        if operator == "/":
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

        raise AuraError(f"FAH: Unknown operator: {operator}.")
