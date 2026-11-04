from __future__ import annotations

from decimal import Decimal

from monetization.creator_eligibility import CreatorProfile, check_eligibility
from monetization.earnings_calculator import calculate_creator_earnings
from monetization.earnings_ledger import EarningsLedger, LedgerEntry
from monetization.programme_rules import ProgrammeRules
from monetization.rate_configuration import RateConfiguration


class NotEligible(Exception):
    def __init__(self, reasons):
        self.reasons = list(reasons)
        super().__init__("; ".join(self.reasons))


class MonetizationEngine:
    def __init__(self, rates: RateConfiguration, rules: dict[str, ProgrammeRules], ledger: EarningsLedger):
        self.rates, self.rules, self.ledger = rates, rules, ledger

    def record_revenue(self, creator: CreatorProfile, programme: str, gross_usd: Decimal, reference: str) -> LedgerEntry | None:
        if programme not in self.rules:
            raise NotEligible(["unknown programme"])
        result = check_eligibility(creator, self.rules[programme])
        if not result.eligible:
            raise NotEligible(result.reasons)
        amount = calculate_creator_earnings(gross_usd, self.rates.get(programme))
        if amount <= 0:
            return None
        return self.ledger.add(creator.creator_id, "earning", amount, reference)
