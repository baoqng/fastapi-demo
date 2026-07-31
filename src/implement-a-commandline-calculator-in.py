# bloom-deps:
import sys
import re


def tokenize(expression):
    tokens = []
    i = 0
    while i < len(expression):
        if expression[i].isspace():
            i += 1
            continue
        if expression[i].isdigit():
            j = i
            while j < len(expression) and expression[j].isdigit():
                j += 1
            tokens.append(('NUMBER', int(expression[i:j])))
            i = j
        elif expression[i] == '+':
            tokens.append(('PLUS', '+'))
            i += 1
        elif expression[i] == '-':
            tokens.append(('MINUS', '-'))
            i += 1
        elif expression[i] == '*':
            tokens.append(('STAR', '*'))
            i += 1
        elif expression[i] == '/':
            tokens.append(('SLASH', '/'))
            i += 1
        elif expression[i] == '(':
            tokens.append(('LPAREN', '('))
            i += 1
        elif expression[i] == ')':
            tokens.append(('RPAREN', ')'))
            i += 1
        else:
            raise ValueError(f"Unexpected character: '{expression[i]}'")
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, token_type=None):
        tok = self.current()
        if tok is None:
            raise ValueError("Unexpected end of expression")
        if token_type is not None and tok[0] != token_type:
            raise ValueError(f"Expected {token_type} but got {tok[0]}")
        self.pos += 1
        return tok

    def parse(self):
        result = self.parse_expression()
        if self.current() is not None:
            raise ValueError(f"Unexpected token: '{self.current()[1]}'")
        return result

    def parse_expression(self):
        return self.parse_additive()

    def parse_additive(self):
        left = self.parse_multiplicative()
        while self.current() is not None and self.current()[0] in ('PLUS', 'MINUS'):
            op = self.consume()
            right = self.parse_multiplicative()
            if op[0] == 'PLUS':
                left = left + right
            else:
                left = left - right
        return left

    def parse_multiplicative(self):
        left = self.parse_unary()
        while self.current() is not None and self.current()[0] in ('STAR', 'SLASH'):
            op = self.consume()
            right = self.parse_unary()
            if op[0] == 'STAR':
                left = left * right
            else:
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                left = int(left / right) if (left * right >= 0) else -(-left // right if left < 0 else left // -right)
        return left

    def parse_unary(self):
        if self.current() is not None and self.current()[0] == 'MINUS':
            self.consume('MINUS')
            return -self.parse_primary()
        if self.current() is not None and self.current()[0] == 'PLUS':
            self.consume('PLUS')
            return self.parse_primary()
        return self.parse_primary()

    def parse_primary(self):
        tok = self.current()
        if tok is None:
            raise ValueError("Unexpected end of expression")
        if tok[0] == 'NUMBER':
            self.consume('NUMBER')
            return tok[1]
        if tok[0] == 'LPAREN':
            self.consume('LPAREN')
            value = self.parse_expression()
            self.consume('RPAREN')
            return value
        raise ValueError(f"Unexpected token: '{tok[1]}'")


def truncate_divide(a, b):
    if b == 0:
        raise ZeroDivisionError("Division by zero")
    result = a / b
    return int(result) if result >= 0 else -int(-result)


def evaluate(expression):
    if not expression or not expression.strip():
        raise ValueError("Empty expression")
    tokens = tokenize(expression)
    if not tokens:
        raise ValueError("Empty expression")
    parser = Parser(tokens)
    return parser.parse()


def main():
    expression = sys.stdin.read()
    expression = expression.strip()
    try:
        result = evaluate(expression)
        print(result)
        sys.exit(0)
    except ZeroDivisionError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()