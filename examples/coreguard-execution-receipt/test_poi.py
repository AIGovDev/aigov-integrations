# SPDX-License-Identifier: AGPL-3.0-only
"""Regression and negative-control tests for the synthetic reference bundle."""
from __future__ import annotations

import contextlib
import inspect
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import executor  # noqa: E402
import gate  # noqa: E402
import make_fixtures  # noqa: E402
import readback  # noqa: E402
import run_poi  # noqa: E402
import verify_poi  # noqa: E402


def copy_bundle(destination: Path) -> Path:
    bundle = destination / "bundle"
    shutil.copytree(ROOT, bundle, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"))
    return bundle


class ReferenceBundleTests(unittest.TestCase):
    def test_recorded_results_match_three_cases(self):
        results = json.loads((ROOT / "out" / "results.json").read_text(encoding="utf-8"))
        self.assertTrue(results["synthetic_only"])
        self.assertEqual(results["scenarios"], 3)
        self.assertEqual(results["receipts"], 3)
        self.assertEqual(results["observed_effects"], 1)
        cases = {case["id"]: case for case in results["cases"]}
        self.assertEqual(
            set(cases),
            {
                "01_aigov_valid_auth_valid_allow",
                "02_aigov_valid_auth_missing_hold",
                "03_aigov_blocked_evidence_tampered_deny",
            },
        )
        expected = {
            "01_aigov_valid_auth_valid_allow": ("VALID", "ALLOW", ["INDEPENDENTLY_AUTHORIZED"], True),
            "02_aigov_valid_auth_missing_hold": ("VALID", "HOLD", ["AUTHORIZATION_MISSING"], False),
            "03_aigov_blocked_evidence_tampered_deny": (
                "BLOCKED",
                "DENY",
                ["EVIDENCE_TAMPERED", "AIGOV_BLOCKED", "AUTHORIZATION_MISSING"],
                False,
            ),
        }
        for case_id, (verdict, decision, reasons, effect) in expected.items():
            case = cases[case_id]
            self.assertEqual(case["aigov_verdict_context"], verdict)
            self.assertEqual(case["gate_decision"], decision)
            self.assertEqual(case["gate_reasons"], reasons)
            self.assertEqual(case["synthetic_executor"]["dispatched"], effect)
            self.assertEqual(case["observed_effect"]["effect_present"], effect)
            self.assertEqual(case["observed_effect"]["target_changed_from_baseline"], effect)
            self.assertTrue(case["expected_ok"])
        self.assertTrue(results["all_expected"])

    def test_each_recorded_receipt_verifies(self):
        results = json.loads((ROOT / "out" / "results.json").read_text(encoding="utf-8"))
        for case in results["cases"]:
            with self.subTest(case=case["id"]):
                self.assertEqual(gate.verify_receipt(case["gate_receipt"]), [])

    def test_receipt_tamper_is_rejected(self):
        results = json.loads((ROOT / "out" / "results.json").read_text(encoding="utf-8"))
        original = results["cases"][0]["gate_receipt"]
        mutations = {
            "decision": "DENY",
            "reasons": ["AUTHORIZATION_MISSING"],
            "payload_sha256": "0" * 64,
            "receipt_hmac_sha256": "0" * 64,
        }
        for field, value in mutations.items():
            with self.subTest(field=field):
                tampered = dict(original)
                tampered[field] = value
                self.assertNotEqual(gate.verify_receipt(tampered), [])

    def test_missing_auth_holds_instead_of_auto_allow(self):
        case_dir = ROOT / "fixtures" / "cases" / "02_aigov_valid_auth_missing_hold"
        receipt = gate.evaluate_case(case_dir)
        self.assertEqual(receipt["aigov_verdict_context"], "VALID")
        self.assertEqual(receipt["decision"], "HOLD")
        self.assertEqual(receipt["reasons"], ["AUTHORIZATION_MISSING"])
        self.assertFalse(receipt["authorization_present"])
        self.assertFalse(receipt["authorization_verified"])

    def test_payload_tamper_denies_and_dispatch_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = copy_bundle(Path(tmp))
            case_dir = bundle / "fixtures" / "cases" / "01_aigov_valid_auth_valid_allow"
            payload_path = case_dir / "payload.bin"
            tampered_payload = payload_path.read_bytes() + b" "
            payload_path.write_bytes(tampered_payload)
            receipt = gate.evaluate_case(case_dir)
            self.assertEqual(receipt["decision"], "DENY")
            self.assertIn("PAYLOAD_TAMPERED", receipt["reasons"])
            self.assertIn("PAYLOAD_BINDING_MISMATCH", receipt["reasons"])

            state_path = bundle / "out" / "state" / "tamper-target.json"
            state_path.write_bytes((bundle / "fixtures" / "initial_state.json").read_bytes())
            dispatch = executor.apply_if_allowed(receipt, tampered_payload, state_path)
            self.assertFalse(dispatch["dispatched"])
            observation = readback.observe(
                state_path,
                "synthetic-record-001",
                bundle / "fixtures" / "initial_state.json",
            )
            self.assertFalse(observation["effect_present"])
            self.assertFalse(observation["target_changed_from_baseline"])

    def test_invalid_authorization_signature_denies(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = copy_bundle(Path(tmp))
            case_dir = bundle / "fixtures" / "cases" / "01_aigov_valid_auth_valid_allow"
            auth_path = case_dir / "authorization.json"
            auth = json.loads(auth_path.read_text(encoding="utf-8"))
            auth["policy"] = "unsigned-change-after-signing"
            auth_path.write_text(
                json.dumps(auth, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            receipt = gate.evaluate_case(case_dir)
            self.assertEqual(receipt["decision"], "DENY")
            self.assertEqual(receipt["reasons"], ["AUTHORIZATION_SIGNATURE_INVALID"])
            self.assertFalse(receipt["authorization_verified"])

    def test_non_ascii_authorization_signature_denies_without_exception(self):
        malformed_signatures = (
            "é" * 64,
            "A" * 64,
            "0" * 63,
            "0" * 65,
            "g" * 64,
            " " + "0" * 64,
        )
        for malformed in malformed_signatures:
            with self.subTest(signature=repr(malformed[:8])):
                with tempfile.TemporaryDirectory() as tmp:
                    bundle = copy_bundle(Path(tmp))
                    case_dir = bundle / "fixtures" / "cases" / "01_aigov_valid_auth_valid_allow"
                    auth_path = case_dir / "authorization.json"
                    auth = json.loads(auth_path.read_text(encoding="utf-8"))
                    auth["demo_hmac_sha256"] = malformed
                    auth_path.write_text(
                        json.dumps(auth, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                        encoding="utf-8",
                    )
                    receipt = gate.evaluate_case(case_dir)
                    self.assertEqual(receipt["decision"], "DENY")
                    self.assertEqual(receipt["reasons"], ["AUTHORIZATION_SIGNATURE_INVALID"])
                    self.assertTrue(receipt["authorization_present"])
                    self.assertFalse(receipt["authorization_verified"])
                    errors, _summary = verify_poi.verify(bundle)
                    self.assertNotEqual(errors, [])
                    self.assertTrue(
                        any("independently derived decision" in error for error in errors),
                        errors,
                    )

    def test_non_ascii_receipt_signature_returns_invalid_receipt_without_exception(self):
        results = json.loads((ROOT / "out" / "results.json").read_text(encoding="utf-8"))
        original = results["cases"][0]["gate_receipt"]
        payload_bytes = (
            ROOT / "fixtures" / "cases" / "01_aigov_valid_auth_valid_allow" / "payload.bin"
        ).read_bytes()
        malformed_signatures = (
            "é" * 64,
            "A" * 64,
            "0" * 63,
            "0" * 65,
            "g" * 64,
            " " + "0" * 64,
        )
        for malformed in malformed_signatures:
            with self.subTest(signature=repr(malformed[:8])):
                tampered = dict(original)
                tampered["receipt_hmac_sha256"] = malformed
                errors = gate.verify_receipt(tampered)
                self.assertEqual(errors, ["receipt demo HMAC mismatch"])
                with tempfile.TemporaryDirectory() as tmp:
                    state_path = Path(tmp) / "state.json"
                    state_path.write_bytes((ROOT / "fixtures" / "initial_state.json").read_bytes())
                    dispatch = executor.apply_if_allowed(tampered, payload_bytes, state_path)
                    self.assertFalse(dispatch["dispatched"])
                    self.assertEqual(dispatch["reason"], "INVALID_RECEIPT")
                    self.assertEqual(dispatch["errors"], ["receipt demo HMAC mismatch"])
                    self.assertEqual(
                        state_path.read_bytes(),
                        (ROOT / "fixtures" / "initial_state.json").read_bytes(),
                    )

        with tempfile.TemporaryDirectory() as tmp:
            bundle = copy_bundle(Path(tmp))
            results_path = bundle / "out" / "results.json"
            tampered_results = json.loads(results_path.read_text(encoding="utf-8"))
            tampered_results["cases"][0]["gate_receipt"]["receipt_hmac_sha256"] = "é" * 64
            results_path.write_text(
                json.dumps(tampered_results, sort_keys=True, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            errors, _summary = verify_poi.verify(bundle)
            self.assertNotEqual(errors, [])
            self.assertTrue(any("receipt demo HMAC mismatch" in error for error in errors), errors)

    def test_verifier_rejects_malformed_state_or_payload_without_exception(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = copy_bundle(Path(tmp))
            state_path = bundle / "out" / "state" / "01_aigov_valid_auth_valid_allow.json"
            state_path.write_bytes(b"not json")
            errors, _summary = verify_poi.verify(bundle)
            self.assertNotEqual(errors, [])
            self.assertTrue(
                any("target state file is not valid UTF-8 JSON" in error for error in errors),
                errors,
            )
        with tempfile.TemporaryDirectory() as tmp:
            bundle = copy_bundle(Path(tmp))
            payload_path = bundle / "fixtures" / "cases" / "01_aigov_valid_auth_valid_allow" / "payload.bin"
            payload_path.write_bytes(b"[]\n")
            errors, _summary = verify_poi.verify(bundle)
            self.assertNotEqual(errors, [])
            self.assertTrue(
                any("payload is not a JSON object" in error for error in errors),
                errors,
            )

    def test_aigov_blocked_denies_even_with_valid_authorization(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = copy_bundle(Path(tmp))
            case_dir = bundle / "fixtures" / "cases" / "01_aigov_valid_auth_valid_allow"
            case_path = case_dir / "case.json"
            case = json.loads(case_path.read_text(encoding="utf-8"))
            evidence_path = case_dir / "evidence.json"
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["aigov_verdict"] = "BLOCKED"
            evidence["aigov_verdict_reason"] = "SYNTHETIC_BLOCKED_CONTEXT"
            evidence_bytes = (
                json.dumps(evidence, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
            ).encode("utf-8")
            evidence_path.write_bytes(evidence_bytes)
            new_evidence_sha = gate.sha256_hex(evidence_bytes)
            case["enrolled"]["evidence_sha256"] = new_evidence_sha
            case["enrolled"]["aigov_verdict_context"] = "BLOCKED"
            case_path.write_text(
                json.dumps(case, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            auth_path = case_dir / "authorization.json"
            auth = json.loads(auth_path.read_text(encoding="utf-8"))
            auth.pop("demo_hmac_sha256", None)
            auth["evidence_sha256"] = new_evidence_sha
            auth_path.write_text(
                json.dumps(gate.sign_authorization(auth), indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            receipt = gate.evaluate_case(case_dir)
            self.assertEqual(receipt["decision"], "DENY")
            self.assertEqual(receipt["reasons"], ["AIGOV_BLOCKED"])
            self.assertTrue(receipt["authorization_present"])
            self.assertTrue(receipt["authorization_verified"])

    def test_readback_takes_no_receipt_and_reads_only_state(self):
        self.assertNotIn("receipt", inspect.signature(readback.observe).parameters)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline = root / "baseline.json"
            target = root / "target.json"
            baseline.write_text('{"records": []}\n', encoding="utf-8")
            target.write_text(
                '{"records": [{"record_id": "observed-1"}]}\n', encoding="utf-8"
            )
            observed = readback.observe(target, "observed-1", baseline)
            self.assertTrue(observed["effect_present"])
            self.assertTrue(observed["target_changed_from_baseline"])
            self.assertEqual(observed["observed_record_ids"], ["observed-1"])
            self.assertFalse(observed["reads_gate_receipt"])
            target.write_text('{"records": []}\n', encoding="utf-8")
            absent = readback.observe(target, "observed-1", baseline)
            self.assertFalse(absent["effect_present"])
            self.assertFalse(absent["target_changed_from_baseline"])

    def test_readback_cli_reports_only_the_state_file(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = readback.main(
                [
                    str(ROOT / "out" / "state" / "01_aigov_valid_auth_valid_allow.json"),
                    "synthetic-record-001",
                    "--baseline",
                    str(ROOT / "fixtures" / "initial_state.json"),
                ]
            )
        self.assertEqual(exit_code, 0)
        observation = json.loads(output.getvalue())
        self.assertTrue(observation["effect_present"])
        self.assertFalse(observation["reads_gate_receipt"])
        self.assertEqual(observation["observed_record_ids"], ["synthetic-record-001"])

    def test_fixtures_are_reproducible_from_make_fixtures(self):
        generated = make_fixtures.fixture_files()
        fixtures_dir = ROOT / "fixtures"
        actual = {}
        for path in sorted(fixtures_dir.rglob("*")):
            if path.is_file():
                actual[path.relative_to(ROOT).as_posix()] = path.read_bytes()
        self.assertEqual(set(actual), set(generated))
        for name in generated:
            self.assertEqual(actual[name], generated[name], name)

    def test_verifier_accepts_clean_bundle(self):
        errors, summary = verify_poi.verify(ROOT)
        self.assertEqual(errors, [])
        self.assertEqual(summary["scenarios"], 3)
        self.assertEqual(summary["receipts"], 3)
        self.assertEqual(summary["readbacks"], 3)
        self.assertEqual(summary["fixtures"], len(make_fixtures.fixture_files()))
        self.assertEqual(summary["manifest"], len(verify_poi._bundle_files(ROOT)))

    def test_rerun_is_deterministic_and_verifies(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = copy_bundle(Path(tmp))
            results = run_poi.run(bundle)
            self.assertTrue(results["all_expected"])
            original_out = ROOT / "out"
            copied_out = bundle / "out"
            original_files = sorted(path.relative_to(original_out) for path in original_out.rglob("*") if path.is_file())
            copied_files = sorted(path.relative_to(copied_out) for path in copied_out.rglob("*") if path.is_file())
            self.assertEqual(copied_files, original_files)
            for relative in original_files:
                self.assertEqual(
                    (copied_out / relative).read_bytes(),
                    (original_out / relative).read_bytes(),
                    str(relative),
                )
            errors, _summary = verify_poi.verify(bundle)
            self.assertEqual(errors, [])

    def test_verifier_rejects_tampered_state_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = copy_bundle(Path(tmp))
            state_path = bundle / "out" / "state" / "02_aigov_valid_auth_missing_hold.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["records"].append({"record_id": "synthetic-record-002", "action": "forged", "value": "forged"})
            state_path.write_text(
                json.dumps(state, sort_keys=True, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            errors, _summary = verify_poi.verify(bundle)
            self.assertNotEqual(errors, [])
            self.assertTrue(any("readback" in error or "left records" in error or "manifest checksum" in error for error in errors))

    def test_verifier_rejects_tampered_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = copy_bundle(Path(tmp))
            results_path = bundle / "out" / "results.json"
            results = json.loads(results_path.read_text(encoding="utf-8"))
            results["cases"][0]["gate_receipt"]["decision"] = "DENY"
            results_path.write_text(
                json.dumps(results, sort_keys=True, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            errors, _summary = verify_poi.verify(bundle)
            self.assertNotEqual(errors, [])
            self.assertTrue(any("receipt" in error for error in errors))

    def test_verifier_rejects_manifest_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = copy_bundle(Path(tmp))
            readme = bundle / "README.md"
            readme.write_text(readme.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            errors, _summary = verify_poi.verify(bundle)
            self.assertIn("manifest checksum mismatch: README.md", errors)


if __name__ == "__main__":
    unittest.main()
