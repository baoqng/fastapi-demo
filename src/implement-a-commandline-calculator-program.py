# bloom-deps:

import sys
import math


def tokenize(expression):
    tokens = []
    i = 0
    while i < len(expression):
        c = expression[i]
        if c.isspace():
            i += 1
            continue
        if c in '+-*/()':
            tokens.append(c)
            i += 1
        elif c.isdigit() or c == '.':
            j = i
            while j < len(expression) and (expression[j].isdigit() or expression[j] == '.'):
                j += 1
            token_str = expression[i:j]
            try:
                tokens.append(float(token_str))
            except ValueError:
                raise ValueError(f"Invalid number: {token_str}")
            i = j
        else:
            raise ValueError(f"Invalid character: {c!r}")
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self):
        token = self.tokens[self.pos]
        self.pos += 1
        return token

    def parse_expression(self):
        return self.parse_additive()

    def parse_additive(self):
        left = self.parse_multiplicative()
        while self.peek() in ('+', '-'):
            op = self.consume()
            right = self.parse_multiplicative()
            if op == '+':
                left = left + right
            else:
                left = left - right
        return left

    def parse_multiplicative(self):
        left = self.parse_unary()
        while self.peek() in ('*', '/'):
            op = self.consume()
            right = self.parse_unary()
            if op == '*':
                left = left * right
            else:
                if right == 0.0:
                    raise ZeroDivisionError("Division by zero")
                left = left / right
        return left

    def parse_unary(self):
        if self.peek() == '-':
            self.consume()
            return -self.parse_primary()
        if self.peek() == '+':
            self.consume()
            return self.parse_primary()
        return self.parse_primary()

    def parse_primary(self):
        token = self.peek()
        if token is None:
            raise ValueError("Unexpected end of expression")
        if isinstance(token, float):
            self.consume()
            return token
        if token == '(':
            self.consume()
            value = self.parse_expression()
            if self.peek() != ')':
                raise ValueError("Missing closing parenthesis")
            self.consume()
            return value
        raise ValueError(f"Unexpected token: {token!r}")


def evaluate(expression):
    tokens = tokenize(expression)
    if not tokens:
        raise ValueError("Empty expression")
    parser = Parser(tokens)
    result = parser.parse_expression()
    if parser.peek() is not None:
        raise ValueError(f"Unexpected token: {parser.peek()!r}")
    return result


def format_result(value):
    if math.isnan(value):
        raise ValueError("Result is not a number (NaN)")
    if math.isinf(value):
        raise ValueError("Result is infinite")
    formatted = f"{value:.10g}"
    return formatted


def main():
    if len(sys.argv) != 2:
        print("Usage: calc <expression>", file=sys.stderr)
        sys.exit(1)

    expression = sys.argv[1]

    try:
        result = evaluate(expression)
        print(format_result(result))
    except ZeroDivisionError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()