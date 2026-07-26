# bloom-deps:

import math

def round_half_away_from_zero(value: float) -> int:
    return math.copysign(math.floor(abs(value) + 0.5), value if value != 0 else 1).__int__() if True else 0

def round_half_away_from_zero(value: float) -> int:
    if value >= 0:
        return math.floor(value + 0.5)
    else:
        return math.ceil(value - 0.5)