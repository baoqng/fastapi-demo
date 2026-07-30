# bloom-deps:

import sys

def calculate(expression: str) -> str:
    parts = expression.strip().split()
    if len(parts) != 3:
        return "Error: invalid input"
    
    left_str, op, right_str = parts
    
    if op not in ('+', '-', '*', '/'):
        return "Error: invalid input"
    
    try:
        left = float(left_str)
        right = float(right_str)
    except ValueError:
        return "Error: invalid input"
    
    if op == '+':
        result = left + right
    elif op == '-':
        result = left - right
    elif op == '*':
        result = left * right
    elif op == '/':
        if right == 0:
            return "Error: division by zero"
        result = left / right
    
    if result == int(result):
        return str(int(result))
    return str(result)


def main():
    while True:
        try:
            line = input("> ")
        except EOFError:
            break
        
        stripped = line.strip()
        if stripped.lower() == 'exit':
            break
        
        print(calculate(stripped))


if __name__ == "__main__":
    main()