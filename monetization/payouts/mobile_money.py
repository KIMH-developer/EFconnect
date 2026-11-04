from monetization.payouts.payment_providers import SimulatedProvider


class MobileMoneyProvider(SimulatedProvider):
    """Simulated. Replace with a verified mobile-money adapter after provider onboarding."""
    name = "mobile_money"
    countries = frozenset({"KE", "TZ", "UG", "GH"})
    currencies = frozenset({"KES", "TZS", "UGX", "GHS", "USD"})
