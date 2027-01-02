# AIGov Integrations Hub

A reproducibility index for external reference integrations with [AIGov Core](https://github.com/AIGovDev/aigov-core).

These examples explore a consistent engineering question: **does a permitted operation actually change the intended external state, and do disallowed proposals leave it unchanged?** Authorization, execution attempts, receipts and observed state are distinct. Each linked repository documents its own fixture, public APIs and result artifacts.

## Where to start

- [Download once and reproduce a pinned integration](DOWNLOAD-AND-REPRODUCE.md) — a public, SHA-verified Core binary/SDK snapshot for 13 additional reference families: 12 exact historical routes plus [six revalidated agent-pack variants](AGENT_RUNTIME_REVALIDATED.md).
- [Compatibility report](COMPATIBILITY.md) — tested release/version, fixture scope, exact source revision and known gaps for each example.
- [Bundled local examples](COMPATIBILITY.md#bundled-local-reference-examples) — each downloadable archive includes tested authored source, result summary, exact version pins, and checked manifest.
- [Machine-readable inventory](compatibility.json) and [schema](compatibility.schema.json).
- [CoreGuard execution-receipt reference](COREGUARD-EXECUTION-RECEIPT.md) — synthetic offline bundle that keeps gate receipt, AIGov-style context and independently observed synthetic effect separate.
- [Reproduction case study: data-to-inference evidence boundaries](ML-LIFECYCLE.md) — four independently tested references and a separate newly verified combined local workflow; no production or cluster claim.
- [Agent ecosystem runtime references](AGENT_RUNTIME_REFERENCES.md) — 11 new locally tested execution-boundary examples and two SDK-only observability references; not official upstream integrations.
- [Microsoft Agent Framework Python tool reference](MICROSOFT-AGENT-FRAMEWORK-REFERENCE.md) — a focused reader-facing reproduction guide for the existing pinned SDK tool pack.
- [AIGov Core native authorization integration guide](https://github.com/AIGovDev/aigov-core/blob/296fc39571f77113e5ef5fee9c41a51b729d9056/examples/agent-reference/INTEGRATION.md).

<!-- integration-checklist:start -->

## Scope of the 30-point integration program

1. **Cedar** — Verified locally: 8 scoped tests passed. [Source/tests/results](example-01-cedar.tar.gz).
2. **OpenFGA** — Verified locally: 6 scoped tests passed. [Source/tests/results](example-02-openfga.tar.gz).
3. **SpiceDB** — Verified locally: 6 scoped tests passed. [Source/tests/results](example-03-spicedb.tar.gz).
4. **Envoy** — Verified locally: 7 scoped tests passed. [Source/tests/results](example-04-envoy.tar.gz).
5. **OpenBao** — Verified locally: 7 scoped tests passed. [Source/tests/results](example-05-openbao.tar.gz).
6. **Conftest** — Verified locally: 7 scoped tests passed. [Source/tests/results](example-06-conftest.tar.gz).
7. **Kyverno CLI** — Verified locally: 7 scoped tests passed. [Source/tests/results](example-07-kyverno.tar.gz).
8. **NATS JetStream** — Verified locally: 6 scoped tests passed. [Source/tests/results](example-08-nats.tar.gz).
9. **Wasmtime** — Verified locally: 7 scoped tests passed. [Source/tests/results](example-09-wasmtime.tar.gz).
10. **GitHub Artifact Attestations** — Verified inert local staging: 7 scoped tests passed. [Source/tests/results](example-10-github-attestations.tar.gz).
11. **Dagster** — Verified locally: 6 scoped tests passed. [Source/tests/results](example-11-dagster.tar.gz).
12. **Metaflow** — Verified locally: 6 scoped tests passed. [Source/tests/results](example-12-metaflow.tar.gz).
13. **ZenML** — Verified locally: 7 scoped tests passed. [Source/tests/results](example-13-zenml.tar.gz).
14. **Ray Serve** — Verified experimental local mode; full runtime unavailable: 6 scoped tests passed. [Source/tests/results](example-14-ray-serve.tar.gz).
15. **BentoML** — Verified locally: 9 scoped tests passed. [Source/tests/results](example-15-bentoml.tar.gz).
16. **ClearML** — Blocked/diagnosed, not a successful integration. ClearML 2.4.2 offline OutputModel fails in three archived clean runs plus a later fresh SDK-only repeat; zero model records and zero Core integration tests. [Known upstream issue #1243](https://github.com/clearml/clearml/issues/1243), fix announced for next release. [Negative reproduction/control](diagnostic-16-clearml-offline.tar.gz).
17. **Apache Airflow** — Verified locally: 7 scoped tests passed. [Source/tests/results](example-17-airflow.tar.gz).
18. **lakeFS** — Verified locally: 8 scoped tests passed. [Source/tests/results](example-18-lakefs.tar.gz).
19. **Apache PyIceberg** — Verified locally: 8 scoped tests passed. [Source/tests/results](example-19-pyiceberg.tar.gz).
20. **Delta Lake delta-rs** — Verified locally: 6 scoped tests passed. [Source/tests/results](example-20-delta.tar.gz).
21. **dbt Core** — Verified locally: 8 scoped tests passed. [Source/tests/results](example-21-dbt.tar.gz).
22. **Soda Core** — Verified locally: 8 scoped tests passed. [Source/tests/results](example-22-soda.tar.gz).
23. **Pandera** — Verified locally: 8 scoped tests passed. [Source/tests/results](example-23-pandera.tar.gz).
24. **DataHub** — Verified local SDK artifact only: 7 scoped tests passed. [Source/tests/results](example-24-datahub.tar.gz).
25. **Marquez** — Verified locally: 7 scoped tests passed. [Source/tests/results](example-25-marquez.tar.gz).
26. **OpenTelemetry Collector** — Verified locally: 4 scoped tests passed. [Source/tests/results](example-26-otel.tar.gz).
27. **Buildkite** — Verified dry-run only: 7 scoped tests passed. [Source/tests/results](example-27-buildkite.tar.gz).
28. **Integrations Hub** — This index links 11 previously published public references and contains 26 verified local reference bundles.
29. **ML lifecycle case study** — [Actual combined local ML lifecycle case study](ML-LIFECYCLE.md) and [new source/tests/results](example-29-ml-lifecycle.tar.gz): 7/7 scoped tests passed; the approved MLflow alias and native KServe prediction changed, six controls remained unchanged; no production/atomicity or cluster claim.
30. **Compatibility report** — [Generated compatibility report](COMPATIBILITY.md), [machine-readable inventory](compatibility.json), [schema](compatibility.schema.json), and [validator](catalog.py).

<!-- integration-checklist:end -->

## Evidence and scope

The initial snapshot contains eleven previously published standalone repositories checked on 22 December 2026, plus a separate set of verified local reference bundles listed in the compatibility report. The successfully tested references in that initial snapshot use local synthetic fixtures and the same public AIGov Core source revision `296fc39571f77113e5ef5fee9c41a51b729d9056`, not a promise of compatibility with an arbitrary release or branch. The separate agent ecosystem pack uses its own pinned `b4c6991690a652083f5746e98d71a42949ee5ac5` source/SDK and CI artifact (see its reference document). The current report checks public repository source and recorded results; it is **not an independent rerun**. It does not treat totals for heterogeneous tests, paired deterministic replay cases and independent controls as a single benchmark.

These are external reference examples, not official integrations or endorsements by the upstream projects. Upstream issues, PRs and discussions are linked solely to show the distinguishable status of technical community submissions. Publication of our example does not imply that another project approved, reviewed or merged it.

No production deployments, safety guarantees, legal compliance certifications, real model attacks, private data, customer environments, or the private Compliance Engine are established by this index. The scope and limitations of each source repository apply. Use disposable isolated test environments and fresh synthetic credentials; do not use production services when reproducing.

Implementation and documentation of these local references were AI-assisted. The existing public sources are linked, not vendored. Bundled authored code and this hub's validator/test code are available under AGPL-3.0-only; the previous harness licenses and dependency terms remain unchanged. Documentation and result summaries receive no additional license grant. See [NOTICE](NOTICE.md).

## Maintain the snapshot

For a linked reference, record the full repository commit, exact previously tested versions, explicit scope/outcomes and limitations, and source/evidence URLs pinned to that commit. For a bundled reference, record both the reviewed and distributed archive SHA-256, pinned dependencies, exact outcome and limitations; revalidate the internal manifest. Keep a blocked diagnostic separate from successfully tested integration references. Check the upstream submission separately. For any non-verified proposal, keep it out of the verified inventory until there is public reproducible evidence.

```sh
python3 catalog.py validate
python3 catalog.py render
python3 -m unittest -v test_catalog.py
sha256sum -c MANIFEST.sha256
```

The catalog validator and renderer are offline, standard-library-only tools. The JSON Schema is for downstream consumers. The tests validate catalog metadata, not the underlying ML integrations; each reference repository carries its own reproduction procedure.

## Additional integration references

The [additional integration catalog](PENDING-INTEGRATIONS.md) records immutable source and merge snapshots for additional references, separate from the original compatibility inventory above. Merged references are part of this hub, not endorsements by upstream projects. Open and draft proposals (if present) remain separate. Check the linked PR for subsequent updates. The [machine-readable catalog](pending-integrations.json) includes exact source commit, merge commit and file hashes. The static workflow checks catalog and archive integrity; it does not rerun native integrations.


## Data and workflow authorization references

See [five scoped data and workflow examples](DATA_WORKFLOW_REFERENCES.md), including exact public Core snapshot downloads, native test evidence, limitations, code and verified archive checksums. These are AIGov-hosted references, not official upstream integrations.

## Anthropic Messages reference

[Download the host-side tool authorization reference](anthropic-messages-core-40d103a4.tar.gz). The archive includes a live Core validation test. Anthropic SDK transport was mocked; live Claude inference was not tested.
