from parser import (
    BinaryExpression,
    BooleanLiteral,
    FlexStatement,
    IfStatement,
    NumberLiteral,
    Program,
    StringLiteral,
    VariableDeclaration,
    VariableReference,
    WhileStatement,
)


class Interpreter:
    def __init__(self):
        self.variables = {}

    def interpret(self, program):
        if not isinstance(program, Program):
            raise Exception("Interpreter expected a Program node")

        self.execute_statements(program.statements)

    def execute_statements(self, statements):
        for statement in statements:
            self.execute(statement)

    def execute(self, statement):
        if isinstance(statement, VariableDeclaration):
            self.variables[statement.name] = self.evaluate(statement.value)
            return

        if isinstance(statement, FlexStatement):
            print(self.evaluate(statement.expression))
            return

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

        raise Exception(f"Unknown statement: {statement}")

    def evaluate(self, expression):
        if isinstance(expression, NumberLiteral):
            return expression.value

        if isinstance(expression, StringLiteral):
            return expression.value

        if isinstance(expression, BooleanLiteral):
            return expression.value

        if isinstance(expression, VariableReference):
            if expression.name not in self.variables:
                raise Exception(f"Undefined variable: {expression.name}")
            return self.variables[expression.name]

        if isinstance(expression, BinaryExpression):
            left = self.evaluate(expression.left)
            right = self.evaluate(expression.right)
            return self.evaluate_binary_expression(
                left,
                expression.operator,
                right
            )

        raise Exception(f"Unknown expression: {expression}")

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

        raise Exception(f"Unknown operator: {operator}")
