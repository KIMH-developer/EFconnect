import json
import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from monetization.creator_eligibility import CreatorProfile, check_eligibility
from monetization.currency.currency_service import CurrencyService
from monetization.currency.exchange_rates import ExchangeRates
from monetization.earnings_calculator import calculate_creator_earnings
from monetization.earnings_ledger import EarningsLedger
from monetization.monetization_engine import MonetizationEngine, NotEligible
from monetization.payouts.kcb_provider import KCBProvider
from monetization.payouts.payment_providers import ProviderRegistry
from monetization.payouts.payment_webhooks import WebhookProcessor, verify_signature
from monetization.payouts.payout_config import PayoutConfig
from monetization.payouts.payout_methods import PayoutDestination, PayoutMethod
from monetization.payouts.payout_service import PayoutError, PayoutService
from monetization.programme_rules import ProgrammeRules
from monetization.rate_configuration import ProgrammeRate, RateConfiguration
from monetization.tax.tax_service import TaxService

D = Decimal


def make_world():
    rates = RateConfiguration()
    rates.set_rate("ads", "0.70", actor="test-admin")
    rules = {"ads": ProgrammeRules("ads", "active", 1000, 30, 18, True, frozenset({"KE"}))}
    ledger = EarningsLedger()
    engine = MonetizationEngine(rates, rules, ledger)
    fx = ExchangeRates()
    fx.set_rate("USD", "KES", "130", actor="test-admin")
    registry = ProviderRegistry()
    registry.register(KCBProvider())
    svc = PayoutService(ledger, PayoutConfig(D("50"), enabled_providers=frozenset({"kcb_bank"})),
                        registry, CurrencyService(fx), TaxService({"KE": "0.05"}))
    return engine, ledger, svc


GOOD = CreatorProfile("c1", 5000, 90, 25, True, "KE")
DEST = PayoutDestination(PayoutMethod.BANK_TRANSFER, "kcb_bank", "KES", "tok_demo")


class MonetizationTests(unittest.TestCase):
    def test_eligibility_reasons(self):
        rules = ProgrammeRules("ads", "active", 1000, 30, 18, True, frozenset({"KE"}))
        self.assertTrue(check_eligibility(GOOD, rules).eligible)
        bad = CreatorProfile("c2", 10, 1, 17, False, "ZZ")
        self.assertEqual(len(check_eligibility(bad, rules).reasons), 5)

    def test_earnings_round_down(self):
        self.assertEqual(calculate_creator_earnings(D("10.01"), ProgrammeRate("ads", D("0.7"))), D("7.00"))
        self.assertEqual(calculate_creator_earnings(D("10"), ProgrammeRate("ads", D("0.7"), False)), D("0.00"))

    def test_rate_bounds_and_audit(self):
        cfg = RateConfiguration()
        with self.assertRaises(ValueError):
            cfg.set_rate("ads", "1.5", actor="a")
        cfg.set_rate("ads", "0.5", actor="a")
        self.assertEqual(len(cfg.audit), 1)

    def test_not_eligible_blocks_earning(self):
        engine, ledger, _ = make_world()
        with self.assertRaises(NotEligible):
            engine.record_revenue(CreatorProfile("c3", 1, 1, 30, True, "KE"), "ads", D("10"), "r1")
        self.assertEqual(ledger.balance("c3"), D("0"))

    def test_full_payout_flow(self):
        engine, ledger, svc = make_world()
        engine.record_revenue(GOOD, "ads", D("100"), "rev-1")  # 70.00
        self.assertEqual(ledger.balance("c1"), D("70.00"))
        out = svc.request_payout("c1", "50", DEST, "KE")
        self.assertEqual(out["withholding_usd"], D("2.50"))
        self.assertEqual(out["provider_amount"], D("6175.00"))
        self.assertEqual(out["status"], "simulated")
        self.assertEqual(ledger.balance("c1"), D("20.00"))

    def test_payout_guards(self):
        engine, ledger, svc = make_world()
        engine.record_revenue(GOOD, "ads", D("100"), "rev-1")
        with self.assertRaises(PayoutError):
            svc.request_payout("c1", "10", DEST, "KE")      # below minimum
        with self.assertRaises(PayoutError):
            svc.request_payout("c1", "500", DEST, "KE")     # above balance
        with self.assertRaises(PayoutError):
            svc.request_payout("c1", "50", PayoutDestination(PayoutMethod.MOBILE_MONEY, "mobile_money", "KES", "t"), "KE")

    def test_kcb_live_is_refused(self):
        with self.assertRaises(NotImplementedError):
            KCBProvider(live=True)

    def test_webhook_signature_and_replay(self):
        import hashlib, hmac
        body = json.dumps({"id": "evt_1", "type": "payout.paid"}).encode()
        sig = hmac.new(b"s3cret", body, hashlib.sha256).hexdigest()
        self.assertTrue(verify_signature("s3cret", body, sig))
        self.assertFalse(verify_signature("s3cret", body, "bad"))
        seen = []
        proc = WebhookProcessor("s3cret", seen.append)
        self.assertEqual(proc.process(body, sig), "processed")
        self.assertEqual(proc.process(body, sig), "duplicate")
        with self.assertRaises(PermissionError):
            proc.process(body, "bad")
        self.assertEqual(len(seen), 1)


if __name__ == "__main__":
    unittest.main()
