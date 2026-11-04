from __future__ import annotations

from dataclasses import dataclass, field

from monetization.programme_rules import ProgrammeRules


@dataclass(frozen=True)
class CreatorProfile:
    creator_id: str
    followers: int
    account_age_days: int
    age_years: int
    identity_verified: bool
    country: str


@dataclass
class EligibilityResult:
    eligible: bool
    reasons: list = field(default_factory=list)


def check_eligibility(creator: CreatorProfile, rules: ProgrammeRules) -> EligibilityResult:
    reasons = []
    if not rules.is_active:
        reasons.append("programme is not active")
    if creator.followers < rules.min_followers:
        reasons.append("not enough followers")
    if creator.account_age_days < rules.min_account_age_days:
        reasons.append("account too new")
    if creator.age_years < rules.min_creator_age_years:
        reasons.append("age requirement not met")
    if rules.requires_identity_verification and not creator.identity_verified:
        reasons.append("identity not verified")
    if not rules.country_allowed(creator.country):
        reasons.append("programme not available in this country")
    return EligibilityResult(not reasons, reasons)
