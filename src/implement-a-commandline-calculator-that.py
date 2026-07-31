# bloom-deps:
import sys


def main():
    line = sys.stdin.readline()
    parts = line.strip().split()
    if len(parts) != 3:
        print("Error: invalid input", file=sys.stderr)
        sys.exit(1)

    left_str, operator, right_str = parts

    try:
        left = float(left_str)
    except ValueError:
        print("Error: invalid input", file=sys.stderr)
        sys.exit(1)

    try:
        right = float(right_str)
    except ValueError:
        print("Error: invalid input", file=sys.stderr)
        sys.exit(1)

    if operator not in ("+", "-", "*", "/"):
        print("Error: invalid input", file=sys.stderr)
        sys.exit(1)

    if operator == "/":
        if right == 0:
            print("Error: division by zero", file=sys.stderr)
            sys.exit(1)
        result = left / right
    elif operator == "+":
        result = left + right
    elif operator == "-":
        result = left - right
    elif operator == "*":
        result = left * right

    if result == int(result):
        print(int(result))
    else:
        print(result)


if __name__ == "__main__":
    main()