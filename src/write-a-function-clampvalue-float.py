# bloom-deps:

def clamp(value: float, lo: float, hi: float) -> float:
    """
    Returns value constrained to the range [lo, hi].
    
    If value < lo, return lo.
    If value > hi, return hi.
    Otherwise, return value unchanged.
    
    Args:
        value: The value to clamp
        lo: The lower bound (inclusive)
        hi: The upper bound (inclusive)
        
    Returns:
        The clamped value within [lo, hi]
    """
    if value < lo:
        return lo
    elif value > hi:
        return hi
    else:
        return value