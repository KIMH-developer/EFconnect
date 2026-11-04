from __future__ import annotations

import uuid
from decimal import ROUND_DOWN, Decimal

from monetization.currency.currency_service import CurrencyService
from monetization.earnings_ledger import EarningsLedger
from monetization.payouts.payment_providers import PayoutRequest, ProviderError, ProviderRegistry
from monetization.payouts.payout_config import PayoutConfig
from monetization.payouts.payout_methods import PayoutDestination
from monetization.tax.tax_service import TaxService


class PayoutError(Exception):
    pass


class PayoutService:
    def __init__(self, ledger: EarningsLedger, config: PayoutConfig, registry: ProviderRegistry,
                 currency: CurrencyService, tax: TaxService):
        self.ledger, self.config, self.registry, self.currency, self.tax = ledger, config, registry, currency, tax

    def request_payout(self, creator_id: str, amount_usd, destination: PayoutDestination, country: str) -> dict:
        amount = Decimal(str(amount_usd)).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
        if amount < self.config.min_payout_usd:
            raise PayoutError("amount is below the minimum payout")
        if self.ledger.balance(creator_id) < amount:
            raise PayoutError("insufficient balance")
        if destination.provider not in self.config.enabled_providers:
            raise PayoutError("payout provider is not enabled")
        try:
            provider = self.registry.get(destination.provider)
        except ProviderError as e:
            raise PayoutError(str(e))
        if not provider.supports(country, destination.currency):
            raise PayoutError("provider does not support this country or currency")

        withheld = self.tax.withholding(amount, country)
        net = amount - withheld
        provider_amount = self.currency.usd_to(net, destination.currency)
        payout_id = str(uuid.uuid4())

        self.ledger.add(creator_id, "payout", -amount, payout_id)  # hold funds first
        try:
            result = provider.create_payout(PayoutRequest(
                payout_id, creator_id, provider_amount, destination.currency, country, destination.destination_ref))
        except ProviderError as e:
            self.ledger.add(creator_id, "payout_reversal", amount, payout_id)
            raise PayoutError(str(e))
        return {"payout_id": payout_id, "gross_usd": amount, "withholding_usd": withheld,
                "provider_amount": provider_amount, "currency": destination.currency,
                "status": result.status, "provider_reference": result.provider_reference}
