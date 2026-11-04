from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal


class ProviderError(Exception):
    pass


@dataclass(frozen=True)
class PayoutRequest:
    payout_id: str
    creator_id: str
    amount: Decimal
    currency: str
    country: str
    destination_ref: str


@dataclass(frozen=True)
class PayoutResult:
    provider_reference: str
    status: str  # simulated | pending | paid | failed
    message: str = ""


class PaymentProvider(ABC):
    name: str = ""
    countries: frozenset = frozenset()
    currencies: frozenset = frozenset()

    def supports(self, country: str, currency: str) -> bool:
        return country.upper() in self.countries and currency.upper() in self.currencies

    @abstractmethod
    def create_payout(self, request: PayoutRequest) -> PayoutResult: ...


class SimulatedProvider(PaymentProvider):
    """Moves no money. For demos and sandbox tests only."""

    def create_payout(self, request: PayoutRequest) -> PayoutResult:
        return PayoutResult(f"sim-{request.payout_id}", "simulated", "No real transfer was made")


class ProviderRegistry:
    def __init__(self):
        self._providers: dict[str, PaymentProvider] = {}

    def register(self, provider: PaymentProvider) -> None:
        self._providers[provider.name] = provider

    def get(self, name: str) -> PaymentProvider:
        if name not in self._providers:
            raise ProviderError(f"provider '{name}' is not registered")
        return self._providers[name]
