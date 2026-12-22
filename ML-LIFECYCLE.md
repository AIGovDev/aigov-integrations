# From versioned data to served predictions: four authorization boundaries

## Scope and evidence status

This technical case study includes four previously published standalone, local synthetic reference repositories and a **separate, newly implemented combined local workflow** using the same official SDKs. The individual fixture formats are not assumed interchangeable: the original four repositories were tested separately, and the new combined reference explicitly builds its own consistent synthetic artifacts. The combined local test passed seven scripted cases, but is not a production end-to-end deployment, evaluation of arbitrary model behavior, or independent certification. All source and recorded results are scoped to the pinned versions.

Why these boundaries matter: digest identity is not provenance on its own; successful validation is not human approval; promotion in a model registry is not deployment; and a deployment response is not a measurement of live predictions. Each example tests an explicit boundary and observes the resulting local state independently.

## 1. DVC: select the exact approved revision

Repository: [AIGov × DVC source at 722bb0d](https://github.com/AIGovDev/aigov-dvc/tree/722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a).

The fixture uses the real DVC CLI and public reading API against a disposable Git repository. The approved proposal binds a full Git commit, committed pointer bytes and independent hashes of actual dataset/model bytes. It refuses to interpret a mutable branch alias as an immutable identity. The performer re-reads both inputs before an authorized local pointer update.

[Published results](https://github.com/AIGovDev/aigov-dvc/blob/722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a/results.json): 12 tests passed. One direct DVC control plus eleven integrated cases, of which one changes the pointer and ten leave it unchanged. No remote cache or actual registry release was tested.

## 2. Great Expectations: verify data-quality evidence

Repository: [AIGov × Great Expectations at b8f943e](https://github.com/AIGovDev/aigov-great-expectations/tree/b8f943e22d1cb79aa668af91d9fe8512552695ba).

A real GX data batch runs four native expectation checks (row count, uniqueness, presence and allowed range). Its bounded Boolean result projection is bound to the fixture dataset, candidate manifest and rules. Passing results are required but do not grant permission to mutate a release pointer. Stale, altered, failed or newly generated but unapproved evidence is separately exercised.

[Published results](https://github.com/AIGovDev/aigov-great-expectations/blob/b8f943e22d1cb79aa668af91d9fe8512552695ba/results.json): 15 tests passed, including one approved pointer change, ten unchanged release controls and four individual expectation controls. The candidate is a synthetic manifest, not a trained model; the time window uses the fixture clock rather than an externally verified timestamp.

## 3. MLflow: authorize a registry pointer

Repository: [AIGov × MLflow at 4147a85](https://github.com/AIGovDev/aigov-mlflow-registry/tree/4147a857277a45f0f4ba8f56fe5c7ece52a5b460).

Real small sklearn models become locally registered MLflow versions. The signed approval binds the requested version, alias and an independently recomputed digest of the local artifact directory manifest. A separate registry client reads the resulting alias.

[Published results](https://github.com/AIGovDev/aigov-mlflow-registry/blob/4147a857277a45f0f4ba8f56fe5c7ece52a5b460/results.json): 10 tests passed. The allowed alias changes from version 1 to 2; nine alternatives leave it at 1. One artifact-mismatch case records a blocked receipt; that is not proof of an effect and must not be counted as one. No model is deployed or served. Registry APIs not routed through the governed adapter remain outside the experiment.

## 4. KServe: verify what is actually being invoked

Repository: [AIGov × KServe at 5824414](https://github.com/AIGovDev/aigov-kserve/tree/582441475be9ae0a4769a40d30c4dc04c97fb9db).

The actual KServe Python model repository and V1 prediction route run in an ASGI test process. A separate approval binds a small custom model manifest and exact affine coefficient JSON. The signed executor replaces the local runtime model; the test queries the actual SDK prediction route.

[Published results](https://github.com/AIGovDev/aigov-kserve/blob/582441475be9ae0a4769a40d30c4dc04c97fb9db/results.json): 13 tests passed. For inputs -2, 0, 3, predictions change from -2, 0, 3 to -3, 1, 7 only for the approved replacement; seven other integrated cases leave predictions unchanged and five additional SDK/input cases pass. The original workspace was lost before publication; source was reconstructed and retested, with identical outcomes, not proven byte-identical to the original archive. No InferenceService, Kubernetes controller, deployed HTTP service or production traffic was tested.

## Reproduce the four existing references independently

Run from a fresh isolated local workspace, without production credentials, model provider tokens, or an external database. Check prerequisites and dependency licenses at the linked repositories. All examples expect the native Core binary and Python SDK from the same exact source revision. The runbooks record Python and PostgreSQL versions and require an appropriate local Rust toolchain. Use a separate environment for each example rather than assuming their dependency locks are cross-compatible. Use a non-root account for PostgreSQL and leave tests to manage their own disposable database clusters, loopback ports and fixture keys.

```sh
git clone https://github.com/AIGovDev/aigov-core.git aigov-core
git -C aigov-core checkout --detach 296fc39571f77113e5ef5fee9c41a51b729d9056

git clone https://github.com/AIGovDev/aigov-dvc.git aigov-dvc
git -C aigov-dvc checkout --detach 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a

git clone https://github.com/AIGovDev/aigov-great-expectations.git aigov-great-expectations
git -C aigov-great-expectations checkout --detach b8f943e22d1cb79aa668af91d9fe8512552695ba

git clone https://github.com/AIGovDev/aigov-mlflow-registry.git aigov-mlflow-registry
git -C aigov-mlflow-registry checkout --detach 4147a857277a45f0f4ba8f56fe5c7ece52a5b460

git clone https://github.com/AIGovDev/aigov-kserve.git aigov-kserve
git -C aigov-kserve checkout --detach 582441475be9ae0a4769a40d30c4dc04c97fb9db
```

Follow each pinned README's install and reproduce section in its directory, with the local paths to the freshly cloned actual Core binary/source and PostgreSQL utilities. From each reference repository, use the test entry point indicated below **after** installing its recorded requirements and matching Core SDK, and building the exact native revision according to its README. Set the test-specific environment variables and disable optional telemetry where its README specifies. Check each repository's SHA256 manifest before running.

| Stage | Native entry point exercised by tests | Reproduction entry point | Published pass count |
|---|---|---|---:|
| DVC | DVC init/add CLI and dvc.api.open/read | `pytest -q -s` | 12 |
| GX | Native Batch.validate and validate/release CLI | `.venv/bin/python -m pytest -xq -s` | 15 |
| MLflow | MlflowClient alias setters and independent alias lookup | `.venv/bin/python -m pytest -xq -s` | 10 |
| KServe | ModelRepository replacement and actual V1 ASGI predict | `.venv/bin/python -m pytest -xq -s` | 13 |

These are separate pass counts, not one end-to-end test. Check observed external states, not just passing commands or authorization verdicts.

## New combined local workflow (executed and verified)

[Download the full source, test suite and result record](example-29-ml-lifecycle.tar.gz). The archive includes the exact tested source, requirements, observed results and reproduction instructions; the compatibility report records the distributed SHA-256 and the original review archive checksum.

The actual test uses DVC 3.67.1, GX 1.25.0, scikit-learn 1.10.0, MLflow 3.19.0, skops 0.16.0 and native KServe Python SDK 0.21.0. Public native Core revision 296fc39571f77113e5ef5fee9c41a51b729d9056 (SDK 0.4.0rc1) was used with isolated local test storage.

Git/DVC create and read full-revision CSV records, including a newer invalid dataset. GX performs four actual check operations and creates a bounded projection of observed results. Two actual synthetic linear regressions are fitted from validated revisions, persisted via skops and registered in the local MLflow SQLite registry. A simulated operator approves the exact data/Git pointer and validation identities, model-directory manifest and version, and prior registry/runtime state. The signed executor rechecks identity before it updates the selected alias and actual KServe Python model repository. Independent MlflowClient alias readback and native KServe V1 ASGI prediction readback observe the two effects.

| Case | Outcome | Alias after | Prediction at x=3 after | Execution receipt |
|---|---|---:|---:|---|
| Approved exact candidate | Executed | 2 | 7 | Yes |
| Changed revision, mismatched model provenance | Invalid | 1 | 3 | No |
| Different valid but unapproved candidate | Denied | 1 | 3 | No |
| Failed GX validation | Invalid | 1 | 3 | No |
| Changed model-directory artifact after approval | Denied | 1 | 3 | No |
| Missing approval | No approval | 1 | 3 | No |
| Unavailable Core | Unknown authorization | 1 | 3 | No |

Seven local tests passed in 10.56 seconds, with 15 upstream deprecation warnings. All seven Core ledgers were verified. This is a separate local test result, not a pooled result with the four previously recorded standalone reference suites.

### Reproduce the combined reference

In a fresh disposable local directory, obtain the source archive above and verify its SHA-256 against the [compatibility report](COMPATIBILITY.md). Extract the archive in an empty directory, validate its internal manifest, install its exact tested dependencies and the native Core SDK from the listed public source revision, and build the matching Core binary. Make local non-root PostgreSQL utilities available. Set `AIGOV_TEST_CORE_BINARY` and `AIGOV_TEST_PG_BIN` to those local paths, then run `python -m pytest -q -s` within the extracted reference. The README in the archive gives the complete scope and prerequisites.

### What the combined test does not establish

Training, artifact construction and the baseline registry setup precede authorization; the consequential controlled effect is the candidate alias and selected runtime-model update. The two observed local effects are not an atomic transaction with each other or Core. A failure after a first effect may leave partial state, so an exceptional outcome is unknown, not proof nothing changed. An alias update is not universally coupled to serving deployment. Data/model lineage records and paths are trusted synthetic fixture inputs, not independently signed provenance. The native KServe endpoint is an in-process ASGI test path, not a Kubernetes InferenceService, controller or live listening server.

Further work requires real deployment/readback and trust boundaries, verified operator revocation and expiry in the combined path, independent-writer concurrency, crash reconciliation, and explicit contracts for failure/partial effects. None are claimed here. The examples remain external to upstream projects, and this guide does not establish upstream endorsement, legal compliance, performance improvement, production readiness, or completion of any private research or submission. Source and validation preparation were AI-assisted and not independently evaluated.
