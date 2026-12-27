# Data and workflow reference integrations

**Permission is all you need.**

These five AIGov-authored references address authorization at workflow and data mutation boundaries. They complement the agent-oriented references and use synthetic, disposable local fixtures. They are not upstream integrations, production deployments, or third-party endorsements.

## Reproduction prerequisites

Each archive is a self-contained reference with scoped authored code, pinned dependency versions, tests, results, limitations, and an AGPL-3.0-only code license. Verify the archive checksum before extracting, then check its internal `MANIFEST.sha256` and follow its README. Never use a shared or production database, broker, data directory, or credential.

Use the exact published [Core research snapshot](https://github.com/AIGovDev/aigov-integrations/releases/tag/core-repro-b5c898ec) from source `b5c898ec5218e21e39a0e42031c149a6f3a33e9d`; this is not a new official Core version or arbitrary/latest-staging compatibility. The pinned **Linux x86_64** native archive is available at [permanent download](https://github.com/AIGovDev/aigov-integrations/releases/download/core-repro-b5c898ec/aigov-core-repro-b5c898ec-linux-x86_64.tar.gz).

```sh
curl --fail --location --output aigov-core-repro-b5c898ec-linux-x86_64.tar.gz \
  https://github.com/AIGovDev/aigov-integrations/releases/download/core-repro-b5c898ec/aigov-core-repro-b5c898ec-linux-x86_64.tar.gz
printf '%s  %s\n' 7739cb1479321c46a2e917a70e7c5353dde493d4fcdf0b4b587405719fbead2f aigov-core-repro-b5c898ec-linux-x86_64.tar.gz | sha256sum -c -
# Only extract after successful SHA-256 verification, into a new directory.
```

The native binary SHA-256 is `1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9`; the matching SDK wheel SHA-256 is `1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f`. The snapshot's corresponding source and registry source archives and licensing notes are available from the release. No third-party source or runtime binaries are redistributed inside the individual references.

## Results and exact archive pins

| Native boundary | Archive | Fresh local evidence | SHA-256 |
| --- | --- | --- | --- |
| Flytekit 1.16.32, decorated `@workflow` / `@task` | [Flyte](flyte-reference-b5c898ec.tar.gz) | 10/10 scoped workflow scenarios, 55/55 Core checks, 6/6 guard regressions | `3bc87d4d0d7d019dfbf3d555fc234e76f347a82db409f2ac3cfc96a3aecc434f` |
| Celery 5.7.0, actual non-eager embedded solo worker and memory broker | [Celery](example-celery-native-core-gate.tar.gz) | 10/10 scoped scenarios, 11 serialized deliveries, 55/55 Core checks, 7/7 guard regressions | `041e38a417e2fac8a31fc9d973f50960a6148c1b020b8a223a45ba51eae5f239` |
| PyArrow 25.0.1, actual IPC file write and independently reopened native reader | [PyArrow](example-pyarrow-core-gate-b5c898ec.tar.gz) | 9/9 scoped scenarios, 51/51 evidence checks, 13/13 guard regressions | `76f58632ad27333cf1de4303645b84bb2f7d8e2897232814a1e002037c6b4cb3` |
| Qdrant client 1.21.0, persistent embedded local store, upsert and delete | [Qdrant](example-qdrant-core-local.tar.gz) | 16/16 scoped scenarios in each of two new runs; 88/88 evidence checks per run; 14/14 guard regressions | `4a7247826a826d40cc9468e271455548338e8c97ca43f2750c3f49dd308942d1` |
| DuckDB 1.5.6, actual persistent SQL engine and independent read-only reopen | [DuckDB](agent-ref-duckdb-b5c898ec.tar.gz) | 9/9 scoped scenarios in each of two new runs; 51/51 evidence checks per run; 22/22 guard regressions | `339b00600d8a8c7ace846af126ef926d7bd6d3166c8ffb55429ff9a4f14e5a4d` |

Results recorded 27 December 2026: 54 distinct scripted scenarios, 300 associated evidence checks in one run per reference, and 62 separate guard regression tests. Repeat runs of DuckDB and Qdrant corroborate reproducibility and are not double-counted. These are heterogeneous scoped checks, not a pooled benchmark or evidence of independent external adoption. All five archives include exact checksums verified using the hub's reviewed archive checker (67 internal manifest entries).

## What the experiments establish

- **Flyte and Celery:** independent observation of a synthetic workflow effect, with Core decisions, executor outcomes and receipts distinct. Reusing the grant could not produce a duplicate effect; denial, changed arguments, revocation or unavailable Core did not produce the protected effect. An approved no-op can record a receipt without mutation. Flyte runs locally, not on a Flyte cluster. Celery uses an actual embedded non-eager worker but not a remote broker or crash/retry test.
- **DuckDB:** constrained fixed-schema and parameterized SQL mutation only, not arbitrary SQL authorization. The independently reopened reader verifies the intended row and unchanged control. A signed invalid input is refused by the performer, recording a receipt without a state change.
- **PyArrow:** a signed authorization binds a source digest; the performer rehashes the bytes before publication. A deliberately modified source after grant is refused and yields a receipt without creating the destination. The independent reader checks actual IPC bytes and the two-row table.
- **Qdrant:** native persistent embedded local store, separately reopened observer checks vector, payload and point existence on upsert/delete. This is not standalone Qdrant server, HTTP/gRPC, multi-node or cloud validation.

No arbitrary agent, model, distributed atomicity, exactly-once effect semantics, production readiness, vendor certification, security guarantee, or upstream acceptance is claimed. These synthetic fixtures do not stop code that bypasses the intended trusted boundary. Real deployments require isolated credentials, trusted identity, durable executor state, reconciliation and independent observation suited to the target system. Source and results are AI-assisted; code is distributed under AGPL-3.0-only per [NOTICE](NOTICE.md); dependency terms stay unchanged.

Check the hub metadata without executing integrations with `python3 -B -m unittest -v test_data_workflow_references.py`. For native reproduction, use the commands in each archive, not the static test.
