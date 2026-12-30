# CoreGuard execution receipt as AIGov evidence — synthetic reference

Reference bundle for [AIGov Core #737](https://github.com/AIGovDev/aigov-core/issues/737) and [AIGov integrations #17](https://github.com/AIGovDev/aigov-integrations/issues/17).

This is a small, offline, standard-library-only reference. It demonstrates a fail-closed, byte-bound execution gate receipt beside an AIGov-style evidence context. Four things stay separate: governance context, gate decision and receipt, synthetic executor effect, and an independently observed readback.

**Synthetic local reference only.** No Core runtime change, no AIGov authorization authority, no production, legal, regulatory or compliance claim, no endorsement, and no real-world effect. The HMAC key is published in `gate.py`; it demonstrates binding and verification only and is not production key management or a trust anchor.

## Bundle

The bundle lives in [examples/coreguard-execution-receipt/](examples/coreguard-execution-receipt/). It contains authored source, pinned source index, fixtures, recorded three-case output and its own `MANIFEST.sha256`; the hub root `MANIFEST.sha256` also pins every bundle file.

- `gate.py` — fail-closed synthetic gate and demo-signed receipt.
- `executor.py` — synthetic executor that applies the exact payload only on a valid `ALLOW` receipt.
- `readback.py` — separate readback that reads only the state file and baseline; no receipt input.
- `run_poi.py`, `verify_poi.py`, `make_fixtures.py`, `test_poi.py` — runner, offline verifier, deterministic fixture builder and 18 tests.
- `fixtures/`, `out/results.json`, `out/state/` — fixtures and recorded three-case outputs.
- `PINNED-SOURCES.json`, `README.md`, `VALIDATION.txt`, `MANIFEST.sha256`.

Exact source pins are in [`PINNED-SOURCES.json`](examples/coreguard-execution-receipt/PINNED-SOURCES.json): CoreGuard `8bd98d739f909d014850eeaf3b564c1f01188d18` and AIGov Core `a088a33dbfdc5c4125a034b6b35bd9bee056486d`, with file URLs and Git blob hashes. No upstream source is vendored or executed by the bundle.

## Reported three-case output

Recorded in [`out/results.json`](examples/coreguard-execution-receipt/out/results.json); `all_expected: true`, 3 scenarios, 3 receipts, 1 observed synthetic effect.

| # | Case | AIGov verdict (context only) | Gate decision | Gate reasons | Independently observed synthetic effect (`readback.py`) |
|---:|---|---|---|---|---|
| 01 | `aigov_valid_auth_valid_allow` | `VALID` | `ALLOW` | `INDEPENDENTLY_AUTHORIZED` | Present: 1 record; state changed from baseline |
| 02 | `aigov_valid_auth_missing_hold` | `VALID` | `HOLD` | `AUTHORIZATION_MISSING` | Absent: 0 records; state unchanged |
| 03 | `aigov_blocked_evidence_tampered_deny` | `BLOCKED` (evidence digest mismatch) | `DENY` | `EVIDENCE_TAMPERED`, `AIGOV_BLOCKED`, `AUTHORIZATION_MISSING` | Absent: 0 records; state unchanged |

Case 02 shows that AIGov `VALID` does not auto-allow a missing authorization. Case 03 shows the gate detecting the evidence mismatch independently; the AIGov verdict is context, not the execution decision.

## Offline reproduction and verification

Requires Python 3.10+ and the standard library only. No network, server, database, package install, real credential or runtime key is used. From `examples/coreguard-execution-receipt/`:

```bash
python3 -B make_fixtures.py
python3 -B run_poi.py
python3 -B verify_poi.py
python3 -B -m unittest -v test_poi.py
python3 -B readback.py out/state/01_aigov_valid_auth_valid_allow.json synthetic-record-001
sha256sum -c MANIFEST.sha256
```

Expected results:

- `run_poi.py`: `scenarios=3 receipts=3 observed_effects=1 all_expected=true`.
- `verify_poi.py`: `manifest=25/25 files; fixtures_reproduced=11/11; receipts=3/3; readbacks=3/3; scenarios=3/3; all_expected=true`. It exits non-zero on any mismatch.
- `test_poi.py`: 18 tests pass, including negative controls for malformed demo signatures (non-ASCII and non-canonical hex), tampered receipt, payload, unsigned authorization edits, AIGov block with valid authorization, state-file tampering, results tampering and manifest mismatch, plus deterministic rerun and fixture reproduction.
- `sha256sum -c MANIFEST.sha256`: all listed files pass.

## Receipt vs observed side effect

`gate.py` returns a named decision and a demo-signed receipt bound to the exact payload and evidence digest. It does not execute anything. `executor.py` applies a payload to a disposable JSON state file only when the receipt is valid, says `ALLOW`, and matches the exact payload bytes. `readback.py` then reads only that state file and a baseline state file; its signature takes no receipt, decision, reason or payload input, and its output records `reads_gate_receipt: false`.

For case 01 the receipt proves only the gate decision and byte binding. The observed effect is the separate readback result (`out/state/01_aigov_valid_auth_valid_allow.json`, record `synthetic-record-001`, 1 record, changed from baseline). Cases 02 and 03 leave the state file equal to the baseline.

## Distinctions and limits

- The demo authorization and receipt use HMAC-SHA256 with a key published in `gate.py`. It is not secret, rotatable, revocable or a production trust anchor. Both signature fields are validated as exactly 64 lowercase hexadecimal characters before comparison; malformed values fail closed without raising.
- A receipt does not prove real-world execution, an external business outcome, production safety, legal or regulatory compliance, or that AIGov Core approved anything.
- The observed effect is a readback of a local disposable JSON file, not a production observation or customer result.
- The bundle does not modify AIGov Core runtime, policy, ledger, tenant isolation or verdict semantics. The gate stays external.
- This is AI-assisted implementation and verification, not an independent evaluation or upstream endorsement.

New source code is AGPL-3.0-only under the hub's [LICENSE-CODE](LICENSE-CODE) and [NOTICE](NOTICE.md). Documentation and result summaries receive no additional license grant.
