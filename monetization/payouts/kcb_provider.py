from monetization.payouts.payment_providers import SimulatedProvider


class KCBProvider(SimulatedProvider):
    """Simulated KCB option for Kenya.

    Live use needs KCB's verified API access, a signed agreement, secure credentials from the
    environment and sandbox testing. Until then live mode is refused.
    """
    name = "kcb_bank"
    countries = frozenset({"KE"})
    currencies = frozenset({"KES", "USD"})

    def __init__(self, live: bool = False):
        if live:
            raise NotImplementedError("Live KCB integration is not implemented. Use sandbox adapters first.")
