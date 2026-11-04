"""Append-only ledger. Entries are never edited; corrections are new entries."""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

KINDS = {"earning", "payout", "payout_reversal", "adjustment"}


@dataclass(frozen=True)
class LedgerEntry:
    id: str
    creator_id: str
    kind: str
    amount: Decimal  # signed, in the currency below
    currency: str
    reference: str
    created_at: datetime


class EarningsLedger:
    """In-memory implementation. Production: back this with a MongoDB collection (insert-only)."""

    def __init__(self):
        self._entries: list[LedgerEntry] = []

    def add(self, creator_id: str, kind: str, amount: Decimal, reference: str, currency: str = "USD") -> LedgerEntry:
        if kind not in KINDS:
            raise ValueError(f"unknown ledger kind '{kind}'")
        if kind in ("earning", "payout_reversal") and amount <= 0:
            raise ValueError(f"{kind} must be positive")
        if kind == "payout" and amount >= 0:
            raise ValueError("payout must be negative")
        entry = LedgerEntry(str(uuid.uuid4()), creator_id, kind, amount, currency, reference, datetime.now(timezone.utc))
        self._entries.append(entry)
        return entry

    def balance(self, creator_id: str) -> Decimal:
        return sum((e.amount for e in self._entries if e.creator_id == creator_id), Decimal("0.00"))

    def entries(self, creator_id: str) -> list:
        return [e for e in self._entries if e.creator_id == creator_id]
