import os
import unittest
from datetime import timedelta

os.environ.setdefault("JWT_SECRET", "test-secret-not-for-production")

from app.core.security import create_token, decode_token, hash_password, verify_password  # noqa: E402


class SecurityTests(unittest.TestCase):
    def test_password_roundtrip(self):
        h = hash_password("correct horse")
        self.assertTrue(verify_password("correct horse", h))
        self.assertFalse(verify_password("wrong", h))

    def test_token_roundtrip(self):
        t = create_token("abc", "access", timedelta(minutes=5))
        self.assertEqual(decode_token(t, "access")["sub"], "abc")
