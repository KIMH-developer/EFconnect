from decimal import ROUND_DOWN, Decimal

from monetization.rate_configuration import ProgrammeRate

CENT = Decimal("0.01")


def calculate_creator_earnings(gross_usd: Decimal, rate: ProgrammeRate) -> Decimal:
    """Creator share of gross revenue, rounded down to the cent so we never overpay."""
    if gross_usd < 0:
        raise ValueError("gross revenue cannot be negative")
    if not rate.enabled:
        return Decimal("0.00")
    return (gross_usd * rate.creator_share).quantize(CENT, rounding=ROUND_DOWN)
