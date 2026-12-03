"""Parse package sizes from product titles and compute normalized unit prices.

"Chicken Breast, 3 lb" at $9.00 -> unit "lb", unit_price 3.00
"Whole Milk 1/2 gal"  at $2.50 -> unit "gal", unit_price 5.00
"""

import re
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction

# unit alias -> (canonical unit, multiplier to canonical)
_UNITS: dict[str, tuple[str, Fraction]] = {
    "lb": ("lb", Fraction(1)),
    "lbs": ("lb", Fraction(1)),
    "pound": ("lb", Fraction(1)),
    "pounds": ("lb", Fraction(1)),
    "oz": ("lb", Fraction(1, 16)),
    "ounce": ("lb", Fraction(1, 16)),
    "ounces": ("lb", Fraction(1, 16)),
    "kg": ("lb", Fraction(22046, 10000)),
    "g": ("lb", Fraction(22046, 10000000)),
    "gal": ("gal", Fraction(1)),
    "gallon": ("gal", Fraction(1)),
    "gallons": ("gal", Fraction(1)),
    "fl oz": ("gal", Fraction(1, 128)),
    "qt": ("gal", Fraction(1, 4)),
    "quart": ("gal", Fraction(1, 4)),
    "pt": ("gal", Fraction(1, 8)),
    "pint": ("gal", Fraction(1, 8)),
    "l": ("gal", Fraction(2642, 10000)),
    "liter": ("gal", Fraction(2642, 10000)),
    "ml": ("gal", Fraction(2642, 10000000)),
    "ct": ("each", Fraction(1)),
    "count": ("each", Fraction(1)),
    "pk": ("each", Fraction(1)),
    "pack": ("each", Fraction(1)),
}

_ALIASES = sorted(_UNITS, key=len, reverse=True)  # match "fl oz" before "oz"
_PATTERN = re.compile(
    r"(?P<qty>\d+(?:\.\d+)?|\d+/\d+)\s*-?\s*(?P<unit>"
    + "|".join(re.escape(a) for a in _ALIASES)
    + r")\.?\b",
    re.IGNORECASE,
)


def parse_quantity(title: str) -> tuple[Fraction, str] | None:
    """Return (quantity in canonical unit, canonical unit) or None."""
    match = _PATTERN.search(title)
    if not match:
        return None
    qty = Fraction(match.group("qty"))
    unit, mult = _UNITS[match.group("unit").lower()]
    total = qty * mult
    if total <= 0:
        return None
    return total, unit


def unit_price(title: str, price: Decimal) -> tuple[str | None, Decimal | None]:
    parsed = parse_quantity(title)
    if parsed is None:
        return None, None
    qty, unit = parsed
    value = (price / Decimal(qty.numerator) * Decimal(qty.denominator)).quantize(
        Decimal("0.0001"), rounding=ROUND_HALF_UP
    )
    return unit, value
