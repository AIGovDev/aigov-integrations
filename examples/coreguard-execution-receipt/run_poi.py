#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Run the three synthetic cases offline and record gate receipts plus readback."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from executor import apply_if_allowed
from gate import PROVES, RECEIPT_SCHEMA, evaluate_case, verify_receipt
from readback import observe

ROOT = Path(__file__).resolve().parent


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def run(root: Path = ROOT) -> dict:
    root = Path(root)
    initial_state = root / "fixtures" / "initial_state.json"
    out_dir = root / "out"
    state_dir = out_dir / "state"
    state_dir.mkdir(parents=True, exist_ok=True)
    case_dirs = sorted(path for path in (root / "fixtures" / "cases").iterdir() if path.is_dir())
    recorded_cases = []
    for case_dir in case_dirs:
        case = json.loads((case_dir / "case.json").read_text(encoding="utf-8"))
        case_id = case["id"]
        receipt = evaluate_case(case_dir)
        errors = verify_receipt(receipt)
        if errors:
            raise SystemExit(f"gate produced an unverifiable receipt for {case_id}: {errors}")

        target_state = state_dir / f"{case_id}.json"
        target_state.write_bytes(initial_state.read_bytes())
        payload_bytes = (case_dir / case["payload_file"]).read_bytes()
        dispatch = apply_if_allowed(receipt, payload_bytes, target_state)
        observation = observe(target_state, case["enrolled"]["record_id"], initial_state)
        observation["baseline_state_file"] = "fixtures/initial_state.json"
        observation["target_state_file"] = f"out/state/{case_id}.json"

        expected = case["expected"]
        expected_ok = (
            receipt["decision"] == expected["gate_decision"]
            and receipt["reasons"] == expected["gate_reasons"]
            and receipt["aigov_verdict_context"] == case["enrolled"]["aigov_verdict_context"]
            and dispatch["dispatched"] == expected["effect_expected"]
            and observation["effect_present"] == expected["effect_expected"]
            and observation["target_changed_from_baseline"] == expected["target_changed_expected"]
        )
        recorded_cases.append(
            {
                "id": case_id,
                "aigov_verdict_context": receipt["aigov_verdict_context"],
                "gate_decision": receipt["decision"],
                "gate_reasons": receipt["reasons"],
                "gate_receipt": receipt,
                "synthetic_executor": dispatch,
                "observed_effect": observation,
                "expected": expected,
                "expected_ok": expected_ok,
            }
        )

    pins = json.loads((root / "PINNED-SOURCES.json").read_text(encoding="utf-8"))
    results = {
        "schema": "cg-aigov-poi-results/0.1",
        "reference": "aigov-coreguard-execution-receipt/0.1",
        "synthetic_only": True,
        "receipt_proves": PROVES,
        "demo_key_warning": (
            "The HMAC key is published in gate.py. It demonstrates binding and verification only; "
            "it is not production key management or a trust anchor."
        ),
        "pins": {
            "coreguard": pins["pins"]["coreguard"]["commit"],
            "aigov_core": pins["pins"]["aigov_core"]["commit"],
        },
        "cases": recorded_cases,
        "scenarios": len(recorded_cases),
        "receipts": sum(1 for _ in recorded_cases),
        "observed_effects": sum(1 for case in recorded_cases if case["observed_effect"]["effect_present"]),
        "all_expected": all(case["expected_ok"] for case in recorded_cases),
    }
    _write_json(out_dir / "results.json", results)
    print(
        "run_poi: "
        f"scenarios={results['scenarios']} receipts={results['receipts']} "
        f"observed_effects={results['observed_effects']} all_expected={str(results['all_expected']).lower()}"
    )
    for case in recorded_cases:
        print(
            f"- {case['id']}: gate={case['gate_decision']} reasons={','.join(case['gate_reasons'])} "
            f"observed_effect={str(case['observed_effect']['effect_present']).lower()} "
            f"expected_ok={str(case['expected_ok']).lower()}"
        )
    return results


def main() -> int:
    results = run(ROOT)
    return 0 if results["all_expected"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
