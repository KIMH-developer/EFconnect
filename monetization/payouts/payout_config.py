from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class PayoutConfig:
    min_payout_usd: Decimal
    schedule: str = "monthly"
    enabled_providers: frozenset = frozenset()  # empty = nothing enabled (deny by default)
