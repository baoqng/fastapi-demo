# bloom-deps:
import sys


def calculate(expression: str) -> float:
    parts = expression.strip().split()
    if len(parts) != 3:
        raise ValueError("invalid input")

    left_str, operator, right_str = parts

    if operator not in ('+', '-', '*', '/'):
        raise ValueError("invalid input")

    try:
        left = float(left_str)
    except (ValueError, TypeError):
        raise ValueError("invalid input")

    try:
        right = float(right_str)
    except (ValueError, TypeError):
        raise ValueError("invalid input")

    if operator == '+':
        return left + right
    elif operator == '-':
        return left - right
    elif operator == '*':
        return left * right
    elif operator == '/':
        if right == 0:
            raise ZeroDivisionError("division by zero")
        return left / right


def main():
    line = sys.stdin.readline()
    if not line:
        print("Error: invalid input", file=sys.stderr)
        sys.exit(1)

    try:
        result = calculate(line)
    except ZeroDivisionError:
        print("Error: division by zero", file=sys.stderr)
        sys.exit(1)
    except ValueError:
        print("Error: invalid input", file=sys.stderr)
        sys.exit(1)

    print(f"{result:.10f}")


if __name__ == "__main__":
    main()