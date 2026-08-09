# bloom-deps:

def calculate(a: float, operator: str, b: float) -> float:
    if operator not in ('+', '-', '*', '/'):
        raise TypeError(f"Invalid operator: {operator}")
    if operator == '/' and b == 0:
        raise ZeroDivisionError("Division by zero")
    if operator == '+':
        return a + b
    elif operator == '-':
        return a - b
    elif operator == '*':
        return a * b
    else:
        return a / b