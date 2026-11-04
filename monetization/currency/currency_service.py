from decimal import ROUND_DOWN, Decimal

from monetization.currency.exchange_rates import ExchangeRates

ACCOUNTING_CURRENCY = "USD"


class CurrencyService:
    """All accounting is in USD. Convert only when a payout provider needs another currency."""

    def __init__(self, rates: ExchangeRates):
        self.rates = rates

    def usd_to(self, amount_usd: Decimal, currency: str) -> Decimal:
        return (amount_usd * self.rates.get_rate(ACCOUNTING_CURRENCY, currency)).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
