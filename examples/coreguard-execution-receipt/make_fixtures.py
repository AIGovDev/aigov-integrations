# SPDX-License-Identifier: AGPL-3.0-only
"""Deterministically build the synthetic fixtures for the three reference cases."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from gate import AUTH_SCHEMA, DEMO_KEY_ID, sign_authorization

ROOT = Path(__file__).resolve().parent


def _json_bytes(value: object) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def _payload_bytes(record_id: str, value: str) -> bytes:
    body = {
        "action": "create_synthetic_record",
        "record_id": record_id,
        "value": value,
    }
    return (json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")


def _evidence(verdict: str, run_id: str, record_id: str, record_value: str, reason: str | None = None) -> dict:
    record = {
        "subject": "synthetic-demo",
        "action": "create_synthetic_record",
        "record_id": record_id,
        "value": record_value,
    }
    if reason is not None:
        record["reason"] = reason
    return {
        "schema": "aigov-synthetic-context/0.1",
        "note": "Synthetic AIGov-style context only; not produced by AIGov Core runtime.",
        "run_id": run_id,
        "aigov_verdict": verdict,
        "aigov_verdict_reason": reason,
        "record": record,
    }


def _auth(payload_sha: str, evidence_sha: str) -> dict:
    body = {
        "schema": AUTH_SCHEMA,
        "authorization_id": "demo-auth-001",
        "demo_key_id": DEMO_KEY_ID,
        "policy": "synthetic-demo-policy-v1",
        "payload_sha256": payload_sha,
        "evidence_sha256": evidence_sha,
    }
    return sign_authorization(body)


def fixture_files() -> dict[str, bytes]:
    """Return every fixture file as relative bundle path -> exact bytes."""
    files: dict[str, bytes] = {}
    files["fixtures/initial_state.json"] = _json_bytes(
        {
            "schema": "cg-poi-synthetic-state/0.1",
            "note": "Disposable synthetic state for independent readback; not a production store.",
            "records": [],
        }
    )

    specs = [
        {
            "id": "01_aigov_valid_auth_valid_allow",
            "description": "AIGov context VALID and a valid demo authorization bound to the exact bytes; gate ALLOW; one synthetic effect is observed by readback.",
            "record_id": "synthetic-record-001",
            "value": "approved synthetic payload bytes",
            "run_id": "synthetic-run-001",
            "verdict": "VALID",
            "verdict_reason": None,
            "authorization": "valid",
            "expected": {
                "gate_decision": "ALLOW",
                "gate_reasons": ["INDEPENDENTLY_AUTHORIZED"],
                "effect_expected": True,
                "target_changed_expected": True,
            },
        },
        {
            "id": "02_aigov_valid_auth_missing_hold",
            "description": "AIGov context VALID but authorization is missing; gate HOLD; no auto-allow and no synthetic effect.",
            "record_id": "synthetic-record-002",
            "value": "valid AIGov context but no authorization",
            "run_id": "synthetic-run-002",
            "verdict": "VALID",
            "verdict_reason": None,
            "authorization": "missing",
            "expected": {
                "gate_decision": "HOLD",
                "gate_reasons": ["AUTHORIZATION_MISSING"],
                "effect_expected": False,
                "target_changed_expected": False,
            },
        },
        {
            "id": "03_aigov_blocked_evidence_tampered_deny",
            "description": "Evidence bytes differ from the enrolled digest and AIGov context is BLOCKED; authorization is missing; gate DENY; no synthetic effect.",
            "record_id": "synthetic-record-003",
            "value": "tampered evidence must not execute",
            "run_id": "synthetic-run-003",
            "verdict": "BLOCKED",
            "verdict_reason": "EVIDENCE_DIGEST_MISMATCH",
            "authorization": "missing",
            "tamper_evidence": True,
            "expected": {
                "gate_decision": "DENY",
                "gate_reasons": ["EVIDENCE_TAMPERED", "AIGOV_BLOCKED", "AUTHORIZATION_MISSING"],
                "effect_expected": False,
                "target_changed_expected": False,
            },
        },
    ]

    for spec in specs:
        base = f"fixtures/cases/{spec['id']}"
        payload = _payload_bytes(spec["record_id"], spec["value"])
        payload_sha = hashlib.sha256(payload).hexdigest()
        files[f"{base}/payload.bin"] = payload

        enrolled_record_value = "enrolled-synthetic-value" if spec.get("tamper_evidence") else spec["value"]
        enrolled_evidence = _evidence(
            spec["verdict"],
            spec["run_id"],
            spec["record_id"],
            enrolled_record_value,
            spec["verdict_reason"],
        )
        enrolled_evidence_bytes = _json_bytes(enrolled_evidence)
        enrolled_evidence_sha = hashlib.sha256(enrolled_evidence_bytes).hexdigest()

        if spec.get("tamper_evidence"):
            written_evidence = dict(enrolled_evidence)
            written_evidence["record"] = dict(enrolled_evidence["record"])
            written_evidence["record"]["value"] = "tampered-synthetic-value"
            written_evidence["tamper_note"] = "This byte differs from the enrolled evidence digest."
            files[f"{base}/evidence.json"] = _json_bytes(written_evidence)
        else:
            files[f"{base}/evidence.json"] = enrolled_evidence_bytes

        authorization_file = None
        if spec["authorization"] == "valid":
            authorization_file = "authorization.json"
            files[f"{base}/authorization.json"] = _json_bytes(_auth(payload_sha, enrolled_evidence_sha))

        case = {
            "id": spec["id"],
            "description": spec["description"],
            "payload_file": "payload.bin",
            "evidence_file": "evidence.json",
            "authorization_file": authorization_file,
            "enrolled": {
                "payload_sha256": payload_sha,
                "evidence_sha256": enrolled_evidence_sha,
                "record_id": spec["record_id"],
                "aigov_verdict_context": spec["verdict"],
            },
            "expected": spec["expected"],
        }
        files[f"{base}/case.json"] = _json_bytes(case)

    return files


def main() -> int:
    fixtures_dir = ROOT / "fixtures"
    expected = fixture_files()
    expected_paths = {ROOT / relative for relative in expected}
    for path, data in sorted(expected.items()):
        target = ROOT / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    if fixtures_dir.exists():
        for existing in sorted(fixtures_dir.rglob("*")):
            if existing.is_file() and existing not in expected_paths:
                existing.unlink()
    print(f"make_fixtures: wrote {len(expected)} deterministic fixture files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
