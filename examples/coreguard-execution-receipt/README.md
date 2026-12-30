# CoreGuard execution receipt as AIGov evidence — synthetic reference

Small offline reference for [AIGov Core #737](https://github.com/AIGovDev/aigov-core/issues/737) and [AIGov integrations #17](https://github.com/AIGovDev/aigov-integrations/issues/17). It demonstrates how a fail-closed, byte-bound execution-gate receipt can sit beside an AIGov-style audit context without changing Core runtime or authorization authority.

**Synthetic local reference only.** No production, legal, regulatory or compliance claim, no endorsement, and no real-world effect. The HMAC key is published in `gate.py`; it demonstrates binding and verification only. It is not production key management or a trust anchor.

## Four separate things

| Layer | Produced by | What it establishes |
|---|---|---|
| AIGov verdict context | synthetic fixture | Context only. `VALID` does not authorize execution. |
| Gate decision and receipt | `gate.py` | Recomputes exact payload and evidence digests, compares them with enrolled digests, checks the byte binding in the demo authorization, and returns a named `ALLOW` / `HOLD` / `DENY` with reasons and a demo-signed receipt. |
| Synthetic side effect | `executor.py` | Applies the payload to a disposable JSON state file only for a valid `ALLOW` receipt with a matching payload digest. |
| Observed effect | `readback.py` | Reads only the state file and baseline state. It takes no receipt, decision, reason or payload input. Reports record IDs, state hashes and whether the expected record is present. |

The receipt is not proof that an effect happened. For case 01, the recorded observed effect comes from a separate readback of the state file.

## Pinned sources

Exact URLs and Git blob hashes are in [`PINNED-SOURCES.json`](PINNED-SOURCES.json).

| Source | Commit | Role |
|---|---|---|
| [coreguard-global/CoreGuard](https://github.com/coreguard-global/CoreGuard/tree/8bd98d739f909d014850eeaf3b564c1f01188d18) | `8bd98d739f909d014850eeaf3b564c1f01188d18` | Error-boundary and independent-verifier design context. The synthetic Python model here is authored for this bundle and is not CoreGuard production code. |
| [AIGovDev/aigov-core](https://github.com/AIGovDev/aigov-core/tree/a088a33dbfdc5c4125a034b6b35bd9bee056486d) | `a088a33dbfdc5c4125a034b6b35bd9bee056486d` | Audit-export and action/effect separation context, as pinned in the #737 discussion. Not executed by this bundle. |

No upstream source is vendored. This bundle is a standalone synthetic model, not a native runtime rerun of either project.

## Reproduce offline

Requires Python 3.10+ and the standard library only. No network, server, database, package install, real credential or runtime key is used. From this directory (or from the root of the extracted archive):

```bash
python3 -B run_poi.py
python3 -B verify_poi.py
python3 -B -m unittest -v test_poi.py
python3 -B readback.py out/state/01_aigov_valid_auth_valid_allow.json synthetic-record-001
sha256sum -c MANIFEST.sha256
```

`readback.py` is also runnable on its own and reads only the state file and baseline; it takes no receipt or decision argument. `make_fixtures.py` determines all fixture bytes. Its output reproduces the checked-in `fixtures/` tree byte-for-byte. `verify_poi.py` re-derives each decision, checks both demo HMACs, checks the pinned manifest, reproduces the fixtures, and re-reads the state files for the observed-effect fields. It exits non-zero on any mismatch.

## Reported three-case output

Recorded in [`out/results.json`](out/results.json); `all_expected: true`.

| # | Case | AIGov verdict (context) | Gate decision | Gate reasons | Observed synthetic effect (`readback.py`) |
|---:|---|---|---|---|---|
| 01 | `aigov_valid_auth_valid_allow` | `VALID` | `ALLOW` | `INDEPENDENTLY_AUTHORIZED` | Present: 1 record; state changed from baseline |
| 02 | `aigov_valid_auth_missing_hold` | `VALID` | `HOLD` | `AUTHORIZATION_MISSING` | Absent: 0 records; state unchanged |
| 03 | `aigov_blocked_evidence_tampered_deny` | `BLOCKED` (evidence digest mismatch) | `DENY` | `EVIDENCE_TAMPERED`, `AIGOV_BLOCKED`, `AUTHORIZATION_MISSING` | Absent: 0 records; state unchanged |

Case 02 shows that AIGov `VALID` does not auto-allow a missing authorization. Case 03 shows that the gate detects the evidence mismatch independently; the AIGov verdict is context, not the authorization decision.

## What the receipt proves and does not prove

Within this synthetic model, the receipt proves that the gate recomputed the exact payload and evidence digests, checked the enrolled digests and demo authorization binding, and produced a named decision and receipt bound to those bytes. Tampered, missing-authorization and blocked cases fail closed.

It does **not** prove real-world execution, that any external side effect occurred, that an AIGov `VALID` verdict authorizes execution, legal or regulatory compliance, production safety, or that either project endorses the other. It does not add authority to AIGov Core or change its ledger, tenant isolation or verdict semantics.

The observed-effect field is also synthetic: it is a readback of a local disposable JSON file, not a business outcome or production observation.

## Demo HMAC caveat

`gate.py` publishes a fixed demo HMAC key and key ID. The demo authorization and receipt signatures are HMAC-SHA256 with that key. This is suitable only for transparent, offline demonstration of byte binding and tamper detection. It is not a secret, not a hardware or HSM key, not key rotation or revocation, and not a production trust anchor. A real deployment needs a proper trust store and key lifecycle.

Both demo HMAC fields are validated as exactly 64 lowercase hexadecimal characters before the constant-time comparison. Non-ASCII text, uppercase hex, wrong length, non-hex characters or surrounding whitespace fail closed as `AUTHORIZATION_SIGNATURE_INVALID` / `INVALID_RECEIPT` rather than raising an exception.

## Fixture notes

- Case 01 has a demo-signed authorization that binds the exact `payload.bin` digest and evidence digest. The gate returns `ALLOW`, the synthetic executor writes one record, and `readback.py` observes it from `out/state/01_aigov_valid_auth_valid_allow.json`.
- Case 02 has no authorization file. The gate returns `HOLD`; the executor refuses dispatch; the state file remains equal to `fixtures/initial_state.json`.
- Case 03 records an evidence digest at enrollment and then writes a changed evidence byte plus AIGov context `BLOCKED`. The gate reports `EVIDENCE_TAMPERED` and `AIGOV_BLOCKED`; authorization is absent, so `AUTHORIZATION_MISSING` is also reported. Decision `DENY`; no effect.

`test_poi.py` adds negative controls for malformed demo signatures (non-ASCII and non-canonical hex), receipt tampering, payload tampering, unsigned authorization edits, AIGov block with valid authorization, state-file tampering, results tampering and manifest mismatch, plus deterministic rerun and fixture reproduction checks. `verify_poi.py` reports malformed state or payload files as verifier errors instead of raising.

## Scope and license

New source code is AGPL-3.0-only under the hub's `LICENSE-CODE` and `NOTICE`; the standalone archive includes `LICENSE-CODE` and `LICENSE-SCOPE.md` alongside this README. Documentation and result summaries receive no additional license grant. No upstream source is copied or relicensed. Implementation and verification are AI-assisted and not independently evaluated.
