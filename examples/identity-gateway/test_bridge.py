import json
from pathlib import Path
import time
import unittest
from types import SimpleNamespace
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from bridge import Bridge, Provider, Request


class FakeIntegration:
    def __init__(self):
        self.calls = []
        self.effects = []
        self.allowed = True

    def call(self, tool, arguments, call_id, approval_id):
        self.calls.append((tool, arguments, call_id, approval_id))
        return SimpleNamespace(decision=SimpleNamespace(value="ALLOW" if self.allowed else "DENY"),
                               authorization="signed" if self.allowed else None)

    def request_approval(self, tool, args, call_id):
        return SimpleNamespace(event_id="pending", decision=SimpleNamespace(value="ALLOW"), authorization=None)

    def approve(self, name, pending, tool, args, call_id, approve=True):
        return SimpleNamespace(decision=SimpleNamespace(value="ALLOW"), event_id="approval")

    def execute(self, tool, arguments, decision):
        self.effects.append((tool, arguments))
        return SimpleNamespace(executed=True, receipt_recorded=True)


class BridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.public = cls.key.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode()

    def setUp(self):
        self.core = FakeIntegration()
        self.bridge = Bridge(Provider("https://issuer.example/", "api", self.public),
                             {"ref": Request("alice", "update_ticket", {"ticket_id": "T1"}, "call", "approval")},
                             self.core)

    def token(self, **overrides):
        claims = {"iss": "https://issuer.example/", "aud": "api", "sub": "alice", "exp": int(time.time()) + 120}
        claims.update(overrides)
        return jwt.encode(claims, self.key, algorithm="RS256")

    def test_allowed(self):
        self.assertEqual(self.bridge.execute(self.token(), "ref"),
                         {"executed": True, "receipt_recorded": True})
        self.assertEqual(len(self.core.effects), 1)
        self.assertEqual(self.core.calls[0][2:], ("call", "approval"))

    def test_wrong_issuer_audience_expiry(self):
        for claims in ({"iss": "other"}, {"aud": "other"}, {"exp": 1}):
            with self.subTest(claims=claims), self.assertRaises(jwt.PyJWTError):
                self.bridge.execute(self.token(**claims), "ref")
        self.assertFalse(self.core.calls)

    def test_subject_and_reference_binding(self):
        for token, ref in ((self.token(sub="bob"), "ref"), (self.token(), "missing")):
            with self.assertRaises(PermissionError):
                self.bridge.execute(token, ref)
        self.assertFalse(self.core.calls)

    def test_core_denial(self):
        self.core.allowed = False
        with self.assertRaises(PermissionError):
            self.bridge.execute(self.token(), "ref")
        self.assertFalse(self.core.effects)

    def test_review_requires_distinct_bound_reviewer(self):
        self.bridge.requests["review"] = Request("alice", "update_ticket", {"ticket_id": "T2"},
                                                 "call2", reviewer_subject="bob")
        with self.assertRaises(PermissionError):
            self.bridge.review(self.token(), "review", True)
        with self.assertRaises(PermissionError):
            self.bridge.execute(self.token(), "review")
        self.assertTrue(self.bridge.review(self.token(sub="bob"), "review", True)["approved"])
        self.assertTrue(self.bridge.execute(self.token(), "review")["executed"])
        with self.assertRaises(PermissionError):
            self.bridge.review(self.token(sub="bob"), "review", True)

    def test_rejected_review_cannot_execute(self):
        self.bridge.requests["review"] = Request("alice", "update_ticket", {"ticket_id": "T2"},
                                                 "call2", reviewer_subject="bob")
        self.bridge.review(self.token(sub="bob"), "review", False)
        with self.assertRaises(PermissionError):
            self.bridge.execute(self.token(), "review")

    def test_invalid_signature(self):
        other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        token = jwt.encode({"iss": "https://issuer.example/", "aud": "api", "sub": "alice",
                            "exp": int(time.time()) + 120}, other, algorithm="RS256")
        with self.assertRaises(jwt.PyJWTError):
            self.bridge.execute(token, "ref")
        self.assertFalse(self.core.calls)

    def test_algorithm_rejected(self):
        token = jwt.encode({"sub": "alice"}, "a" * 32, algorithm="HS256")
        with self.assertRaises(jwt.PyJWTError):
            self.bridge.execute(token, "ref")
        self.assertFalse(self.core.calls)


class RealmFixtureTests(unittest.TestCase):
    def test_demo_users_have_required_profile_fields(self):
        realm = json.loads(Path(__file__).with_name("realm.json").read_text(encoding="utf-8"))
        users = {user["username"]: user for user in realm["users"]}
        for username in ("alice", "reviewer"):
            with self.subTest(username=username):
                self.assertTrue(users[username]["firstName"])
                self.assertTrue(users[username]["lastName"])
                self.assertEqual(users[username]["email"], f"{username}@example.test")


if __name__ == "__main__":
    unittest.main()
