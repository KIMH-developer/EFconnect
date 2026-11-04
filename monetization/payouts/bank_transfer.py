from monetization.payouts.payment_providers import SimulatedProvider


class BankTransferProvider(SimulatedProvider):
    """Simulated. Replace with a verified bank-transfer adapter after provider onboarding."""
    name = "bank_transfer"
    countries = frozenset({"KE", "NG", "GB", "US"})
    currencies = frozenset({"USD", "KES", "NGN", "GBP"})
