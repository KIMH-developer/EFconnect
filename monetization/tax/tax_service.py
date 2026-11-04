from decimal import ROUND_UP, Decimal


class TaxService:
    """Withholding by country, configured by administrators after tax advice. Default is zero."""

    def __init__(self, withholding_by_country: dict | None = None):
        self._rates = {k.upper(): Decimal(str(v)) for k, v in (withholding_by_country or {}).items()}

    def withholding(self, amount_usd: Decimal, country: str) -> Decimal:
        rate = self._rates.get(country.upper(), Decimal("0"))
        return (amount_usd * rate).quantize(Decimal("0.01"), rounding=ROUND_UP)
