# bloom-deps:

import sys
import re


def tokenize(expression: str) -> list:
    tokens = []
    i = 0
    s = expression.strip()
    while i < len(s):
        if s[i].isspace():
            i += 1
            continue
        if s[i] in '+-*/':
            tokens.append(('OP', s[i]))
            i += 1
        elif s[i].isdigit() or s[i] == '.':
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == '.'):
                j += 1
            num_str = s[i:j]
            try:
                value = float(num_str)
            except ValueError:
                raise ValueError(f"Invalid number: {num_str}")
            tokens.append(('NUM', value))
            i = j
        else:
            raise ValueError(f"Unexpected character: {s[i]!r}")
    return tokens


def parse_expression(tokens: list, pos: int):
    left, pos = parse_term(tokens, pos)
    while pos < len(tokens) and tokens[pos] == ('OP', '+') or \
          pos < len(tokens) and tokens[pos] == ('OP', '-'):
        op = tokens[pos][1]
        pos += 1
        right, pos = parse_term(tokens, pos)
        if op == '+':
            left = left + right
        else:
            left = left - right
    return left, pos


def parse_term(tokens: list, pos: int):
    left, pos = parse_factor(tokens, pos)
    while pos < len(tokens) and (tokens[pos] == ('OP', '*') or tokens[pos] == ('OP', '/')):
        op = tokens[pos][1]
        pos += 1
        right, pos = parse_factor(tokens, pos)
        if op == '*':
            left = left * right
        else:
            if right == 0.0:
                raise ZeroDivisionError("Division by zero")
            left = left / right
    return left, pos


def parse_factor(tokens: list, pos: int):
    if pos >= len(tokens):
        raise ValueError("Unexpected end of expression")
    token = tokens[pos]
    if token[0] == 'NUM':
        return token[1], pos + 1
    raise ValueError(f"Expected number but got {token!r}")


def evaluate(expression: str) -> float:
    if not expression.strip():
        raise ValueError("Empty expression")
    tokens = tokenize(expression)
    if not tokens:
        raise ValueError("Empty expression")
    result, pos = parse_expression(tokens, 0)
    if pos != len(tokens):
        raise ValueError(f"Unexpected token at position {pos}: {tokens[pos]!r}")
    return result


def main():
    line = sys.stdin.readline()
    expression = line.strip()
    try:
        result = evaluate(expression)
        print(f"{result:.2f}")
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


if __name__ == "__main__":
    main()