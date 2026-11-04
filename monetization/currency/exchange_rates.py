from __future__ import annotations

from decimal import Decimal


class ExchangeRates:
    """Admin-configurable rates. Fill from your chosen rate source; nothing is hardcoded."""

    def __init__(self):
        self._rates: dict[tuple[str, str], Decimal] = {}

    def set_rate(self, base: str, quote: str, rate, *, actor: str) -> None:
        value = Decimal(str(rate))
        if value <= 0:
            raise ValueError("rate must be positive")
        self._rates[(base.upper(), quote.upper())] = value

    def get_rate(self, base: str, quote: str) -> Decimal:
        base, quote = base.upper(), quote.upper()
        if base == quote:
            return Decimal("1")
        if (base, quote) not in self._rates:
            raise KeyError(f"No exchange rate for {base}->{quote}")
        return self._rates[(base, quote)]
