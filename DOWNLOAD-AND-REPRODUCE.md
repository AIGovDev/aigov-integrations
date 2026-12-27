# Download once; reproduce a pinned Core integration

**Permission is all you need.**

The [AIGov Core reproducibility snapshot](https://github.com/AIGovDev/aigov-integrations/releases/tag/core-repro-b5c898ec) is a public pre-release asset of this hub, not an official Core production release. The original Core CI artifact 17783139163 expires on 23 January 2027; the published asset preserves the same verified binary and SDK wheel without depending on Actions artifact retention.

## 1. Download and verify the shared runtime

On Linux x86-64, use Bash, curl, tar and sha256sum. The snapshot contains a binary built on Ubuntu 24.04, the unmodified Python SDK wheel, the quickstart and provenance; the release also includes matching Core source and registry dependency sources. It requires compatible system libraries, Python 3.12 and PostgreSQL 17 tools for execution.

From the root of this integrations repository:

```bash
CORE_DIR="$(bash get-core-snapshot.sh)" || exit 1
export CORE_BINARY="$CORE_DIR/aigov_audit"
export CORE_WHEEL="$CORE_DIR/aigov_py-0.4.0rc1-py3-none-any.whl"
```

The helper verifies the downloaded archive digest **before** extracting it, then verifies all 12 internal checksums and explicitly rechecks the native binary and wheel. It prints an absolute path to a fresh directory, and does not start a service, install dependencies, or access an existing database. To reuse an already downloaded archive, run `bash get-core-snapshot.sh --archive /path/to/verified/snapshot.tar.gz`. If any verification fails, the new directory is discarded and the command exits nonzero. No sign-in or GitHub token is required.

| Exact artifact | SHA-256 |
| --- | --- |
| [Linux x86-64 snapshot archive](https://github.com/AIGovDev/aigov-integrations/releases/download/core-repro-b5c898ec/aigov-core-repro-b5c898ec-linux-x86_64.tar.gz) | `7739cb1479321c46a2e917a70e7c5353dde493d4fcdf0b4b587405719fbead2f` |
| `aigov_audit` | `1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9` |
| `aigov_py-0.4.0rc1-py3-none-any.whl` | `1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f` |

Exact Core build: [b5c898ec5218e21e39a0e42031c149a6f3a33e9d](https://github.com/AIGovDev/aigov-core/tree/b5c898ec5218e21e39a0e42031c149a6f3a33e9d), [CI run 51625865546](https://github.com/AIGovDev/aigov-core/actions/runs/51625865546). This is not the latest source branch. From the extracted directory you can first run the independent self-contained quickstart:

```bash
bash "$CORE_DIR/quickstart/quickstart.sh" "$CORE_DIR" "$(pg_config --bindir)"
```

It creates and tears down its own fresh test database and temporary virtual environment; the four scripted cases check separate decisions, receipts and observed synthetic effects. After prerequisites and archive are available, a fresh download, extraction and uncached dependency setup passed four scenarios and 22 checks (24.640 s measured script time; download excluded). This is not a benchmark of all integrations, and the quickstart is not a shared database/service to reuse.

## 2. Choose a reference

The following 13 entries correspond to the [merged reference catalog](PENDING-INTEGRATIONS.md). **All 13 reference groups now have a route to the published snapshot.** Twelve retain their exact prior binary and/or SDK pins; group #1 has six new separately revalidated archive variants. The original #1 archives still require their distinct historical binary and must not be silently substituted. The downloadable snapshot resolves the runtime acquisition step only; each integration still requires its exact framework dependencies, documented local database and any external source files or tooling. Do not mix package environments or reuse database state.

| Hub PR | Reference / original instructions | Runtime route and exact entrypoint |
|---|---|---|
| [#1](https://github.com/AIGovDev/aigov-integrations/pull/1) | [Agent ecosystem reference pack (six bundles)](AGENT_RUNTIME_REFERENCES.md) | **New revalidated variant:** [six snapshot-specific archives](AGENT_RUNTIME_REVALIDATED.md). Different historical Core build for the original archives; do not substitute. See the legacy pin below. |
| [#2](https://github.com/AIGovDev/aigov-integrations/pull/2) | [Bruno](developer-tools/bruno/README.md) | Same binary and wheel. Install Bruno CLI 4.4.0; use exported `CORE_BINARY`, `CORE_WHEEL`, a fresh `bruno_fixture_*` loopback DB via `TEST_DATABASE_URL`, then `python reproduce.py` in the collection directory. |
| [#3](https://github.com/AIGovDev/aigov-integrations/pull/3) | [Postman/Newman](examples/postman/README.md) | Same binary; no wheel needed by this runner. Install pinned Newman 6.2.3; set `AIGOV_CORE_BIN="$CORE_BINARY"` and documented `NEWMAN_BIN`; run `python3 run-local-tests.py`. |
| [#4](https://github.com/AIGovDev/aigov-integrations/pull/4) | [Prefect archive](example-prefect-core-gate.tar.gz) | Same binary and wheel. Read extracted README, install its exact lock plus `$CORE_WHEEL`; substitute `$CORE_BINARY` and `$CORE_WHEEL` for the two flags in `test_native.py --hosts prefect`. |
| [#5](https://github.com/AIGovDev/aigov-integrations/pull/5) | [Hatchet archive](example-hatchet-core-gate.tar.gz) | Same binary and wheel. Follow extracted README and embedded engine prerequisites; run its `test_native.py --hosts hatchetengine` with the two verified absolute artifact paths and separate disposable DBs. |
| [#6](https://github.com/AIGovDev/aigov-integrations/pull/6) | [LiteLLM Router](examples/litellm-router/README.md) | Same binary and wheel. Use its lock and exact local DB guard; `run_local_router.py --binary "$CORE_BINARY" --sdk-wheel "$CORE_WHEEL"` plus the documented flags. |
| [#7](https://github.com/AIGovDev/aigov-integrations/pull/7) | [Partial-workflow recovery benchmark](benchmarks/partial-workflow-recovery/README.md) | Same binary and wheel. Use `benchmark.py --binary "$CORE_BINARY" --sdk-wheel "$CORE_WHEEL"` and documented loopback DB; write fresh JSONL and run `verify_results.py` on it. |
| [#8](https://github.com/AIGovDev/aigov-integrations/pull/8) | [OpenHands tool definition](OPENHANDS-REFERENCE.md) | Same binary and wheel. Extract the linked bundle; configure its separate SDK environments, then `live.py --binary "$CORE_BINARY" --sdk-wheel "$CORE_WHEEL"` and documented DB flags. |
| [#9](https://github.com/AIGovDev/aigov-integrations/pull/9) | [Haystack Agent.run](HAYSTACK-REFERENCE.md) | Same binary and wheel. Extract linked bundle, install separate SDK/host environments; `live.py --binary "$CORE_BINARY" --sdk-wheel "$CORE_WHEEL"` with documented DB flags. |
| [#10](https://github.com/AIGovDev/aigov-integrations/pull/10) | [BFCL dispatcher](BFCL-REFERENCE.md) | Same binary and installed wheel. Fetch the three exact upstream files as required by the bundle, verify their Git blobs, then run `run_bfcl.py --binary "$CORE_BINARY"` plus documented upstream and disposable DB flags; not an official BFCL score. |
| [#11](https://github.com/AIGovDev/aigov-integrations/pull/11) | [A2A proposal boundary](A2A-REFERENCE.md) | Same binary and wheel. Extract linked bundle, install matching wheel and locked dependencies; run `validate_live.py` with its exact documented inputs. |
| [#12](https://github.com/AIGovDev/aigov-integrations/pull/12) | [Strands reviewed ticket](STRANDS-REFERENCE.md) | Same binary and installed wheel. Use extracted README's lock and `test_native.py --binary "$CORE_BINARY"` with a fresh disposable loopback DB and distinct Core port. |
| [#13](https://github.com/AIGovDev/aigov-integrations/pull/13) | [Mastra workflow](MASTRA-REFERENCE.md) | Same binary and installed wheel. Extract linked bundle, install SDK and exact Node lock; run `live.py --binary "$CORE_BINARY" --platform mastra` with separate fresh loopback DB and port. |

For a bundle verify the hub manifest and its own internal manifest before
running its original instructions. Use the actual flags and environment
variables from that bundle: the table intentionally does not invent a
universal database URL or simplify away security guards. Historical results
and archives remain exactly as reviewed. Some packages have distinct Python
and Node environments. Use new output files for reruns, not the bundled
historical evidence.

### Original legacy agent pack (#1): preserved historical evidence

Its recorded native source/SDK is [b4c6991690a652083f5746e98d71a42949ee5ac5](https://github.com/AIGovDev/aigov-core/tree/b4c6991690a652083f5746e98d71a42949ee5ac5), not b5c898ec.
Original [CI run 51359395517](https://github.com/AIGovDev/aigov-core/actions/runs/51359395517),
artifact ID 17673003660, original ZIP SHA-256
`37992e2dc50e152e41b52e3297abaa34a6cea031861fbd891b1bf4dc886e85d9`
and binary SHA-256
`3cd9f24e9da765b62afad8cd6e54598f3d9a39039fa82cc504d1070987235f7b`.
On 27 December 2026 the authorized artifact download returned HTTP 404;
this helper does **not** substitute the new binary or alter the guard. Use an
independently retained exact copy plus the pinned SDK source if available.
A new native rerun against the public b5c898ec snapshot has now been completed
in [six additive archive variants](AGENT_RUNTIME_REVALIDATED.md). These do not
change or retroactively reclassify the existing recorded results.

## 3. Report your reproduction

Record the snapshot archive/binary/SDK digests, the hub commit, the exact
framework versions, the reproduction command, environment, actual result
and any limitations. Report mismatches and negative results as-is. The
original reviewed runs do not establish independent third-party evaluations,
production security, legal compliance or upstream endorsement.

### Download route validation (27 December 2026)

- Public HTTPS download and local-file reuse both passed the exact outer,
  12 internal, binary and wheel digest checks; tampered input was refused
  before extraction and no failed output directory remained.
- All twelve directly matching routes were compared to the original immutable
  evidence pins. The thirteenth now uses separate native-revalidated variants;
  its historical build remains preserved with the original artifact blocker.
- The unchanged Postman/Newman fixture (#3) was rerun using the binary from
  this helper's public download: 7/7 requests, 11/11 assertions, zero failures
  and zero HTTP requests reaching the disallowed-base canary.
- The offline route tests (`python3 -B -m unittest -v test_download_routes.py`)
  and the existing catalog/integrity tests pass. No fresh native rerun is
  asserted for the other eleven exact-artifact routes merely because the
  download path was verified.

Later on 27 December 2026, [the six replacement-route variants](AGENT_RUNTIME_REVALIDATED.md)
were freshly validated against the exact published Core snapshot. The original
archive hashes remain unchanged; the distinct new archives provide the remaining
route for #1.
