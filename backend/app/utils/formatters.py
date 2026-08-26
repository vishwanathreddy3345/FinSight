from datetime import datetime, date
from typing import Union

def format_currency_inr(amount: float) -> str:
    """Format a number to Indian Rupee standard format (e.g. ₹1,25,000.00)."""
    sign = "-" if amount < 0 else ""
    amount_abs = abs(amount)
    s = f"{amount_abs:.2f}"
    parts = s.split(".")
    integer_part = parts[0]
    decimal_part = parts[1]

    if len(integer_part) <= 3:
        formatted = integer_part
    else:
        last3 = integer_part[-3:]
        other = integer_part[:-3]
        groups = []
        while len(other) > 2:
            groups.insert(0, other[-2:])
            other = other[:-2]
        if other:
            groups.insert(0, other)
        formatted = ",".join(groups) + "," + last3

    return f"{sign}₹{formatted}.{decimal_part}"

def parse_date(d: Union[str, date, datetime]) -> date:
    if isinstance(d, datetime):
        return d.date()
    if isinstance(d, date):
        return d
    if isinstance(d, str):
        return datetime.fromisoformat(d.replace("Z", "")).date()
    raise ValueError(f"Cannot parse date: {d}")
