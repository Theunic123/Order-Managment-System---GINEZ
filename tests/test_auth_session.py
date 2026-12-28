import datetime as dt
import unittest

from auth_session import SESSION_TTL, create_session_cookie, read_session_cookie


class AuthSessionTests(unittest.TestCase):
    def test_valid_cookie_restores_only_user_id_until_expiration(self):
        now = dt.datetime(2026, 12, 28, tzinfo=dt.timezone.utc)
        cookie, expires = create_session_cookie("user-17", "test-secret", now)
        self.assertEqual("user-17", read_session_cookie(cookie, "test-secret", now))
        self.assertEqual(SESSION_TTL, expires - now)

    def test_expired_cookie_is_rejected(self):
        now = dt.datetime(2026, 12, 28, tzinfo=dt.timezone.utc)
        cookie, _ = create_session_cookie("user-17", "test-secret", now)
        self.assertIsNone(read_session_cookie(cookie, "test-secret", now + SESSION_TTL))

    def test_tampering_or_wrong_secret_is_rejected(self):
        cookie, _ = create_session_cookie("user-17", "test-secret")
        payload, signature = cookie.split(".")
        changed = ("A" if payload[0] != "A" else "B") + payload[1:]
        self.assertIsNone(read_session_cookie(f"{changed}.{signature}", "test-secret"))
        self.assertIsNone(read_session_cookie(cookie, "different-secret"))

    def test_missing_secret_or_malformed_cookie_is_rejected(self):
        self.assertIsNone(read_session_cookie("anything", "test-secret"))
        self.assertIsNone(read_session_cookie("a.b", ""))
        with self.assertRaises(ValueError):
            create_session_cookie("user-17", "")


if __name__ == "__main__":
    unittest.main()
