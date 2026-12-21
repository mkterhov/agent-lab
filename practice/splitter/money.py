"""Money is integer cents everywhere. Floats can't represent 0.10 exactly, and
a split that loses or invents a cent is a bug someone will notice."""

import re

_AMOUNT = re.compile(r"(\d+)(?:\.(\d{1,2}))?")


def split_evenly(amount_cents: int, people: int) -> list[int]:
    """Split into `people` parts that add up exactly to `amount_cents`.

    The leftover cents go one each to the first parts, so parts differ by at
    most one cent: 1000 among 3 is [334, 333, 333].
    """
    return split_by_weights(amount_cents, [1] * people)


def split_by_weights(amount_cents: int, weights: list[int]) -> list[int]:
    """Split in proportion to `weights` (2:1:1 gives half to the first).

    Each part is rounded down, then the cents lost to rounding go one each to
    the parts with the largest remainders (ties go to the earlier part). The
    parts always add up exactly to `amount_cents`.
    """
    if amount_cents < 0:
        raise ValueError("amount must not be negative")
    if not weights or any(w < 0 for w in weights) or sum(weights) == 0:
        raise ValueError("weights must be non-negative and not all zero")
    total = sum(weights)
    parts = [amount_cents * w // total for w in weights]
    remainders = [amount_cents * w % total for w in weights]
    leftover = amount_cents - sum(parts)
    by_remainder = sorted(range(len(weights)), key=lambda i: (-remainders[i], i))
    for i in by_remainder[:leftover]:
        parts[i] += 1
    return parts


def parse_amount(text: str) -> int:
    """Parse "12", "12.3" or "12.34" into cents. Anything else is an error."""
    match = _AMOUNT.fullmatch(text.strip())
    if not match:
        raise ValueError(f"not an amount: {text!r} (use 12 or 12.34)")
    whole, fraction = match.groups()
    return int(whole) * 100 + int((fraction or "0").ljust(2, "0"))


def format_cents(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    whole, rest = divmod(abs(cents), 100)
    return f"{sign}{whole}.{rest:02d}"
