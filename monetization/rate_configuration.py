"""Admin-editable earning rates. No rate is hardcoded in business logic."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal


@dataclass(frozen=True)
class ProgrammeRate:
    programme: str
    creator_share: Decimal  # 0..1, share of gross revenue paid to the creator
    enabled: bool = True


class RateConfiguration:
    def __init__(self, rates: dict[str, ProgrammeRate] | None = None):
        self._rates = dict(rates or {})
        self.audit: list[dict] = []

    def get(self, programme: str) -> ProgrammeRate:
        if programme not in self._rates:
            raise KeyError(f"No rate configured for programme '{programme}'")
        return self._rates[programme]

    def set_rate(self, programme: str, creator_share, enabled: bool = True, *, actor: str) -> ProgrammeRate:
        share = Decimal(str(creator_share))
        if not Decimal("0") <= share <= Decimal("1"):
            raise ValueError("creator_share must be between 0 and 1")
        rate = ProgrammeRate(programme, share, enabled)
        self.audit.append({
            "at": datetime.now(timezone.utc).isoformat(), "actor": actor, "programme": programme,
            "creator_share": str(share), "enabled": enabled,
        })
        self._rates[programme] = rate
        return rate

    def to_dict(self) -> dict:
        return {k: {"creator_share": str(v.creator_share), "enabled": v.enabled} for k, v in self._rates.items()}

    @classmethod
    def from_dict(cls, data: dict) -> "RateConfiguration":
        return cls({k: ProgrammeRate(k, Decimal(v["creator_share"]), v.get("enabled", True)) for k, v in data.items()})
