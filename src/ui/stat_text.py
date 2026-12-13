"""Player power as every screen shows it: at most one decimal, whole numbers whole."""

from decimal import ROUND_HALF_UP, Decimal


def format_power(value: float) -> str:
    """Power to one decimal, halves up ("66", "52.2", 51 × 1.05 -> "53.6")."""
    # Round away float noise first (53.550000000000004, 55.649999999999999) so a
    # value that is exactly a half on paper rounds up.
    tenths = Decimal(repr(round(value, 8))).quantize(Decimal("0.1"), ROUND_HALF_UP)
    text = f"{tenths:f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def format_power_change(amount: float) -> str:
    """A signed power change ("+2", "+0.5", "-3")."""
    text = format_power(abs(amount))
    return f"-{text}" if amount < 0 and text != "0" else f"+{text}"
