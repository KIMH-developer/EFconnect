from dataclasses import dataclass
from enum import Enum


class PayoutMethod(str, Enum):
    BANK_TRANSFER = "bank_transfer"
    MOBILE_MONEY = "mobile_money"


@dataclass(frozen=True)
class PayoutDestination:
    method: PayoutMethod
    provider: str          # name registered in ProviderRegistry
    currency: str
    destination_ref: str   # token or reference from the provider. Never store or log raw account numbers.
