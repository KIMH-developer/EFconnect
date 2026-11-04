"""Eligibility rules per programme. Thresholds are set by administrators, not coded here."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ProgrammeRules:
    programme: str
    status: str = "inactive"  # inactive | testing | active
    min_followers: int = 0
    min_account_age_days: int = 0
    min_creator_age_years: int = 18
    requires_identity_verification: bool = True
    allowed_countries: frozenset = frozenset()  # empty = no country enabled yet (deny by default)

    @property
    def is_active(self) -> bool:
        return self.status == "active"

    def country_allowed(self, code: str) -> bool:
        return code.upper() in self.allowed_countries
