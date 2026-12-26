# AIGov Core read-only Bruno collection

A native Bruno collection for inspecting [AIGov Core](https://github.com/AIGovDev/aigov-core) using its documented [HTTP API v1](https://github.com/AIGovDev/aigov-core/blob/staging/api/aigov-http-v1.openapi.yaml). No dependency on AIGov Compliance or external service.

## Open in Bruno

Clone the repository and open this collection folder using Bruno's **Open Collection** action. Select the Local environment and set:

- `base_url`: your trusted Core loopback URL (default http://127.0.0.1:8088).
- `run_id`: a known existing synthetic run ID.
- `expected_verdict`: that run's expected recorded verdict.
- `api_key`: an appropriate credential for reading the tenant; set it as a secret in Bruno or in a temporary private environment file outside version control.

Do not use production credentials or live customer evidence. Use loopback and review the target URL before sending any credential. Bruno's Git sharing documentation: https://docs.usebruno.com/git-integration/embed-bruno-collection.

With Bruno CLI 4.4.0 installed, run in this collection folder:

```sh
bru run --env-file /absolute/path/to/local.private.bru --bail --noproxy
```

The requests are six GET operations: health, status, tenant-chain verification, run summary, audit export, and a negative anonymous-export check. Chain integrity is not permission; historical BLOCKED evidence is not a signature check and does not establish an externally observed effect. The collection does not authorize or execute tools.

## Reproduce the synthetic test

Use the native Core binary and Python SDK wheel from the same build. This test ran with Core `aigov_audit` SHA-256 `1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9`, Python wheel `aigov_py-0.4.0rc1-py3-none-any.whl` SHA-256 `1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f`, PostgreSQL 17.12 and Bruno CLI 4.4.0, on 26 December 2026.

Install the matching wheel into a dedicated Python environment, then set `CORE_BINARY` to the verified native binary, `TEST_DATABASE_URL` to an EMPTY disposable local PostgreSQL database named `bruno_fixture_<unique suffix>`, and `BRU_CLI` to the pinned Bruno executable (or bru on PATH). Run:

```sh
python reproduce.py
```

The reproduction helper creates an isolated native Core runtime using the SDK's trusted integration support; it records one approval request for a synthetic action but never grants the approval or executes the action. It reads through the actual API using temporary fixture credentials. It does write the synthetic fixture ledger to the specified disposable database; delete that database when done. Never target a real tenant.

Result: 6/6 real HTTP requests passed; 6/6 Bruno tests passed (including 401 for anonymous access). See [validation.log](validation.log). This is contract smoke testing for the pinned binaries, not a production assurance claim, platform certification or endorsement.

Authored executable collection and reproduction code: AGPL-3.0-only per [hub notice](../../NOTICE.md). No vendored dependency or change to upstream licensing. AI-assisted implementation and documentation.
