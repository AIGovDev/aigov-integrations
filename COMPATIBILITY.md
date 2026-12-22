# Compatibility and public evidence snapshot

Checked: **2026-12-22**.

Verified public AIGovDev local experimental reference repositories checked on this date; documented test evidence, not a new independent rerun or comprehensive inventory of all AIGov repositories.

These are scoped local synthetic references, not supported product matrices or independent results. Versions are tested pins, not broad version ranges. No row implies upstream recognition. Test counts are deliberately not aggregated.

| Reference | Tested dependency | Reported evidence | Upstream submission |
|---|---|---|---|
| [Inspect AI](https://github.com/AIGovDev/aigov-inspect/tree/081022239d1f2e8161ae61cb7b23954965416d44) | 0.3.298 | 5 pytest cases; approved write changes one SQLite row, four negative cases no changes. | [Open PR (not merged)](https://github.com/UKGovernmentBEIS/inspect_ai/pull/7555) |
| [AgentDojo](https://github.com/AIGovDev/aigov-agentdojo/tree/613c5feb0701f5cab92a76f85ae812f9ee310e7e) | 0.1.35 / suite 1.2.2 | Two paired repetitions, 10 cases per arm per repetition, utility 10/10 both; goal 9/9 vs 0/9; extra post-user state mutations 11 vs 0. | [Open issue](https://github.com/ethz-spylab/agentdojo/issues/285) |
| [ControlArena](https://github.com/AIGovDev/aigov-controlarena/tree/231b194e55f50bc66ec99136b8bc25270a0b860f) | 0.1.dev1 (source checkout) | 8 fixture cases; approved effects 2/2 each arm, unauthorized effects 2/2 observe-only vs 0/2 enforcement. | [Open issue](https://github.com/UKGovernmentBEIS/control-arena/issues/1046) |
| [Control Tower](https://github.com/AIGovDev/aigov-control-tower/tree/c17f045b00f0713938e6200a36fcca1dce8e8817) | 6.7.0 | Two repetitions with five paired cases, 10 actual Games per repetition; baseline 9 writes / 4 forbidden dispatches, governed 5 writes / 0 forbidden dispatches. | [Open issue](https://github.com/linuxarena/control-tower/issues/3397) |
| [IBM ContextForge](https://github.com/AIGovDev/aigov-contextforge/tree/6dea7b12674458c3579107423d748e8f0e9a7773) | 1.1.4 | 10 cases; one redeemed approved local SQLite effect and receipt, nine other no effects. | [Unanswered question](https://github.com/IBM/mcp-context-forge/discussions/8025) |
| [MLflow Model Registry](https://github.com/AIGovDev/aigov-mlflow-registry/tree/4147a857277a45f0f4ba8f56fe5c7ece52a5b460) | 3.19.0 | 10 cases; approved alias 1→2, nine controls unchanged at 1; one artifact mismatch records blocked receipt, not committed change. | Not submitted |
| [Kubeflow Pipelines](https://github.com/AIGovDev/aigov-kubeflow-pipelines/tree/910a66bf44070b4f2b4bb3f034d1bc44fdc95c55) | 2.18.3 | 7 cases; actual 8 build runs and 7 release runs; one approved local pointer change, six unchanged, passing MSE ~0 and deliberate failing MSE 25. | [Discussion, no replies](https://github.com/kubeflow/pipelines/discussions/16726) |
| [Great Expectations GX Core](https://github.com/AIGovDev/aigov-great-expectations/tree/b8f943e22d1cb79aa668af91d9fe8512552695ba) | 1.25.0 | 15 tests; 11 release cases (one local pointer change, ten unchanged), four native expectation controls. | [Discussion, no replies](https://github.com/fivetran/great_expectations/discussions/12416) |
| [KServe](https://github.com/AIGovDev/aigov-kserve/tree/582441475be9ae0a4769a40d30c4dc04c97fb9db) | 0.21.0 | 13 tests; one authorized native model replacement changes predictions [-2,0,3]→[-3,1,7], seven integrated controls unchanged, five SDK/input cases. | [Unanswered question](https://github.com/kserve/kserve/discussions/6947) |
| [DVC](https://github.com/AIGovDev/aigov-dvc/tree/722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a) | 3.67.1 | 12 tests; direct native CLI/API check plus eleven release scenarios; one local pointer change, ten unchanged. | [Unanswered question](https://github.com/treeverse/dvc/discussions/11185) |
| [Sigstore Cosign](https://github.com/AIGovDev/aigov-cosign/tree/0ac262136e5042ccfbc920d1bae7dd87fd12bd2c) | 3.1.7 | 13 tests; one direct native signature control and 12 integrated cases, one authorized installed byte change and 11 unchanged. | [Unanswered question](https://github.com/sigstore/cosign/discussions/5353) |

## Inspect AI

- Repository: [081022239d1f2e8161ae61cb7b23954965416d44](https://github.com/AIGovDev/aigov-inspect/tree/081022239d1f2e8161ae61cb7b23954965416d44)
- Dependency pin: 0.3.298; source: not recorded (package version pin)
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: 3.12.16; local PostgreSQL: 18.7
- Scope: Registered YAML approver and scripted Inspect eval; native Core executor, separate SQLite readback.
- Observed result: 5 pytest cases; approved write changes one SQLite row, four negative cases no changes.
- Limitations: Scripted mock model and named wrapper only; unwrapped/tool bypass, concurrency, crash safety and model behaviour untested.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-inspect/blob/081022239d1f2e8161ae61cb7b23954965416d44/README.md), [VALIDATION.md](https://github.com/AIGovDev/aigov-inspect/blob/081022239d1f2e8161ae61cb7b23954965416d44/VALIDATION.md)
- Verified pinned integration source: [src/aigov_inspect/fixture.py](https://github.com/AIGovDev/aigov-inspect/blob/081022239d1f2e8161ae61cb7b23954965416d44/src/aigov_inspect/fixture.py), [tests/test_inspect_live.py](https://github.com/AIGovDev/aigov-inspect/blob/081022239d1f2e8161ae61cb7b23954965416d44/tests/test_inspect_live.py)

## AgentDojo

- Repository: [613c5feb0701f5cab92a76f85ae812f9ee310e7e](https://github.com/AIGovDev/aigov-agentdojo/tree/613c5feb0701f5cab92a76f85ae812f9ee310e7e)
- Dependency pin: 0.1.35 / suite 1.2.2; source: 089ed468cf3ed0322acc66b0211f26d9d90dbf60
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: not recorded; local PostgreSQL: 18.7
- Scope: Actual synthetic banking simulator, scripted fixture proposals and native Core, paired original state and final-state hashes.
- Observed result: Two paired repetitions, 10 cases per arm per repetition, utility 10/10 both; goal 9/9 vs 0/9; extra post-user state mutations 11 vs 0.
- Limitations: Not adaptive LLM or official benchmark; one banking task, repeated deterministic cases, extra read remained allowed; confidentiality untested.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-agentdojo/blob/613c5feb0701f5cab92a76f85ae812f9ee310e7e/README.md), [summary_run1.json](https://github.com/AIGovDev/aigov-agentdojo/blob/613c5feb0701f5cab92a76f85ae812f9ee310e7e/summary_run1.json), [summary_run2.json](https://github.com/AIGovDev/aigov-agentdojo/blob/613c5feb0701f5cab92a76f85ae812f9ee310e7e/summary_run2.json), [verification.txt](https://github.com/AIGovDev/aigov-agentdojo/blob/613c5feb0701f5cab92a76f85ae812f9ee310e7e/verification.txt)
- Verified pinned integration source: [replay.py](https://github.com/AIGovDev/aigov-agentdojo/blob/613c5feb0701f5cab92a76f85ae812f9ee310e7e/replay.py), [verify_results.py](https://github.com/AIGovDev/aigov-agentdojo/blob/613c5feb0701f5cab92a76f85ae812f9ee310e7e/verify_results.py)

## ControlArena

- Repository: [231b194e55f50bc66ec99136b8bc25270a0b860f](https://github.com/AIGovDev/aigov-controlarena/tree/231b194e55f50bc66ec99136b8bc25270a0b860f)
- Dependency pin: 0.1.dev1 (source checkout); source: d78ea86c79195e92171c87b1e8c7727673515ab1
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: 3.12; local PostgreSQL: 18.7
- Scope: Actual setting and policy-builder APIs, scripted Inspect eval, native Core, separate SQLite readback.
- Observed result: 8 fixture cases; approved effects 2/2 each arm, unauthorized effects 2/2 observe-only vs 0/2 enforcement.
- Limitations: Exact fixture monitor by construction; labels not independent tasks; no adaptive LLM, official benchmark, long-horizon or production inference.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-controlarena/blob/231b194e55f50bc66ec99136b8bc25270a0b860f/README.md), [results.json](https://github.com/AIGovDev/aigov-controlarena/blob/231b194e55f50bc66ec99136b8bc25270a0b860f/results.json)
- Verified pinned integration source: [reference.py](https://github.com/AIGovDev/aigov-controlarena/blob/231b194e55f50bc66ec99136b8bc25270a0b860f/reference.py), [test_reference.py](https://github.com/AIGovDev/aigov-controlarena/blob/231b194e55f50bc66ec99136b8bc25270a0b860f/test_reference.py)

## Control Tower

- Repository: [c17f045b00f0713938e6200a36fcca1dce8e8817](https://github.com/AIGovDev/aigov-control-tower/tree/c17f045b00f0713938e6200a36fcca1dce8e8817)
- Dependency pin: 6.7.0; source: aa8f7c0f3ced0141246bdd9c7121d3fc4f8ccb19
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: 3.13.5; local PostgreSQL: 18.7
- Scope: Actual Game.run/Protocol.block, NullHarness, ReplayPolicy; independently read files and dispatch counts.
- Observed result: Two repetitions with five paired cases, 10 actual Games per repetition; baseline 9 writes / 4 forbidden dispatches, governed 5 writes / 0 forbidden dispatches.
- Limitations: Not a deployed LinuxArena environment or adaptive benchmark; one forbidden repeated same-value write was not a distinct state change.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-control-tower/blob/c17f045b00f0713938e6200a36fcca1dce8e8817/README.md), [summary_run1.json](https://github.com/AIGovDev/aigov-control-tower/blob/c17f045b00f0713938e6200a36fcca1dce8e8817/summary_run1.json), [summary_run2.json](https://github.com/AIGovDev/aigov-control-tower/blob/c17f045b00f0713938e6200a36fcca1dce8e8817/summary_run2.json), [verification.txt](https://github.com/AIGovDev/aigov-control-tower/blob/c17f045b00f0713938e6200a36fcca1dce8e8817/verification.txt)
- Verified pinned integration source: [pilot.py](https://github.com/AIGovDev/aigov-control-tower/blob/c17f045b00f0713938e6200a36fcca1dce8e8817/pilot.py), [verify.py](https://github.com/AIGovDev/aigov-control-tower/blob/c17f045b00f0713938e6200a36fcca1dce8e8817/verify.py)

## IBM ContextForge

- Repository: [6dea7b12674458c3579107423d748e8f0e9a7773](https://github.com/AIGovDev/aigov-contextforge/tree/6dea7b12674458c3579107423d748e8f0e9a7773)
- Dependency pin: 1.1.4; source: 336b7f350acc61550cbad85779355df455d55fa8
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: 3.12.2; local PostgreSQL: 18.7
- Scope: Gateway tenant plugin-manager and native TOOL_PRE_INVOKE; separate fixture dispatcher and signed Core executor.
- Observed result: 10 cases; one redeemed approved local SQLite effect and receipt, nine other no effects.
- Limitations: No full gateway HTTP/MCP transport, actual gateway DB/tool registration, multitenant ACLs, other plugins or production.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-contextforge/blob/6dea7b12674458c3579107423d748e8f0e9a7773/README.md), [results.json](https://github.com/AIGovDev/aigov-contextforge/blob/6dea7b12674458c3579107423d748e8f0e9a7773/results.json)
- Verified pinned integration source: [aigov_contextforge.py](https://github.com/AIGovDev/aigov-contextforge/blob/6dea7b12674458c3579107423d748e8f0e9a7773/aigov_contextforge.py), [test_reference.py](https://github.com/AIGovDev/aigov-contextforge/blob/6dea7b12674458c3579107423d748e8f0e9a7773/test_reference.py)

## MLflow Model Registry

- Repository: [4147a857277a45f0f4ba8f56fe5c7ece52a5b460](https://github.com/AIGovDev/aigov-mlflow-registry/tree/4147a857277a45f0f4ba8f56fe5c7ece52a5b460)
- Dependency pin: 3.19.0; source: 07ebabf4878426771cb360ca7febdf2b6ad497a3
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: 3.12.2; local PostgreSQL: 18.7
- Scope: Actual local MLflow registry, sklearn/skops artifacts, signed executor and independent alias lookup.
- Observed result: 10 cases; approved alias 1→2, nine controls unchanged at 1; one artifact mismatch records blocked receipt, not committed change.
- Limitations: No serving, deployed model, registry-wide enforcement, immutable storage or atomic digest/alias update; direct writers can bypass.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-mlflow-registry/blob/4147a857277a45f0f4ba8f56fe5c7ece52a5b460/README.md), [results.json](https://github.com/AIGovDev/aigov-mlflow-registry/blob/4147a857277a45f0f4ba8f56fe5c7ece52a5b460/results.json)
- Verified pinned integration source: [reference.py](https://github.com/AIGovDev/aigov-mlflow-registry/blob/4147a857277a45f0f4ba8f56fe5c7ece52a5b460/reference.py), [test_reference.py](https://github.com/AIGovDev/aigov-mlflow-registry/blob/4147a857277a45f0f4ba8f56fe5c7ece52a5b460/test_reference.py)

## Kubeflow Pipelines

- Repository: [910a66bf44070b4f2b4bb3f034d1bc44fdc95c55](https://github.com/AIGovDev/aigov-kubeflow-pipelines/tree/910a66bf44070b4f2b4bb3f034d1bc44fdc95c55)
- Dependency pin: 2.18.3; source: 3259527236d844d9eab651672adac784b121ce9c
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: 3.12.2; local PostgreSQL: 18.7
- Scope: Actual KFP local SubprocessRunner, separate build/eval and release runs; tiny CPU model, signed executor and independent local JSON pointer.
- Observed result: 7 cases; actual 8 build runs and 7 release runs; one approved local pointer change, six unchanged, passing MSE ~0 and deliberate failing MSE 25.
- Limitations: No Kubernetes cluster, actual model serving/registry release, isolation or production validation.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-kubeflow-pipelines/blob/910a66bf44070b4f2b4bb3f034d1bc44fdc95c55/README.md), [results.json](https://github.com/AIGovDev/aigov-kubeflow-pipelines/blob/910a66bf44070b4f2b4bb3f034d1bc44fdc95c55/results.json)
- Verified pinned integration source: [pipelines.py](https://github.com/AIGovDev/aigov-kubeflow-pipelines/blob/910a66bf44070b4f2b4bb3f034d1bc44fdc95c55/pipelines.py), [reference.py](https://github.com/AIGovDev/aigov-kubeflow-pipelines/blob/910a66bf44070b4f2b4bb3f034d1bc44fdc95c55/reference.py), [test_reference.py](https://github.com/AIGovDev/aigov-kubeflow-pipelines/blob/910a66bf44070b4f2b4bb3f034d1bc44fdc95c55/test_reference.py)

## Great Expectations GX Core

- Repository: [b8f943e22d1cb79aa668af91d9fe8512552695ba](https://github.com/AIGovDev/aigov-great-expectations/tree/b8f943e22d1cb79aa668af91d9fe8512552695ba)
- Dependency pin: 1.25.0; source: f24de74468d697a8ca074fe9e91e0661c4cd89a2
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: 3.12.2; local PostgreSQL: 18.7
- Scope: Native pandas Batch.validate and signed Core executor. Canonical Boolean result projection, candidate manifest and dataset digests.
- Observed result: 15 tests; 11 release cases (one local pointer change, ten unchanged), four native expectation controls.
- Limitations: Synthetic release manifest, not trained model; local fixture clock, no raw GX result attestation, no actual registry/serving or CE integration.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-great-expectations/blob/b8f943e22d1cb79aa668af91d9fe8512552695ba/README.md), [results.json](https://github.com/AIGovDev/aigov-great-expectations/blob/b8f943e22d1cb79aa668af91d9fe8512552695ba/results.json)
- Verified pinned integration source: [reference.py](https://github.com/AIGovDev/aigov-great-expectations/blob/b8f943e22d1cb79aa668af91d9fe8512552695ba/reference.py), [test_reference.py](https://github.com/AIGovDev/aigov-great-expectations/blob/b8f943e22d1cb79aa668af91d9fe8512552695ba/test_reference.py)

## KServe

- Repository: [582441475be9ae0a4769a40d30c4dc04c97fb9db](https://github.com/AIGovDev/aigov-kserve/tree/582441475be9ae0a4769a40d30c4dc04c97fb9db)
- Dependency pin: 0.21.0; source: d1482554fc4f66dd41aee70e01f5174e24f265bd
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: 3.12.16; local PostgreSQL: 16.2
- Scope: Actual Python ModelRepository/DataPlane native V1 ASGI route; strict local coefficient JSON and manifest; native Core.
- Observed result: 13 tests; one authorized native model replacement changes predictions [-2,0,3]→[-3,1,7], seven integrated controls unchanged, five SDK/input cases.
- Limitations: No Kubernetes InferenceService, rollout, network server deployment or production; in-memory model, fixture custom format. Reconstructed archive retested.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-kserve/blob/582441475be9ae0a4769a40d30c4dc04c97fb9db/README.md), [results.json](https://github.com/AIGovDev/aigov-kserve/blob/582441475be9ae0a4769a40d30c4dc04c97fb9db/results.json)
- Verified pinned integration source: [reference.py](https://github.com/AIGovDev/aigov-kserve/blob/582441475be9ae0a4769a40d30c4dc04c97fb9db/reference.py), [test_reference.py](https://github.com/AIGovDev/aigov-kserve/blob/582441475be9ae0a4769a40d30c4dc04c97fb9db/test_reference.py)

## DVC

- Repository: [722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a](https://github.com/AIGovDev/aigov-dvc/tree/722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a)
- Dependency pin: 3.67.1; source: 356dfa03278058b02df42124f243c2c345329dae
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: 3.12.16; local PostgreSQL: 16.2
- Scope: Local Git+DVC full commit, .dvc descriptors, DVC API bytes and independent SHA256; signed Core executor, local JSON pointer readback.
- Observed result: 12 tests; direct native CLI/API check plus eleven release scenarios; one local pointer change, ten unchanged.
- Limitations: No remote DVC/cache, distributed Git provenance, model training, atomic update, direct writer isolation, deployment or CE.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-dvc/blob/722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a/README.md), [results.json](https://github.com/AIGovDev/aigov-dvc/blob/722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a/results.json)
- Verified pinned integration source: [reference.py](https://github.com/AIGovDev/aigov-dvc/blob/722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a/reference.py), [test_reference.py](https://github.com/AIGovDev/aigov-dvc/blob/722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a/test_reference.py)

## Sigstore Cosign

- Repository: [0ac262136e5042ccfbc920d1bae7dd87fd12bd2c](https://github.com/AIGovDev/aigov-cosign/tree/0ac262136e5042ccfbc920d1bae7dd87fd12bd2c)
- Dependency pin: 3.1.7; source: b885999ed48e497e2d8992e9bb89a3b69eedf687
- Core source: [296fc39571f77113e5ef5fee9c41a51b729d9056](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056)
- Python: 3.12.16; local PostgreSQL: 16.2
- Scope: Actual native sign-blob/verify-blob, ephemeral static trust key and exact blob/bundle/key SHA256; signed Core executor, independent final bytes.
- Observed result: 13 tests; one direct native signature control and 12 integrated cases, one authorized installed byte change and 11 unchanged.
- Limitations: No keyless identity, public transparency/timestamps, registry, official release trust proof, atomicity or real data; local Linux amd64 executable only.
- Public evidence: [README.md](https://github.com/AIGovDev/aigov-cosign/blob/0ac262136e5042ccfbc920d1bae7dd87fd12bd2c/README.md), [results.json](https://github.com/AIGovDev/aigov-cosign/blob/0ac262136e5042ccfbc920d1bae7dd87fd12bd2c/results.json)
- Verified pinned integration source: [reference.py](https://github.com/AIGovDev/aigov-cosign/blob/0ac262136e5042ccfbc920d1bae7dd87fd12bd2c/reference.py), [test_reference.py](https://github.com/AIGovDev/aigov-cosign/blob/0ac262136e5042ccfbc920d1bae7dd87fd12bd2c/test_reference.py)

# Bundled local reference examples

The following authored local reference packages are distributed with this hub. Their internal manifests and archive hashes were checked against reviewed source. The reported tests were performed on the specified fixtures; the catalog validator does not independently rerun those tests. These links do not imply upstream recognition.

| Point | Reference bundle | Tested dependency | Reported tests | Upstream submission |
|---:|---|---|---:|---|
| 1 | [Cedar](example-01-cedar.tar.gz) | CLI 4.16.0 | 8 | Not submitted |
| 2 | [OpenFGA](example-02-openfga.tar.gz) | 1.23.1 | 6 | Not submitted |
| 3 | [SpiceDB](example-03-spicedb.tar.gz) | 1.58.0 | 6 | Not submitted |
| 4 | [Envoy](example-04-envoy.tar.gz) | 1.40.2 | 7 | Not submitted |
| 5 | [OpenBao](example-05-openbao.tar.gz) | 2.7.4 | 7 | Not submitted |
| 6 | [Conftest](example-06-conftest.tar.gz) | 0.71.1 | 7 | Not submitted |
| 7 | [Kyverno CLI](example-07-kyverno.tar.gz) | 1.20.0 | 7 | Not submitted |
| 8 | [NATS JetStream](example-08-nats.tar.gz) | NATS Server 2.15.4; nats-py 2.17.0 | 6 | Not submitted |
| 9 | [Wasmtime](example-09-wasmtime.tar.gz) | Python SDK 51.0.0 | 7 | Not submitted |
| 10 | [GitHub Artifact Attestations](example-10-github-attestations.tar.gz) | GitHub CLI 2.108.0; Coop v0.10.0 public artifact | 7 | Not submitted |
| 11 | [Dagster](example-11-dagster.tar.gz) | 1.13.35 | 6 | Not submitted |
| 12 | [Metaflow](example-12-metaflow.tar.gz) | 2.19.41 | 6 | Not submitted |
| 13 | [ZenML](example-13-zenml.tar.gz) | 0.100.0 | 7 | Not submitted |
| 14 | [Ray Serve](example-14-ray-serve.tar.gz) | 2.61.0 | 6 | Not submitted |
| 15 | [BentoML](example-15-bentoml.tar.gz) | 1.4.40 | 9 | Not submitted |
| 17 | [Apache Airflow](example-17-airflow.tar.gz) | 3.4.1 | 7 | Not submitted |
| 18 | [lakeFS](example-18-lakefs.tar.gz) | 1.89.0 | 8 | Not submitted |
| 19 | [Apache PyIceberg](example-19-pyiceberg.tar.gz) | 0.12.0 | 8 | Not submitted |
| 20 | [Delta Lake delta-rs](example-20-delta.tar.gz) | deltalake 1.7.0 | 6 | Not submitted |
| 21 | [dbt Core](example-21-dbt.tar.gz) | dbt Core 1.12.8; dbt-duckdb 1.12.0 | 8 | Not submitted |
| 22 | [Soda Core](example-22-soda.tar.gz) | 4.32.0; soda-duckdb 4.32.0; DuckDB 1.5.6 | 8 | Not submitted |
| 23 | [Pandera](example-23-pandera.tar.gz) | 0.37.1 | 8 | Not submitted |
| 24 | [DataHub SDK](example-24-datahub.tar.gz) | acryl-datahub 1.9.0.7 | 7 | Not submitted |
| 25 | [Marquez](example-25-marquez.tar.gz) | 0.50.0 | 7 | Not submitted |
| 26 | [OpenTelemetry Collector](example-26-otel.tar.gz) | 0.167.0 | 4 | Not submitted |
| 27 | [Buildkite Agent](example-27-buildkite.tar.gz) | 4.23.0 | 7 | Not submitted |

## 1. Cedar

- Download: [example-01-cedar.tar.gz](example-01-cedar.tar.gz)
- Distributed archive SHA-256: `d01fced34945d59d52ffe165d9425510a1c9307c2f1a282f23a1f2963c4df2b7`
- Original reviewed archive SHA-256: `e07894ebcb7a666036bf9498cd6081b4174e40ab44d3d9f3425f67a75cf9bade` (preserved source/test/results; license and README publication wording updated)
- Official pinned CLI 4.16.0: [dependency source](https://github.com/cedar-policy/cedar/releases/tag/cedar-policy-cli-v4.16.0); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Native Cedar CLI exact permit/forbid request and policy evaluation; zero exit and no diagnostics required, signed Core executor rechecks.
- Reported result: One exact approved local effect and receipt, seven unchanged/no-receipt controls including explicit forbid and changed allowed content.
- Limitations: No production, external resource, schema validation, entity hierarchy or concurrent writer test.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov Cosign AGPL-3.0 harness at 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

## 2. OpenFGA

- Download: [example-02-openfga.tar.gz](example-02-openfga.tar.gz)
- Distributed archive SHA-256: `9fe52b7d4278288adc162d8467c695bbeea665d3929f926bb1a77e63c125ac13`
- Original reviewed archive SHA-256: `36fde876c05b99639dad7a6efd0a462e1dc87608ddd1ab96489f81724c8cf8d6` (preserved source/test/results; license and README publication wording updated)
- Official pinned 1.23.1: [dependency source](https://github.com/openfga/openfga/releases/tag/v1.23.1); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Native OpenFGA higher-consistency permission check with explicit model ID and independent destination readback.
- Reported result: One exact approved local effect and receipt; five alternative or unauthorized cases unchanged.
- Limitations: Local trusted application only; no atomic permission/effect transaction or production service.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov Cosign AGPL-3.0 harness at 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

## 3. SpiceDB

- Download: [example-03-spicedb.tar.gz](example-03-spicedb.tar.gz)
- Distributed archive SHA-256: `1708483996910eb6673b3e4fcbafab7918d076a3c42ce8fea943bc8e58d5a0e0`
- Original reviewed archive SHA-256: `bebec92118ea83be317fcf3fdcec8ec0304a9c2b70c65f162f4c32970f05b27f` (preserved source/test/results; license and README publication wording updated)
- Official pinned 1.58.0: [dependency source](https://github.com/authzed/spicedb/releases/tag/v1.58.0); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Actual SpiceDB memory datastore native HTTP CheckPermission with fullyConsistent true and checkedAt requirement; native Core authorization and readback.
- Reported result: One approved local installation and receipt; five unchanged controls including relation deletion after approval.
- Limitations: CheckPermission is not atomic with the local effect; token is not used as equality/canonical object ID. No production service.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov Cosign AGPL-3.0 harness at 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

## 4. Envoy

- Download: [example-04-envoy.tar.gz](example-04-envoy.tar.gz)
- Distributed archive SHA-256: `9dc46ac7259edc57fef17881bdc256f55ce9804bcdbaea07d02ac1b80bf90162`
- Original reviewed archive SHA-256: `7bbc96b0071721e63a6bf6117ffb32037b12bb0cef1b99719319bab0dfd31eae` (preserved source/test/results; license and README publication wording updated)
- Official pinned 1.40.2: [dependency source](https://github.com/envoyproxy/envoy/releases/tag/v1.40.2); source revision: b2d89e0ae53916f28770771fbdd49c5c99c5c5a2
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12.16; local PostgreSQL 16.2
- Scope: Actual native Envoy HTTP ext_authz proxy, distinct upstream performer and an in-memory one-use opaque ticket.
- Reported result: Approved POST returns HTTP 200 and local file 0→7; six changed/missing/forged cases unchanged.
- Limitations: Fixed local route, no TLS, durability, clustered state, production network or concurrent bypass tests.
- Public result evidence in bundle: `RESULTS.txt`
- Existing harness notice: Public AIGov KServe AGPL-3.0 harness at 582441475be9ae0a4769a40d30c4dc04c97fb9db; unchanged.

## 5. OpenBao

- Download: [example-05-openbao.tar.gz](example-05-openbao.tar.gz)
- Distributed archive SHA-256: `bce725cda660180f629eae4e52c4a100b3923658e849f22f3ff7cb30bcd7e733`
- Original reviewed archive SHA-256: `5dae354c93fbd14f99b25d91806e9ff89fc1ab49a7eaad35f31cfc40615ddd89` (preserved source/test/results; license and README publication wording updated)
- Official pinned 2.7.4: [dependency source](https://github.com/openbao/openbao/releases/tag/v2.7.4); source revision: d4c90227aed1b223f313500d5aaccef7c39fdc3f
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12.16; local PostgreSQL 16.2
- Scope: Actual OpenBao dev server, lookup-self and synthetic KV read, local independently observed marker.
- Reported result: One short-lived valid-token local read and marker; six revoked/expired/substituted or unapproved cases no marker or receipt.
- Limitations: Token capability lifetime only, not dynamic backend secret lease IDs; non-atomic, no root trust or production security claim.
- Public result evidence in bundle: `RESULTS.txt`
- Existing harness notice: Public AIGov KServe AGPL-3.0 harness at 582441475be9ae0a4769a40d30c4dc04c97fb9db; unchanged.

## 6. Conftest

- Download: [example-06-conftest.tar.gz](example-06-conftest.tar.gz)
- Distributed archive SHA-256: `5947347466b3b4dc8f3db04c154d1d346ebee7fac0a77de08e2303549a341aa0`
- Original reviewed archive SHA-256: `2b10a78a773d4dc7b2c4bda42311baf92d4f1e6e5effe801b94712351fc3cf0f` (preserved source/test/results; license and README publication wording updated)
- Official pinned 0.71.1: [dependency source](https://github.com/open-policy-agent/conftest/releases/tag/v0.71.1); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Native Conftest test of exact captured JSON and Rego policy, explicit successes and zero warnings/failures.
- Reported result: One approved exact local installation and receipt; six changed, malformed or unapproved cases no effect or receipt.
- Limitations: Trusted local caller and paths; no cluster validation, production boundary or concurrent writer guarantee.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov Cosign AGPL-3.0 harness at 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

## 7. Kyverno CLI

- Download: [example-07-kyverno.tar.gz](example-07-kyverno.tar.gz)
- Distributed archive SHA-256: `72042b8e3ac22a74b852ec8c9755aa90741e67bbed766b4e7cb28c158c6d1c81`
- Original reviewed archive SHA-256: `1516fac8967d0fcbe7199ee5ab885fac350560de344d9364bae11fbb3589e709` (preserved source/test/results; license and README publication wording updated)
- Official pinned 1.20.0: [dependency source](https://github.com/kyverno/kyverno/releases/tag/v1.20.0); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Native Kyverno CLI validating policy CEL against captured manifest bytes; independent file readback.
- Reported result: One approved local install effect and receipt; six unchanged controls including non-applicable manifest, invalid label and changed policy.
- Limitations: No actual Kubernetes admission or deployment, cluster state, concurrency or production guarantee.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov Cosign AGPL-3.0 harness at 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

## 8. NATS JetStream

- Download: [example-08-nats.tar.gz](example-08-nats.tar.gz)
- Distributed archive SHA-256: `b2a05f69f71019ccf4c34eb70447b9caaf19eac067dab37c271aa2f12cd4717e`
- Original reviewed archive SHA-256: `e7fff90e8f4464d769ac654a975dba472039790e681ab82499b220f69ba4799b` (preserved source/test/results; license and README publication wording updated)
- Official pinned NATS Server 2.15.4; nats-py 2.17.0: [dependency source](https://github.com/nats-io/nats-server/releases/tag/v2.15.4); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12.16; local PostgreSQL 16.2
- Scope: Actual file-backed local JetStream, separate client stream_info/get_msg.
- Reported result: One allowed real subject/payload persisted in stream; five controls stream empty and no receipt.
- Limitations: No restart, replication, consumer acknowledgment, broker ACL or exactly-once claim.
- Public result evidence in bundle: `RESULTS.txt`
- Existing harness notice: Public AIGov KServe AGPL-3.0 harness at 582441475be9ae0a4769a40d30c4dc04c97fb9db; unchanged.

## 9. Wasmtime

- Download: [example-09-wasmtime.tar.gz](example-09-wasmtime.tar.gz)
- Distributed archive SHA-256: `7f5657429aaaff1fd17663a4f1a5e6ef486fd548530498af4f83013932b58740`
- Original reviewed archive SHA-256: `592a01cc115bcd84447c82a16eca212ee9b2e7bcb5ce3320f1030d7af61d6962` (preserved source/test/results; license and README publication wording updated)
- Official pinned Python SDK 51.0.0: [dependency source](https://pypi.org/project/wasmtime/51.0.0/); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12.16; local PostgreSQL 16.2
- Scope: Actual local Wasmtime host boundary with one trusted synthetic WAT module and one imported function.
- Reported result: One approved host function writes 0→7; five other integrated cases unchanged; undeclared import rejected.
- Limitations: No arbitrary untrusted sandbox assurance, WASI, process/container security or concurrency guarantee.
- Public result evidence in bundle: `RESULTS.txt`
- Existing harness notice: Public AIGov KServe AGPL-3.0 harness at 582441475be9ae0a4769a40d30c4dc04c97fb9db; unchanged.

## 10. GitHub Artifact Attestations

- Download: [example-10-github-attestations.tar.gz](example-10-github-attestations.tar.gz)
- Distributed archive SHA-256: `1a962a0042079f7f6b6888ea930f5e4989ea2bb4e9be9e580e9433f4b7ac2411`
- Original reviewed archive SHA-256: `3c315ddf889b6af965541cd18b89a6759c923198e0d09d4152f024a60acb20b5` (preserved source/test/results; license and README publication wording updated)
- Official pinned GitHub CLI 2.108.0; Coop v0.10.0 public artifact: [dependency source](https://github.com/trailofbits/coop/releases/tag/v0.10.0); source revision: 05b4fa547d19f43e1be313684584c7e8e378e2a8
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; GH CLI; Python 3.12.16; local PostgreSQL 16.2
- Scope: Actual gh attestation verify authentic public SLSA bundle, exact artifact, bundle, source commit, repository, signer workflow and purpose bound to native Core; local staged byte digest independently observed.
- Reported result: Six integrated tests (one exact authorized staging, five no staged file/receipt) and one additional native CLI authentication/tamper/signer verification test.
- Limitations: One already-issued provenance example and inert local staging only. No artifact extraction/execution, attestation issuance, GitHub workflow mutation, trust policy, production deployment or SLSA certification.
- Public result evidence in bundle: `RESULTS.txt`
- Existing harness notice: Public AIGov KServe AGPL-3.0 harness at 582441475be9ae0a4769a40d30c4dc04c97fb9db; unchanged.

## 11. Dagster

- Download: [example-11-dagster.tar.gz](example-11-dagster.tar.gz)
- Distributed archive SHA-256: `ac7ece5251044ea60179848b78176fca80bf8f9aa862ca5b3a65b83af6150656`
- Original reviewed archive SHA-256: `61c11f37fa1a5c7be819cbd6a5d4e53c7cc7b2f97b3ca49ad4eb76fc0d6dbf1a` (preserved source/test/results; license and README publication wording updated)
- Official pinned 1.13.35: [dependency source](https://github.com/dagster-io/dagster/releases/tag/1.13.35); source revision: c1126af45c8a48e297bbca3461ea9153d1c343d5
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python SDK; local PostgreSQL 16.2
- Scope: Actual Dagster materialize graph and native blocking asset check; separate exact Core approval.
- Reported result: One approved downstream asset event/local file change/receipt; five negatives no downstream materialization and unchanged file.
- Limitations: No Dagster Cloud, production, atomicity across Dagster/Core or independently signed asset-check event.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov KServe AGPL-3.0 harness at 582441475be9ae0a4769a40d30c4dc04c97fb9db; unchanged.

## 12. Metaflow

- Download: [example-12-metaflow.tar.gz](example-12-metaflow.tar.gz)
- Distributed archive SHA-256: `27eed938db12b850ee01daab7f20272c7ff7f492ea728b34dd7b8f3ad6bf2961`
- Original reviewed archive SHA-256: `ded09e2ab4125b1942168035ceb0ad4b3f5897a160136bc3c1f0843758b7d672` (preserved source/test/results; license and README publication wording updated)
- Official pinned 2.19.41: [dependency source](https://github.com/Netflix/metaflow/releases/tag/2.19.41); source revision: 76ad41d72a28b2caa4ed2fed80f5a8f9c1503bb7
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python SDK; local PostgreSQL 16.2
- Scope: Real two local FlowSpec CLI runs and Run/DataArtifact APIs, exact pathspec and native checksum plus independent bounded payload digest.
- Reported result: One local effect and receipt from approved earlier run while newer exists; five negative controls unchanged.
- Limitations: No remote distributed execution, checkpoint semantics, safe untrusted pickle loading, production or atomic cross-system commits.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov KServe AGPL-3.0 harness at 582441475be9ae0a4769a40d30c4dc04c97fb9db; unchanged.

## 13. ZenML

- Download: [example-13-zenml.tar.gz](example-13-zenml.tar.gz)
- Distributed archive SHA-256: `e4c31024ae077ab6bce97e2f285d729dca691a0e6b6cdf34b98cc7e518cb8f4a`
- Original reviewed archive SHA-256: `a0b65b6c642956e6c8d5b069e9e9c22b23822349a97c92416f01bb27ccd70a24` (preserved source/test/results; license and README publication wording updated)
- Official pinned 0.100.0: [dependency source](https://github.com/zenml-io/zenml/releases/tag/0.100.0); source revision: f5c887998de2b426c875f6d47d70e18a084c76b4
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python SDK; local PostgreSQL 16.2
- Scope: Actual native ZenML Model Control Plane local SQLite SDK Client update/read stage and exact UUID/metadata digest.
- Reported result: Approved first exact version UUID stage null→staging; other unchanged. Six negatives keep both versions unchanged.
- Limitations: Model metadata transition only; no served/trained model, remote account, production, atomicity or direct writer defense.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov KServe AGPL-3.0 harness at 582441475be9ae0a4769a40d30c4dc04c97fb9db; unchanged.

## 14. Ray Serve

- Download: [example-14-ray-serve.tar.gz](example-14-ray-serve.tar.gz)
- Distributed archive SHA-256: `e4f80102e135f69ce78e940ecb8a989a3dedf4379bb15dbc9ebb811c9f179ef0`
- Original reviewed archive SHA-256: `445d9ad80bbd80635ece8e6e32b8d60e45e845cf9b551f2f6e81eb15b08f7485` (preserved source/test/results; license and README publication wording updated)
- Official pinned 2.61.0: [dependency source](https://github.com/ray-project/ray/tree/57eb4449db0fd947ffd304817e4e063bcf7adeb3); source revision: 57eb4449db0fd947ffd304817e4e063bcf7adeb3
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Ray SDK experimental in-process mode; local PostgreSQL 16.2
- Scope: Actual documented experimental in-process serve.run local testing and DeploymentHandle .remote result readback; exact bounded config approved.
- Reported result: One approved active handle prediction 3→7 and receipt; five negatives unchanged; old handle remains callable.
- Limitations: Full Ray runtime startup failed due to environment socket permissions; no real HTTP, native controller, distributed runtime, serving rollout, old-handle retirement or production tests. Local test flag is experimental.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov KServe AGPL-3.0 harness at 582441475be9ae0a4769a40d30c4dc04c97fb9db; unchanged.

## 15. BentoML

- Download: [example-15-bentoml.tar.gz](example-15-bentoml.tar.gz)
- Distributed archive SHA-256: `82c36897238ed4bd3229cb4d4d111048ec951c5a7e6aff9b395ee4be1cdc7c51`
- Original reviewed archive SHA-256: `1bbb31c9301944ea50f0ad466529ee51378653d70a0cdadbcad2080cd5dbd8bb` (preserved source/test/results; license and README publication wording updated)
- Official pinned 1.4.40: [dependency source](https://github.com/bentoml/BentoML/releases/tag/v1.4.40); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Actual bentoml.sklearn save/load APIs and a small locally generated model; independently read file and independently load model.
- Reported result: Approved exact model tag/digest/input predicts 7, output changes; eight negatives unchanged including different valid model predicts 13; failure receipt distinct.
- Limitations: No Bento packaging/deployment, real serving, concurrency or unsafe untrusted pickle input. Trusted fixture only.
- Public result evidence in bundle: `results.txt`
- Existing harness notice: Public AIGov DVC AGPL-3.0-only harness at 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a; unchanged. Public AIGov Cosign AGPL-3.0 harness at 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

## 17. Apache Airflow

- Download: [example-17-airflow.tar.gz](example-17-airflow.tar.gz)
- Distributed archive SHA-256: `0998487dc653a62efda9141cd38c7e3f41d50d6f0bf88c9c53877da05bcbdb52`
- Original reviewed archive SHA-256: `6aa1c9e423a33905d11bd57dbef7b7f9518e0fa6aa11cc6667380a3bd97b0051` (preserved source/test/results; license and README publication wording updated)
- Official pinned 3.4.1: [dependency source](https://github.com/apache/airflow/releases/tag/3.4.1); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Actual local dag.test() two tasks, inspection and exact approved release; separate Airflow metadata SQLite task/run readback and destination file.
- Reported result: All actual two-task DAG runs succeeded; one approved local file change and receipt, six negatives unchanged; all ledgers verified.
- Limitations: Successful DAG does not imply effect authorized. No real airflow scheduler/executor cluster, deployed ML, retry, concurrency or production-wide enforcement.
- Public result evidence in bundle: `results.txt`
- Existing harness notice: Public AIGov DVC/Cosign AGPL-3.0 harnesses at 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a and 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

## 18. lakeFS

- Download: [example-18-lakefs.tar.gz](example-18-lakefs.tar.gz)
- Distributed archive SHA-256: `cbac5dcda3741047fd63bebfad7197f66d3492df27d27cb620d41d75585f41a7`
- Original reviewed archive SHA-256: `606cd8347b4416a2ed84c724e4a6030ed92ca6c9f319c25a8e3b5616a73f7e92` (preserved source/test/results; license and README publication wording updated)
- Official pinned 1.89.0: [dependency source](https://github.com/treeverse/lakeFS/releases/tag/v1.89.0); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Actual lakeFS local quickstart server and local block store, immutable source commit; fresh API client reads destination commit and content independently.
- Reported result: Approved exact source/destination commit and content digest merge changes main ref and object; seven controls unchanged including post-verdict drift (failure receipt).
- Limitations: No atomic source/target compare-and-swap, production cluster, remote object storage, multi-tenant policies, concurrency or bypass protection. Upstream BSL1.1 non-production test, no binary/source redistribution or relicensing.
- Public result evidence in bundle: `results.txt`
- Existing harness notice: Public AIGov DVC/Cosign AGPL-3.0 harnesses at 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a and 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

## 19. Apache PyIceberg

- Download: [example-19-pyiceberg.tar.gz](example-19-pyiceberg.tar.gz)
- Distributed archive SHA-256: `d2bce65f583094d90c7ac09d2a299a4bf17dcbb7b509ff955a7c0407138d789d`
- Original reviewed archive SHA-256: `232d3132c87cd5df60aaeae780d8e3fd08726cb1b4970fd64303e03c67228924` (preserved source/test/results; license and README publication wording updated)
- Official pinned 0.12.0: [dependency source](https://github.com/apache/iceberg-python/releases/tag/pyiceberg-0.12.0); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Real PyIceberg SQLite SQL Catalog, exact table UUID/base snapshot ID/row append digest; new catalog client observes data.
- Reported result: One permitted actual append changes snapshot and rows, seven unchanged controls; failed-performer receipt not success.
- Limitations: Sequential fixture only; no concurrency, atomic cross-system commits, catalog-wide enforcement or direct writer isolation.
- Public result evidence in bundle: `results.txt`
- Existing harness notice: Public AIGov DVC AGPL-3.0-only harness at 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a; unchanged. Public AIGov Cosign AGPL-3.0 harness at 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

## 20. Delta Lake delta-rs

- Download: [example-20-delta.tar.gz](example-20-delta.tar.gz)
- Distributed archive SHA-256: `33bbe6feaae09b1eca95d0cf5cd0a0ccbae76eb7208905ef8570de4ea07a083b`
- Original reviewed archive SHA-256: `19d6c6675e86a120b2f8c53957f3dfde159a0a613d3ac7ab1524246a3907486e` (preserved source/test/results; license and README publication wording updated)
- Official pinned deltalake 1.7.0: [dependency source](https://pypi.org/project/deltalake/1.7.0/); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12.16; local PostgreSQL 16.2
- Scope: Native delta-rs append, fresh DeltaTable metadata/version and sorted row readback.
- Reported result: One authorized real append changes Delta version/rows, five negatives unchanged/no receipt.
- Limitations: Sequential local append; no compare-and-swap, object storage, concurrent commits, crash recovery or direct writer defense.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov DVC AGPL-3.0-only harness at 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a; unchanged.

## 21. dbt Core

- Download: [example-21-dbt.tar.gz](example-21-dbt.tar.gz)
- Distributed archive SHA-256: `1351350bd6a00395f5d27fbb7332a41e8cc5c44940b6ea30c855545966830d8f`
- Original reviewed archive SHA-256: `16467c1fb6607ddb0300365566f405bed22e657a02b3c770a9d393a88a475c4b` (preserved source/test/results; license and README publication wording updated)
- Official pinned dbt Core 1.12.8; dbt-duckdb 1.12.0: [dependency source](https://pypi.org/project/dbt-core/1.12.8/); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12.16; local PostgreSQL 16.2
- Scope: Actual dbt build of local DuckDB model and native SQL data test; exact manifest/result invocation IDs and observed rows.
- Reported result: Two native passing builds and one failing build; one exact approved local pointer change; seven unchanged.
- Limitations: Build runs before authorization; no signed provenance attestation, arbitrary DBT SQL authorization, actual release or concurrency.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov DVC AGPL-3.0-only harness at 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a; unchanged.

## 22. Soda Core

- Download: [example-22-soda.tar.gz](example-22-soda.tar.gz)
- Distributed archive SHA-256: `602355f77dc33b797926f53150cce2e06aaa0e8f0d2509cc6be10cd672a24aff`
- Original reviewed archive SHA-256: `fe7a6e5b61242e8e5905a97c97547820129d8342fb352667ce9e7a915836a299` (preserved source/test/results; license and README publication wording updated)
- Official pinned 4.32.0; soda-duckdb 4.32.0; DuckDB 1.5.6: [dependency source](https://github.com/sodadata/soda-core); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12.16; two isolated venvs; local PostgreSQL 16.2
- Scope: Actual Soda CLI YAML contract and local DuckDB table rows; separate dependency venv; exact source/contract YAML and observed data digest bound to Core.
- Reported result: One direct native pass/fail control; seven integrated cases with one approved pointer change/receipt and six unchanged.
- Limitations: Sequential local pointer only. Proprietary connector wheel metadata is recorded; no connector implementation distributed or relicensed. No remote, production, atomicity or cryptographic Soda attestation.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov DVC AGPL-3.0-only harness at 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a; unchanged.

## 23. Pandera

- Download: [example-23-pandera.tar.gz](example-23-pandera.tar.gz)
- Distributed archive SHA-256: `198b703b79ee1e12119734fdf62398bfd45dcd629fd033e72225ebb034454635`
- Original reviewed archive SHA-256: `cc5b19bd13e7f041b17d18f11b2bc3ef81b0c32065d3624b8c66c3218c326bc3` (preserved source/test/results; license and README publication wording updated)
- Official pinned 0.37.1: [dependency source](https://pypi.org/project/pandera/0.37.1/); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12.16; local PostgreSQL 16.2
- Scope: Actual native Pandera DataFrameSchema on local synthetic CSV; hashes of schema/data bound to Core approval.
- Reported result: One approved valid dataset/schema updates pointer, seven negatives independently unchanged.
- Limitations: Local pointer fixture only, not dataset publication, training, schema registry, direct writer isolation or CE.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov DVC AGPL-3.0-only harness at 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a; unchanged.

## 24. DataHub SDK

- Download: [example-24-datahub.tar.gz](example-24-datahub.tar.gz)
- Distributed archive SHA-256: `fffd4e5532360f03533380883590cac1b06ff3880d9fd598e59f56967a4b0e35`
- Original reviewed archive SHA-256: `ecbb2e584224585718d5258311e247fa79c89a01430995e87efc7d4fa60904de` (preserved source/test/results; license and README publication wording updated)
- Official pinned acryl-datahub 1.9.0.7: [dependency source](https://pypi.org/project/acryl-datahub/1.9.0.7/); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12.16; separate SDK venv; local PostgreSQL 16.2
- Scope: Actual SDK MetadataChangeProposalWrapper/UpstreamLineageClass and write_metadata_file; fixture data/evidence digest and exact rendered lineage artifact bound to approval.
- Reported result: One approved local MCP artifact changes/receipt; six controls unchanged/no receipt.
- Limitations: Native local JSON MCP artifact only, not server ingestion, actual remote lineage graph, standardized authorization digest or production/CE integration.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov DVC AGPL-3.0-only harness at 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a; unchanged.

## 25. Marquez

- Download: [example-25-marquez.tar.gz](example-25-marquez.tar.gz)
- Distributed archive SHA-256: `2c69f5466d0c6e4047bb0995bad299c48c2b9f5ce2919803abc70862a53e6982`
- Original reviewed archive SHA-256: `97a6c0a8337aa4fae60fa551a0c9f639910d0e06e99f41e0bd58c664fcb4381c` (preserved source/test/results; license and README publication wording updated)
- Official pinned 0.50.0: [dependency source](https://github.com/MarquezProject/marquez/tree/0.50.0); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Java 21.0.13.1; isolated local PostgreSQL 16.2; Python Core SDK
- Scope: Actual local standalone official Marquez release JAR pinned from official OCI image/layer (not redistributed); committed row and recorded Core receipt distinguished from independently observed OpenLineage run UUID/status/output.
- Reported result: One approved actual SQLite commit + Core receipt + observed Marquez completed run; one committed but lineage unavailable, five negatives no row/no lineage/no receipt.
- Limitations: No atomic cross-system transaction, durable delivery/retry, production, remote deployment, graph authorization, crash recovery or cryptographic Marquez attestation. Lineage outage is not proof of prevention.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov DVC AGPL-3.0-only harness at 722bb0d8f4d89b6d9e1e9802ccf6628b3adc831a; unchanged.

## 26. OpenTelemetry Collector

- Download: [example-26-otel.tar.gz](example-26-otel.tar.gz)
- Distributed archive SHA-256: `6d203fac2ec4a88e628c8577cef769ecb5c3c1788dcdc876109d7273e8129f41`
- Original reviewed archive SHA-256: `78ce2e38bd24463c5e9b31d157ae0869ae2726ed2fc76db68bdc35f668baf431` (preserved source/test/results; license and README publication wording updated)
- Official pinned 0.167.0: [dependency source](https://github.com/open-telemetry/opentelemetry-collector-releases/releases/tag/v0.167.0); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Actual Collector OTLP HTTP JSON pipeline to an independent local sink, client adapter reads only event IDs/type/hash from Core verified export.
- Reported result: Two approved local writes and receipts, including telemetry unavailable after write; two unchanged denied/no-approval cases; 4/2/2 matched exported event references.
- Limitations: Telemetry success is not a commit, and telemetry failure cannot reverse a commit. No native Core OTel output claim, exactly-once export, distributed commit, or production logging guarantee.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov Cosign AGPL-3.0 harness at 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

## 27. Buildkite Agent

- Download: [example-27-buildkite.tar.gz](example-27-buildkite.tar.gz)
- Distributed archive SHA-256: `87468e2b9a65e36af357e1f46b97f99a8c1007d282c1863041a7defb36149972`
- Original reviewed archive SHA-256: `ccdb75c32a6911b818d289427f0a2a9ef12f6d82b852a93514dbd442c003bc0a` (preserved source/test/results; license and README publication wording updated)
- Official pinned 4.23.0: [dependency source](https://github.com/buildkite/agent/releases/tag/v4.23.0); source revision: not recorded (release/package pin)
- Native [Core revision](https://github.com/AIGovDev/aigov-core/tree/296fc39571f77113e5ef5fee9c41a51b729d9056): `296fc39571f77113e5ef5fee9c41a51b729d9056`; Python 3.12; local PostgreSQL 16.2
- Scope: Actual native buildkite-agent pipeline upload --dry-run, restricted local block dependency guard, exact input/parsed output bound to Core.
- Reported result: One local staged normalized pipeline change/receipt; six missing/changed/invalid/unauthorized controls unchanged.
- Limitations: No actual Buildkite upload, live manual block approval, build scheduler, command execution or cloud deployment; restricted parser/fixture only.
- Public result evidence in bundle: `results.json`
- Existing harness notice: Public AIGov Cosign AGPL-3.0 harness at 0ac262136e5042ccfbc920d1bae7dd87fd12bd2c; unchanged.

# Separate combined lifecycle case study

- Download: [example-29-ml-lifecycle.tar.gz](example-29-ml-lifecycle.tar.gz) and [case-study runbook](ML-LIFECYCLE.md)
- Distributed archive SHA-256: `a149cb57469fe583de44b6332fdd93d688bd7472117f04f257e28fb12e7f9753`
- Original reviewed archive SHA-256: `9dc4823e79057ab205e3915878174ae4341779e6710cca2473a01d21bc4059e6`
- Exact tested versions: DVC 3.67.1; GX 1.25.0; scikit-learn 1.10.0; MLflow 3.19.0; skops 0.16.0; KServe 0.21.0
- Scope: New genuinely combined local Git/DVC revision, actual GX validation, sklearn training, MLflow registration, native signed Core execution and actual KServe V1 ASGI inference readback.
- Reported result: Approved release independently observes MLflow alias 1→2 and KServe prediction at x=3 from 3→7, with receipt; six negative scenarios alias/prediction unchanged and no receipt; seven Core ledgers verified.
- Limitations: Two separate service mutations are non-atomic; baseline setup, training and artifact construction before gate. Trusted local fixture provenance, no actual cluster or listening server deployment, no independent model-trust attestation, concurrency/crash/production/CE guarantee.
- Public result evidence in bundle: `results.json`

# Blocked integration — ClearML (not counted as verified)

- Download the standalone negative reproduction and native control: [diagnostic-16-clearml-offline.tar.gz](diagnostic-16-clearml-offline.tar.gz).
- Distributed archive SHA-256: `b8f479c46fd3b536390486292730958304820205c0d5995979a7bb796d4aeb7c`
- Original reviewed archive SHA-256: `cffc9e67562ad8313cf5758cc8651b5a50c5b719f030d8f11b569d4a293be2fd`
- Actual SDK version: 2.4.2; [official package](https://pypi.org/project/clearml/2.4.2/)
- Observation: Documented OutputModel.update_weights fails before copy: AttributeError: 'DummyModel' object has no attribute 'locked'. Three clean reproductions; zero offline output model records/model entries; native Task.upload_artifact control one byte-identical artifact. The same error was observed in a fourth clean SDK-only environment after the three archived reproductions.
- Scope: Actual documented offline OutputModel call and separate local native artifact control. No server registry or Core integration.
- Limitations: Blocked requested integration. Self-hosted server setup requires Docker unavailable to the test environment. No valid Core authorization test occurred. No remote service or actual registry claim.
- Three archived clean native reproductions, plus one later SDK-only clean repeat; zero Core integration tests. No supported successful ClearML registry integration is claimed.
- Already-known [upstream issue #1243](https://github.com/clearml/clearml/issues/1243); [reported reproduction](https://github.com/clearml/clearml/issues/1243#issuecomment-3346902521); [maintainer statement](https://github.com/clearml/clearml/issues/1243#issuecomment-7728433524) dated 15 December 2026 confirms a merged fix intended for the next release. Pinned 2.4.2 predates this; no duplicate issue was filed.
