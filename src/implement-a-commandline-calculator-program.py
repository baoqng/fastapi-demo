import sys
import re
from typing import Union, List, Tuple


def tokenize(expression: str) -> List[Union[str, float]]:
    """
    Tokenize the input expression into numbers and operators.
    Raises ValueError if the expression is malformed.
    """
    tokens = []
    pattern = r'(\d+\.?\d*|\.\d+|[+\-*/]|\s+)'
    matches = re.findall(pattern, expression)
    
    if not matches or ''.join(matches) != expression:
        raise ValueError("invalid expression")
    
    for match in matches:
        if match.isspace():
            continue
        if match in ['+', '-', '*', '/']:
            tokens.append(match)
        else:
            try:
                tokens.append(float(match))
            except ValueError:
                raise ValueError("invalid expression")
    
    if not tokens:
        raise ValueError("invalid expression")
    
    return tokens


def validate_tokens(tokens: List[Union[str, float]]) -> None:
    """
    Validate that tokens form a valid expression structure.
    Raises ValueError if structure is invalid.
    """
    if not tokens:
        raise ValueError("invalid expression")
    
    if isinstance(tokens[0], str):
        raise ValueError("invalid expression")
    
    if isinstance(tokens[-1], str):
        raise ValueError("invalid expression")
    
    for i in range(len(tokens)):
        is_operator = isinstance(tokens[i], str)
        if i % 2 == 0:
            if is_operator:
                raise ValueError("invalid expression")
        else:
            if not is_operator:
                raise ValueError("invalid expression")


def evaluate(tokens: List[Union[str, float]]) -> float:
    """
    Evaluate the tokenized expression respecting operator precedence.
    Raises ValueError for division by zero or invalid expressions.
    """
    validate_tokens(tokens)
    
    tokens_copy = list(tokens)
    
    for op in ['*', '/']:
        i = 0
        while i < len(tokens_copy):
            if isinstance(tokens_copy[i], str) and tokens_copy[i] == op:
                left = tokens_copy[i - 1]
                right = tokens_copy[i + 1]
                
                if op == '*':
                    result = left * right
                else:
                    if right == 0:
                        raise ValueError("division by zero")
                    result = left / right
                
                tokens_copy = tokens_copy[:i-1] + [result] + tokens_copy[i+2:]
                i -= 1
            else:
                i += 1
    
    result = tokens_copy[0]
    i = 1
    while i < len(tokens_copy):
        op = tokens_copy[i]
        operand = tokens_copy[i + 1]
        
        if op == '+':
            result = result + operand
        elif op == '-':
            result = result - operand
        
        i += 2
    
    return result


def main() -> None:
    """
    Read expression from stdin, evaluate it, and print result to stdout.
    """
    try:
        expression = sys.stdin.read().strip()
    except Exception:
        sys.stderr.write("Error: invalid expression\n")
        sys.exit(1)
    
    try:
        tokens = tokenize(expression)
        result = evaluate(tokens)
        print(result)
    except ValueError as e:
        if "division by zero" in str(e):
            sys.stderr.write("Error: division by zero\n")
            sys.exit(1)
        else:
            sys.stderr.write("Error: invalid expression\n")
            sys.exit(1)
    except Exception:
        sys.stderr.write("Error: invalid expression\n")
        sys.exit(1)


if __name__ == "__main__":
    main()