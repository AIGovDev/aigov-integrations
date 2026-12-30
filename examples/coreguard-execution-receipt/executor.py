# SPDX-License-Identifier: AGPL-3.0-only
"""Synthetic executor for the reference bundle.

The executor applies a payload to a disposable JSON state file only when a
valid gate receipt says ALLOW and the payload bytes match the receipt digest.
It is not a real side-effect system and has no production authority.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from gate import verify_receipt


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def apply_if_allowed(receipt: dict, payload_bytes: bytes, target_state: Path) -> dict:
    errors = verify_receipt(receipt)
    if errors:
        return {"dispatched": False, "reason": "INVALID_RECEIPT", "errors": errors}
    if receipt.get("decision") != "ALLOW":
        return {"dispatched": False, "reason": "GATE_DECISION_NOT_ALLOW"}
    payload_digest = sha256_hex(payload_bytes)
    if payload_digest != receipt.get("payload_sha256"):
        return {"dispatched": False, "reason": "PAYLOAD_DIGEST_MISMATCH"}
    try:
        payload = json.loads(payload_bytes.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return {"dispatched": False, "reason": "SYNTHETIC_PAYLOAD_INVALID"}
    record_id = payload.get("record_id") if isinstance(payload, dict) else None
    if not isinstance(record_id, str) or not record_id:
        return {"dispatched": False, "reason": "SYNTHETIC_PAYLOAD_INVALID"}
    try:
        state = json.loads(Path(target_state).read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {"dispatched": False, "reason": "SYNTHETIC_STATE_INVALID"}
    records = state.get("records") if isinstance(state, dict) else None
    if not isinstance(records, list):
        return {"dispatched": False, "reason": "SYNTHETIC_STATE_INVALID"}
    if any(isinstance(record, dict) and record.get("record_id") == record_id for record in records):
        return {"dispatched": False, "reason": "SYNTHETIC_RECORD_ALREADY_PRESENT"}
    records.append(
        {
            "record_id": record_id,
            "action": payload.get("action"),
            "value": payload.get("value"),
            "bound_payload_sha256": receipt["payload_sha256"],
        }
    )
    Path(target_state).write_text(
        json.dumps(state, sort_keys=True, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return {"dispatched": True, "reason": "ALLOWED_SYNTHETIC_EFFECT_APPLIED", "record_id": record_id}
