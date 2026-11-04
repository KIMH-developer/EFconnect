import hashlib
import hmac
import json


def verify_signature(secret: str, payload: bytes, signature_hex: str) -> bool:
    expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_hex or "")


class WebhookProcessor:
    """Verifies the signature, then handles each event id once.
    Production: keep processed ids in a persistent store (MongoDB/Redis), not in memory."""

    def __init__(self, secret: str, handler):
        self._secret, self._handler, self._seen = secret, handler, set()

    def process(self, payload: bytes, signature: str) -> str:
        if not verify_signature(self._secret, payload, signature):
            raise PermissionError("Invalid webhook signature")
        event = json.loads(payload)
        if event["id"] in self._seen:
            return "duplicate"
        self._handler(event)
        self._seen.add(event["id"])
        return "processed"
