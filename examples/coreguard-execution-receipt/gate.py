# SPDX-License-Identifier: AGPL-3.0-only
"""Synthetic fail-closed execution gate for the AIGov x CoreGuard reference.

This is a small demonstration model, not CoreGuard production code.
The published HMAC key demonstrates binding and verification only; it is not
production key management or a trust anchor.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
from pathlib import Path

GATE_VERSION = "cg-poi-gate/0.1"
RECEIPT_SCHEMA = "cg-poi-receipt/0.1"
AUTH_SCHEMA = "cg-poi-demo-authorization/0.1"
DEMO_KEY_ID = "demo-hmac-key-2026"
DEMO_HMAC_KEY = b"SYNTHETIC-DEMO-HMAC-KEY-NOT-A-TRUST-ANCHOR-2026"
DEMO_HMAC_HEX = re.compile(r"[0-9a-f]{64}")
SCOPE_LIMIT = "SYNTHETIC_DEMO_ONLY"
ALLOW_REASON = "INDEPENDENTLY_AUTHORIZED"
PROVES = "gate decision and byte binding only; not execution and not an observed side effect"


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json(value: object) -> bytes:
    """Compact, key-sorted JSON used only for digests in this synthetic model."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def demo_hmac_hex(data: bytes) -> str:
    return hmac.new(DEMO_HMAC_KEY, data, hashlib.sha256).hexdigest()


def is_canonical_demo_hmac_hex(value: object) -> bool:
    """A demo HMAC signature is exactly 64 lowercase hexadecimal characters."""
    return isinstance(value, str) and DEMO_HMAC_HEX.fullmatch(value) is not None


def demo_hmac_matches(signature: object, data: bytes) -> bool:
    """Validate signature shape before constant-time comparison."""
    if not is_canonical_demo_hmac_hex(signature):
        return False
    return hmac.compare_digest(signature, demo_hmac_hex(data))


def sign_authorization(body: dict) -> dict:
    """Sign a demo authorization record with the published synthetic key."""
    if "demo_hmac_sha256" in body:
        raise ValueError("authorization body is already signed")
    signed = dict(body)
    signed["demo_hmac_sha256"] = demo_hmac_hex(canonical_json(body))
    return signed


def make_receipt(body: dict) -> dict:
    receipt = dict(body)
    receipt["receipt_id"] = "demo-receipt-" + sha256_hex(canonical_json(receipt))[:16]
    receipt["receipt_hmac_sha256"] = demo_hmac_hex(canonical_json(receipt))
    return receipt


def verify_receipt(receipt: object) -> list[str]:
    """Check receipt shape, demo HMAC and deterministic receipt id."""
    errors: list[str] = []
    if not isinstance(receipt, dict):
        return ["receipt is not an object"]
    if receipt.get("schema") != RECEIPT_SCHEMA:
        errors.append("receipt schema mismatch")
    if receipt.get("gate_version") != GATE_VERSION:
        errors.append("gate version mismatch")
    if receipt.get("demo_key_id") != DEMO_KEY_ID or receipt.get("binding") != "demo-hmac-sha256":
        errors.append("demo key or binding mismatch")
    if receipt.get("scope_limit") != SCOPE_LIMIT:
        errors.append("scope limit mismatch")
    signature = receipt.get("receipt_hmac_sha256")
    body = {key: value for key, value in receipt.items() if key != "receipt_hmac_sha256"}
    if not demo_hmac_matches(signature, canonical_json(body)):
        errors.append("receipt demo HMAC mismatch")
    body_without_id = {key: value for key, value in body.items() if key != "receipt_id"}
    expected_id = "demo-receipt-" + sha256_hex(canonical_json(body_without_id))[:16]
    if receipt.get("receipt_id") != expected_id:
        errors.append("receipt id mismatch")
    return errors


def evaluate_case(case_dir: Path) -> dict:
    """Evaluate one synthetic case and return a byte-bound, demo-signed receipt."""
    case_dir = Path(case_dir)
    case = json.loads((case_dir / "case.json").read_text(encoding="utf-8"))
    enrolled = case["enrolled"]
    payload_bytes = (case_dir / case["payload_file"]).read_bytes()
    evidence_bytes = (case_dir / case["evidence_file"]).read_bytes()
    payload_sha = sha256_hex(payload_bytes)
    evidence_sha = sha256_hex(evidence_bytes)
    try:
        evidence = json.loads(evidence_bytes.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        evidence = {}
    aigov_verdict = evidence.get("aigov_verdict") if isinstance(evidence, dict) else None

    deny: list[str] = []
    if payload_sha != enrolled["payload_sha256"]:
        deny.append("PAYLOAD_TAMPERED")
    if evidence_sha != enrolled["evidence_sha256"]:
        deny.append("EVIDENCE_TAMPERED")
    if aigov_verdict != "VALID":
        deny.append("AIGOV_BLOCKED")

    auth_name = case.get("authorization_file")
    auth_path = case_dir / auth_name if auth_name else None
    authorization = None
    if auth_path is not None and auth_path.exists():
        try:
            authorization = json.loads(auth_path.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError):
            authorization = {"invalid": "not valid JSON"}

    auth_present = authorization is not None
    auth_id = authorization.get("authorization_id") if isinstance(authorization, dict) else None
    auth_verified = False
    missing_reason = None

    if authorization is None:
        missing_reason = "AUTHORIZATION_MISSING"
    else:
        authenticated = False
        if (
            isinstance(authorization, dict)
            and authorization.get("schema") == AUTH_SCHEMA
            and authorization.get("demo_key_id") == DEMO_KEY_ID
        ):
            signature = authorization.get("demo_hmac_sha256")
            body = {key: value for key, value in authorization.items() if key != "demo_hmac_sha256"}
            if demo_hmac_matches(signature, canonical_json(body)):
                authenticated = True
            else:
                deny.append("AUTHORIZATION_SIGNATURE_INVALID")
        else:
            deny.append("AUTHORIZATION_SIGNATURE_INVALID")

        if authenticated:
            binding_ok = True
            if (
                authorization.get("payload_sha256") != payload_sha
                or authorization.get("payload_sha256") != enrolled["payload_sha256"]
            ):
                deny.append("PAYLOAD_BINDING_MISMATCH")
                binding_ok = False
            if (
                authorization.get("evidence_sha256") != evidence_sha
                or authorization.get("evidence_sha256") != enrolled["evidence_sha256"]
            ):
                deny.append("EVIDENCE_BINDING_MISMATCH")
                binding_ok = False
            auth_verified = binding_ok

    if deny:
        decision = "DENY"
        reasons = list(deny) + ([missing_reason] if missing_reason is not None else [])
    elif missing_reason is not None:
        decision = "HOLD"
        reasons = [missing_reason]
    else:
        decision = "ALLOW"
        reasons = [ALLOW_REASON]

    return make_receipt(
        {
            "schema": RECEIPT_SCHEMA,
            "gate_version": GATE_VERSION,
            "decision": decision,
            "reasons": reasons,
            "payload_sha256": payload_sha,
            "evidence_sha256": evidence_sha,
            "aigov_verdict_context": aigov_verdict,
            "authorization_id": auth_id,
            "authorization_present": auth_present,
            "authorization_verified": auth_verified,
            "demo_key_id": DEMO_KEY_ID,
            "binding": "demo-hmac-sha256",
            "scope_limit": SCOPE_LIMIT,
            "proves": PROVES,
        }
    )
