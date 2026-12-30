#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline verifier for the synthetic AIGov x CoreGuard reference bundle.

This module uses only the Python standard library and does not import the gate
for its decision checks. It re-derives every decision, verifies both HMACs,
checks the independently observed readback from the state files, and compares
the resulting facts with the recorded results and the pinned manifest.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GATE_VERSION = "cg-poi-gate/0.1"
RECEIPT_SCHEMA = "cg-poi-receipt/0.1"
AUTH_SCHEMA = "cg-poi-demo-authorization/0.1"
DEMO_KEY_ID = "demo-hmac-key-2026"
DEMO_HMAC_KEY = b"SYNTHETIC-DEMO-HMAC-KEY-NOT-A-TRUST-ANCHOR-2026"
SCOPE_LIMIT = "SYNTHETIC_DEMO_ONLY"
ALLOW_REASON = "INDEPENDENTLY_AUTHORIZED"
PROVES = "gate decision and byte binding only; not execution and not an observed side effect"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _hmac(data: bytes) -> str:
    return hmac.new(DEMO_HMAC_KEY, data, hashlib.sha256).hexdigest()


_HMAC_HEX = re.compile(r"[0-9a-f]{64}")


def _is_canonical_hmac_hex(value: object) -> bool:
    """A demo HMAC signature is exactly 64 lowercase hexadecimal characters."""
    return isinstance(value, str) and _HMAC_HEX.fullmatch(value) is not None


def _hmac_matches(signature: object, data: bytes) -> bool:
    """Validate signature shape before constant-time comparison."""
    if not _is_canonical_hmac_hex(signature):
        return False
    return hmac.compare_digest(signature, _hmac(data))


def _canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_manifest(path: Path, errors: list[str]) -> dict[str, str]:
    entries: dict[str, str] = {}
    if not path.is_file():
        errors.append("missing MANIFEST.sha256")
        return entries
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if match is None:
            errors.append(f"invalid manifest line {line_number}")
            continue
        name = match.group(2)
        if name.startswith("./"):
            name = name[2:]
        if name in entries:
            errors.append(f"duplicate manifest entry: {name}")
            continue
        entries[name] = match.group(1)
    return entries


def _bundle_files(root: Path) -> list[str]:
    files = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        if relative == "MANIFEST.sha256":
            continue
        if "__pycache__" in path.parts or path.suffix in (".pyc", ".pyo"):
            continue
        files.append(relative)
    return files


def _independent_decision(case_dir: Path, case: dict, errors: list[str], label: str) -> dict:
    enrolled = case["enrolled"]
    payload_bytes = (case_dir / case["payload_file"]).read_bytes()
    evidence_bytes = (case_dir / case["evidence_file"]).read_bytes()
    payload_sha = _sha256(payload_bytes)
    evidence_sha = _sha256(evidence_bytes)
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
            authorization = _load_json(auth_path)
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
            if _hmac_matches(signature, _canonical(body)):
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

    expected = case["expected"]
    if decision != expected["gate_decision"] or reasons != expected["gate_reasons"]:
        errors.append(f"{label}: fixture expected block does not match independently derived decision")
    if aigov_verdict != enrolled["aigov_verdict_context"]:
        errors.append(f"{label}: enrolled AIGov context differs from evidence file")
    return {
        "payload_sha256": payload_sha,
        "evidence_sha256": evidence_sha,
        "payload_bytes": payload_bytes,
        "aigov_verdict": aigov_verdict,
        "decision": decision,
        "reasons": reasons,
        "authorization_id": auth_id,
        "authorization_present": auth_present,
        "authorization_verified": auth_verified,
    }


def _verify_receipt(receipt: object, derived: dict, label: str, errors: list[str]) -> None:
    if not isinstance(receipt, dict):
        errors.append(f"{label}: receipt is not an object")
        return
    required = {
        "schema",
        "gate_version",
        "receipt_id",
        "receipt_hmac_sha256",
        "decision",
        "reasons",
        "payload_sha256",
        "evidence_sha256",
        "aigov_verdict_context",
        "authorization_id",
        "authorization_present",
        "authorization_verified",
        "demo_key_id",
        "binding",
        "scope_limit",
        "proves",
    }
    if set(receipt) != required:
        errors.append(f"{label}: receipt field set mismatch")
    if receipt.get("schema") != RECEIPT_SCHEMA or receipt.get("gate_version") != GATE_VERSION:
        errors.append(f"{label}: receipt schema/version mismatch")
    if receipt.get("demo_key_id") != DEMO_KEY_ID or receipt.get("binding") != "demo-hmac-sha256":
        errors.append(f"{label}: receipt demo key/binding mismatch")
    if receipt.get("scope_limit") != SCOPE_LIMIT or receipt.get("proves") != PROVES:
        errors.append(f"{label}: receipt scope/limits mismatch")
    body_no_sig = {key: value for key, value in receipt.items() if key != "receipt_hmac_sha256"}
    signature = receipt.get("receipt_hmac_sha256")
    if not _hmac_matches(signature, _canonical(body_no_sig)):
        errors.append(f"{label}: receipt demo HMAC mismatch")
    body_no_id = {key: value for key, value in body_no_sig.items() if key != "receipt_id"}
    expected_id = "demo-receipt-" + _sha256(_canonical(body_no_id))[:16]
    if receipt.get("receipt_id") != expected_id:
        errors.append(f"{label}: receipt id mismatch")
    for field, derived_field in (
        ("decision", "decision"),
        ("reasons", "reasons"),
        ("payload_sha256", "payload_sha256"),
        ("evidence_sha256", "evidence_sha256"),
        ("aigov_verdict_context", "aigov_verdict"),
        ("authorization_id", "authorization_id"),
        ("authorization_present", "authorization_present"),
        ("authorization_verified", "authorization_verified"),
    ):
        if receipt.get(field) != derived[derived_field]:
            errors.append(f"{label}: receipt field {field} differs from independently derived value")


def _verify_readback(root: Path, case: dict, derived: dict, recorded: dict, label: str, errors: list[str]) -> None:
    case_id = case["id"]
    enrolled = case["enrolled"]
    expected = case["expected"]
    observation = recorded.get("observed_effect")
    if not isinstance(observation, dict):
        errors.append(f"{label}: missing observed_effect record")
        return
    state_path = root / "out" / "state" / f"{case_id}.json"
    baseline_path = root / "fixtures" / "initial_state.json"
    if not state_path.is_file():
        errors.append(f"{label}: missing target state file")
        return
    state_bytes = state_path.read_bytes()
    baseline_bytes = baseline_path.read_bytes()
    try:
        state = json.loads(state_bytes.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        errors.append(f"{label}: target state file is not valid UTF-8 JSON")
        return
    records = state.get("records", []) if isinstance(state, dict) else []
    if not isinstance(records, list):
        records = []
    record_ids = sorted(
        record.get("record_id")
        for record in records
        if isinstance(record, dict) and isinstance(record.get("record_id"), str)
    )
    effect_present = enrolled["record_id"] in record_ids
    changed = _sha256(state_bytes) != _sha256(baseline_bytes)
    expected_observation = {
        "observer": "readback.py",
        "reads_gate_receipt": False,
        "expected_record_id": enrolled["record_id"],
        "observed_record_ids": record_ids,
        "record_count": len(records),
        "effect_present": effect_present,
        "target_state_sha256": _sha256(state_bytes),
        "baseline_state_sha256": _sha256(baseline_bytes),
        "target_changed_from_baseline": changed,
        "baseline_state_file": "fixtures/initial_state.json",
        "target_state_file": f"out/state/{case_id}.json",
    }
    for field, value in expected_observation.items():
        if observation.get(field) != value:
            errors.append(f"{label}: readback field {field} differs from state-file observation")
    if effect_present != expected["effect_expected"]:
        errors.append(f"{label}: observed effect differs from expected")
    if changed != expected["target_changed_expected"]:
        errors.append(f"{label}: state change differs from expected")
    dispatch = recorded.get("synthetic_executor")
    if not isinstance(dispatch, dict):
        errors.append(f"{label}: missing synthetic_executor record")
    else:
        if dispatch.get("dispatched") != expected["effect_expected"]:
            errors.append(f"{label}: executor dispatch differs from expected")
        if effect_present:
            try:
                payload = json.loads(derived["payload_bytes"].decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                errors.append(f"{label}: payload is not valid UTF-8 JSON for effect verification")
                return
            if not isinstance(payload, dict):
                errors.append(f"{label}: payload is not a JSON object for effect verification")
                return
            matching = [record for record in records if isinstance(record, dict) and record.get("record_id") == payload.get("record_id")]
            if len(matching) != 1:
                errors.append(f"{label}: observed effect record is missing or duplicated")
            else:
                record = matching[0]
                if record.get("bound_payload_sha256") != derived["payload_sha256"]:
                    errors.append(f"{label}: effect record is not bound to the exact payload digest")
                if record.get("action") != payload.get("action") or record.get("value") != payload.get("value"):
                    errors.append(f"{label}: effect record content differs from payload")
        else:
            if record_ids:
                errors.append(f"{label}: denied/held case left records in target state")


def verify(root: Path = ROOT) -> tuple[list[str], dict]:
    root = Path(root)
    errors: list[str] = []
    manifest = _parse_manifest(root / "MANIFEST.sha256", errors)
    bundle_files = _bundle_files(root)
    missing_on_disk = sorted(set(manifest) - set(bundle_files))
    unlisted = sorted(set(bundle_files) - set(manifest))
    for name in missing_on_disk:
        errors.append(f"manifest lists missing file: {name}")
    for name in unlisted:
        errors.append(f"unlisted bundle file: {name}")
    for name, digest in manifest.items():
        path = root / name
        if path.is_file():
            if _sha256(path.read_bytes()) != digest:
                errors.append(f"manifest checksum mismatch: {name}")

    try:
        import make_fixtures

        generated_fixtures = make_fixtures.fixture_files()
        actual_fixture_files = {}
        fixtures_dir = root / "fixtures"
        if fixtures_dir.is_dir():
            for path in sorted(fixtures_dir.rglob("*")):
                if path.is_file():
                    actual_fixture_files[path.relative_to(root).as_posix()] = path.read_bytes()
        if set(generated_fixtures) != set(actual_fixture_files):
            errors.append("fixture file set differs from make_fixtures.py output")
        for name in sorted(set(generated_fixtures) & set(actual_fixture_files)):
            if generated_fixtures[name] != actual_fixture_files[name]:
                errors.append(f"fixture bytes differ from make_fixtures.py output: {name}")
    except Exception as exc:  # noqa: BLE001 - report the concrete verifier failure
        errors.append(f"fixture reproduction check failed: {exc}")
        generated_fixtures = {}

    try:
        pins = _load_json(root / "PINNED-SOURCES.json")
    except Exception as exc:  # noqa: BLE001
        pins = {}
        errors.append(f"cannot read PINNED-SOURCES.json: {exc}")
    results_path = root / "out" / "results.json"
    try:
        results = _load_json(results_path)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"cannot read recorded results: {exc}")
        return errors, {"receipts": 0, "readbacks": 0, "scenarios": 0, "manifest": len(manifest), "fixtures": len(generated_fixtures)}

    if results.get("schema") != "cg-aigov-poi-results/0.1" or results.get("synthetic_only") is not True:
        errors.append("results schema/synthetic flag mismatch")
    if results.get("receipt_proves") != PROVES:
        errors.append("results receipt boundary text mismatch")
    for pin_name, catalog_name in (("coreguard", "coreguard"), ("aigov_core", "aigov_core")):
        expected_pin = pins.get("pins", {}).get(catalog_name, {}).get("commit")
        if results.get("pins", {}).get(pin_name) != expected_pin:
            errors.append(f"results pin mismatch: {pin_name}")

    case_dirs = sorted(path for path in (root / "fixtures" / "cases").iterdir() if path.is_dir())
    recorded_by_id = {case.get("id"): case for case in results.get("cases", []) if isinstance(case, dict)}
    if set(recorded_by_id) != {path.name for path in case_dirs} or len(results.get("cases", [])) != len(case_dirs):
        errors.append("recorded case set differs from fixture case set")

    readbacks_ok = 0
    receipts_ok = 0
    for case_dir in case_dirs:
        case = _load_json(case_dir / "case.json")
        case_id = case["id"]
        label = case_id
        derived = _independent_decision(case_dir, case, errors, label)
        recorded = recorded_by_id.get(case_id)
        if recorded is None:
            errors.append(f"{label}: missing recorded case")
            continue
        if recorded.get("aigov_verdict_context") != derived["aigov_verdict"]:
            errors.append(f"{label}: recorded AIGov context mismatch")
        if recorded.get("gate_decision") != derived["decision"] or recorded.get("gate_reasons") != derived["reasons"]:
            errors.append(f"{label}: recorded gate decision/reasons mismatch")
        if recorded.get("expected") != case["expected"]:
            errors.append(f"{label}: recorded expected block mismatch")
        before = len(errors)
        _verify_receipt(recorded.get("gate_receipt"), derived, label, errors)
        if len(errors) == before:
            receipts_ok += 1
        before = len(errors)
        _verify_readback(root, case, derived, recorded, label, errors)
        if len(errors) == before:
            readbacks_ok += 1
        if recorded.get("expected_ok") is not True:
            errors.append(f"{label}: expected_ok is not true")

    if results.get("scenarios") != len(case_dirs):
        errors.append("results scenarios count mismatch")
    if results.get("receipts") != len(case_dirs):
        errors.append("results receipts count mismatch")
    if results.get("observed_effects") != sum(1 for case in results.get("cases", []) if case.get("observed_effect", {}).get("effect_present")):
        errors.append("results observed_effects count mismatch")
    if results.get("all_expected") is not True:
        errors.append("results all_expected is not true")

    summary = {
        "manifest": len(manifest),
        "fixtures": len(generated_fixtures),
        "receipts": receipts_ok,
        "readbacks": readbacks_ok,
        "scenarios": len(case_dirs),
    }
    return errors, summary


def main() -> int:
    errors, summary = verify(ROOT)
    if errors:
        print(f"verify_poi: FAIL ({len(errors)} issue(s))")
        for error in errors:
            print(f"- {error}")
        return 1
    print(
        "verify_poi: "
        f"manifest={summary['manifest']}/{summary['manifest']} files; "
        f"fixtures_reproduced={summary['fixtures']}/{summary['fixtures']}; "
        f"receipts={summary['receipts']}/{summary['scenarios']}; "
        f"readbacks={summary['readbacks']}/{summary['scenarios']}; "
        f"scenarios={summary['scenarios']}/{summary['scenarios']}; all_expected=true"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
