# Agent reference pack: revalidated against Core b5c898ec

**Permission is all you need.**

This additive migration of [hub PR #1](https://github.com/AIGovDev/aigov-integrations/pull/1) resolves its unavailable historical runtime artifact without rewriting the old evidence. All six new archives were actually rerun with the [public Core research snapshot](https://github.com/AIGovDev/aigov-integrations/releases/tag/core-repro-b5c898ec), matching wheel and a fresh disposable loopback PostgreSQL 17.12 fixture. This is not a new official Core version or arbitrary/latest-staging compatibility.

Start with [the common download guide](DOWNLOAD-AND-REPRODUCE.md), then extract the relevant new archive to its own disposable directory. Check the hub and archive manifests and follow the individual README. Each tested runtime uses the exact binary/SDK hashes and version checks. Never point reference tools at production systems.

## Fresh results — 27 December 2026

| Scope | New exact-snapshot archive | Actual validation | SHA-256 |
| --- | --- | --- | --- |
| OpenAI Agents SDK 0.30.0, Microsoft Agent Framework 1.29.0, Google ADK 2.17.1 | [SDK tools](agent-ref-sdk-tools-b5c898ec.tar.gz) | 15/15 framework boundary scenarios, 12/12 guard regressions | `2f8dfec5087d6aca5a0f45bde956dd7d1dde9e61299c8e8b1fbc008467ab14a6` |
| LangChain 1.7.1, LangGraph 1.3.6, LlamaIndex Core 0.14.26 | [Lang frameworks](agent-ref-lang-frameworks-b5c898ec.tar.gz) | 12 reachable native-Core cases and 3 unavailable/invalid framework cases; 6/6 guard regressions | `379c467fc67a557a094321c6b4acf943e7929935073523d7b7123c3d0d39efad` |
| Pydantic AI Slim 2.84.0, Vercel AI SDK 7.1.20 | [Pydantic + Vercel](agent-ref-pydantic-vercel-b5c898ec.tar.gz) | 6/6 Pydantic cases and 6/6 Vercel cases; 5/5 shared artifact/SDK guards | `5a49165fbc8a1422a73a6b068228a749b56c4957205bdd4567e4ad1e689daf7d` |
| Promptfoo 0.128.0 | [Promptfoo](agent-ref-promptfoo-b5c898ec.tar.gz) | 4/4 CLI cases, 3/3 artifact guards; additionally 5/5 supplementary native Inspect evaluation cases | `8569b68b86292e6f677a92951d901c5824ca89240e917814f4191e6b4d2c34ec` |
| CrewAI 1.15.54, NVIDIA NeMo Guardrails 0.25.0 | [CrewAI + NeMo](agent-ref-crew-nemo-b5c898ec.tar.gz) | Both actual framework scripts passed; 14/14 named evidence checks across the two executions; 10/10 input guards | `dc4e920fc7a30e0ef4d2cb53e9b9cd1103278123d8fa257ebd78cc6749701544` |
| Langfuse SDK 5.3.0, Phoenix OTLP SDK 0.17.4 | [Observability SDKs](agent-ref-observers-sdk-b5c898ec.tar.gz) | 2/2 Langfuse and 2/2 Phoenix local telemetry cases; shared Pydantic helper is identical and not counted again | `c1838d429d162f229cfa3016dd2b34245d239c1cd6a3032bea0f4cc2ea69963a` |

The results are 46 separately scoped scripted framework cases, two actual framework scripts, four local observability cases, five supplementary Inspect cases and 36 guard regressions. These disjoint groups are **not a single statistical benchmark**. Core authorization vs. performer effect and receipt are separate; an unreachable endpoint is not reported as a successful native ledger verification. No adaptive live inference, hosted observability backend, full framework suite, production deployment, certification, or upstream endorsement is established.

All six archives independently passed the reviewed hub archive checker (104 internal SHA-256 manifest entries across the six archives, license present in each). The paired Pydantic fixture is byte-identical across its two archives and its six test cases are counted once. No original archive bytes, catalog pins or historical results were changed.

## What was repaired

- Replaced unavailable artifact acquisition with the verified public snapshot; pinned source/build, binary SHA-256 and exact SDK wheel SHA-256. Added SDK installed-file integrity and explicit failure guards rather than silently accepting a different Core build.
- Preserved framework versions and actual boundary assertions. Fresh local PostgreSQL and separate synthetic identities were used; no existing/prod DB or real model keys.
- Isolated CrewAI and Inspect's HOME/XDG directories to resolve environment setup failures without weakening the native authorization path. The earlier failed setup runs are not counted as successful tests.
- Preserved original historical references in [the original pack](AGENT_RUNTIME_REFERENCES.md). The new evidence logs and results inside the new archives are distinct from historical results.

To verify the archive links and checksums without executing them, run `python3 -B -m unittest -v test_revalidated_agent_pack.py` from the hub root. The static check does not itself rerun the native frameworks. The reviewed integration integrity checker also verifies the root manifest and the archive manifests.
