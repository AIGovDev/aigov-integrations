# AIGov Core: local Postman collection

A local-only API collection for the native AIGov Core audit runtime. Import `AIGov-Core.postman_collection.json` and `local.postman_environment.json` into a local collection runner. This is not a hosted API, official Postman integration, deployment, independent evaluation, or execution-authorization guarantee.

The seven requests use a synthetic discovery event and independently check the expected historical BLOCKED verdict, exported schema, hash-chain result and rejection of a wrong credential. Successful ledger verification does not imply an approved execution. A global pre-request guard skips all requests unless the base URL is precisely HTTP on the literal 127.0.0.1 loopback with a port; it does not permit public API endpoint use.

## Run locally

Reference Core: [b5c898ec5218e21e39a0e42031c149a6f3a33e9d](https://github.com/AIGovDev/aigov-core/tree/b5c898ec5218e21e39a0e42031c149a6f3a33e9d), historical pre-release CI build, not asserted stable; [run 51625865546](https://github.com/AIGovDev/aigov-core/actions/runs/51625865546), artifact 17783139163, archive SHA-256 `4374399e414c68e0b489a3bd745d8464cfd7ea5be16da19e3605a8a609af9fc6`. Follow the [runtime quickstart at that revision](https://github.com/AIGovDev/aigov-core/blob/b5c898ec5218e21e39a0e42031c149a6f3a33e9d/docs/quickstart-runtime.md) and start an isolated native Core service with a fresh disposable ledger on 127.0.0.1, a newly generated test API key, and an explicit one-key-to-one-tenant map. Do not use any production data or keys, bind a public address, or substitute a live API.

The supplied environment has an empty token; set it locally without syncing or sharing. Keep redirects disabled, run in order, and avoid exporting any environment or raw runner report containing credentials. To import and run entirely locally, use the actual free Newman CLI (pinned 6.2.3):
```bash
npm install --prefix ./local-tools --no-audit --no-fund --ignore-scripts newman@6.2.3
export AIGOV_CORE_BIN=/absolute/path/to/verified/aigov_audit
export NEWMAN_BIN="$PWD/local-tools/node_modules/.bin/newman"
python3 run-local-tests.py
```
For the exact recorded replay the script enforces the upstream verified CI binary SHA-256 `1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9`. A separately built binary can be tested using the same collection and documented fresh environment, but must not be presented as the exact recorded artifact. The script starts and then terminates a separate Core process, generates a fresh temporary token, writes its private environment/report only to a temporary directory, and returns a sanitized summary. Do not check in a generated local-tools directory, raw Newman reports, environment credentials, or ledger.

## Native validation, 27 December 2026

[Sanitized result](TEST_RESULTS.json): actual Newman 6.2.3 ran all seven requests against the SHA-verified native AIGov Core (11/11 assertions; six HTTP 200 responses and one expected HTTP 401, zero failures). A separate disallowed-base test used a loopback-only canary, confirmed zero HTTP calls and zero executed requests. No public target was contacted, no external state/action asserted, and no production deployment occurred. Desktop Postman UI and public network were not tested.

## Publication and license scope

This is a repository-only reference; it is not published to Postman's API Network. Direct network publication was not pursued because of the additional customer-content rights and indemnity obligations in the [Postman Terms of Service](https://www.postman.com/legal/terms/). No account or public workspace was created and no Postman hosted service is required. Authored executable scripts and collection test code use AGPL-3.0-only ([code license](../../LICENSE-CODE)); existing [repository notice](../../NOTICE.md) applies, including its documentation/metadata scope. Upstream implementation and dependencies remain external under their own terms. AI-assisted implementation and validation. No upstream endorsement.
