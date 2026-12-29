# SPDX-License-Identifier: AGPL-3.0-only
"""Independent readback observer for the synthetic effect store.

This module reads only the target state file and a baseline state file. It
takes no receipt, decision, reason or payload input. A receipt is not an
observation of an effect; this readback is separate evidence about the
disposable state file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def observe(state_path: Path, expected_record_id: str, baseline_state_path: Path) -> dict:
    state_bytes = Path(state_path).read_bytes()
    state = json.loads(state_bytes.decode("utf-8"))
    records = state.get("records", []) if isinstance(state, dict) else []
    if not isinstance(records, list):
        records = []
    record_ids = sorted(
        record.get("record_id")
        for record in records
        if isinstance(record, dict) and isinstance(record.get("record_id"), str)
    )
    baseline_bytes = Path(baseline_state_path).read_bytes()
    state_digest = sha256_hex(state_bytes)
    baseline_digest = sha256_hex(baseline_bytes)
    return {
        "observer": "readback.py",
        "reads_gate_receipt": False,
        "expected_record_id": expected_record_id,
        "observed_record_ids": record_ids,
        "record_count": len(records),
        "effect_present": expected_record_id in record_ids,
        "target_state_sha256": state_digest,
        "baseline_state_sha256": baseline_digest,
        "target_changed_from_baseline": state_digest != baseline_digest,
    }


def main(argv: list[str] | None = None) -> int:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Read only a synthetic state file and report the observed effect.")
    parser.add_argument("state_path")
    parser.add_argument("expected_record_id")
    parser.add_argument("--baseline", default=str(root / "fixtures" / "initial_state.json"))
    args = parser.parse_args(argv)
    observation = observe(Path(args.state_path), args.expected_record_id, Path(args.baseline))
    print(json.dumps(observation, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
