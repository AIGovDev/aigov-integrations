# Agent ecosystem execution-boundary reference pack

**Permission is all you need.**

Eleven separately scoped execution-boundary examples and two SDK-only observability references share the same public AIGov Core native runtime, source pin, and independent synthetic SQLite readback methodology. They supplement the hub's original compatibility catalog without changing that earlier snapshot. These are local developer-operated fixture results, not independent third-party evaluations, official upstream integrations, merged upstream PRs, or endorsement.

| Framework | Exact tested package | Reproduction bundle | Recorded validation |
| --- | --- | --- | --- |
| OpenAI Agents SDK | 0.30.0 | [SDK tools](agent-ref-sdk-tools.tar.gz) | 5/5 actual FunctionTool invocation cases |
| Microsoft Agent Framework | 1.29.0 | [SDK tools](agent-ref-sdk-tools.tar.gz) | 5/5 actual FunctionTool invocation cases |
| Google ADK | 2.17.1 | [SDK tools](agent-ref-sdk-tools.tar.gz) | 5/5 actual FunctionTool.run_async cases |
| LangChain | 1.7.1 | [Lang frameworks](agent-ref-lang-frameworks.tar.gz) | 5/5 actual tool invocation cases |
| LangGraph | 1.3.6 | [Lang frameworks](agent-ref-lang-frameworks.tar.gz) | 5/5 compiled StateGraph/ToolNode cases |
| LlamaIndex Core | 0.14.26 | [Lang frameworks](agent-ref-lang-frameworks.tar.gz) | 5/5 actual FunctionTool cases |
| Pydantic AI Slim | 2.84.0 | [Pydantic + Vercel](agent-ref-pydantic-vercel.tar.gz) | 6/6 real Agent/FunctionToolset cases |
| Vercel AI SDK | 7.1.20 | [Pydantic + Vercel](agent-ref-pydantic-vercel.tar.gz) | 6/6 real generateText/tool cases |
| Promptfoo | 0.128.0 | [Promptfoo](agent-ref-promptfoo.tar.gz) | 4/4 CLI custom provider cases |
| CrewAI | 1.15.54 | [CrewAI + NeMo](agent-ref-crew-nemo.tar.gz) | successful script, independently read effect and 7 evidence checks |
| NVIDIA NeMo Guardrails | 0.25.0 | [CrewAI + NeMo](agent-ref-crew-nemo.tar.gz) | successful script, independently read effect and 7 evidence checks |

46 recorded boundary pytest cases passed across these separate suites, plus two successful script-based experiments with seven evidence checks each; not a single statistical benchmark. The frameworks use synthetic or scripted calls, not adaptive LLMs. Exact per-bundle scope, limitations, commands, dependency versions, and results are in the bundled READMEs. Frameworks that interpret tool invocation success cannot be treated as proving an authorized state change. Authorization, executor receipts and independently observed state are distinct. Core must be within the actual execution path, and the controlled wrapper is not a process security boundary. Do not infer general protection for unwrapped tools, production deployments, confidentiality, or exactly-once execution.

All live tests used native `aigov_audit` from [public Core CI run 51359395517](https://github.com/AIGovDev/aigov-core/actions/runs/51359395517), public source and matching SDK `b4c6991690a652083f5746e98d71a42949ee5ac5`, archive SHA256 `37992e2dc50e152e41b52e3297abaa34a6cea031861fbd891b1bf4dc886e85d9`, binary SHA256 `3cd9f24e9da765b62afad8cd6e54598f3d9a39039fa82cc504d1070987235f7b`. The health-reported revision was unknown; the pin is supported by CI metadata and checksums, not by health attestation. PostgreSQL 17.12 and Python 3.12.16 were used locally. No native binary, credentials, raw environment state or third-party source is included. Each archive contains an internal manifest; verify the repository manifest first. The CrewAI/NeMo and SDK-tool bundles now validate literal loopback database URLs and the historical binary digest before launching native services; those new guard paths were statically tested, not a new native framework rerun. Use a fresh disposable database on every run.

## Separate observability SDK reference

[Langfuse/Phoenix SDK-only telemetry fixture](agent-ref-observers-sdk.tar.gz): actual Langfuse SDK 5.3.0 and arize-phoenix-otel 0.17.4 each passed two tests against the native Core fixture (four tests total). Its dependency copy of the Pydantic fixture is byte-identical to the Pydantic/Vercel pack; the six Pydantic tests are counted only once among the 46 boundary cases. A loopback sink received and decoded OTLP protobuf spans containing bounded status, independent effect count and receipt metadata. Approved action changed SQLite once, denied action changed it zero times. Neither vendor hosted service nor self-hosted backend was exercised; neither observer decides or enforces authorization. This is a separate observability demonstration, not an execution-control integration or an upstream endorsement.

Existing relevant upstream evidence remains separate: [Inspect AI merged gallery-source PR #7555](https://github.com/UKGovernmentBEIS/inspect_ai/pull/7555), [smolagents independent reproduction issue #2117](https://github.com/huggingface/smolagents/issues/2117), [MCP public registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=aigov), [ControlArena issue #1046](https://github.com/UKGovernmentBEIS/control-arena/issues/1046), [AgentDojo issue #285](https://github.com/ethz-spylab/agentdojo/issues/285). No new upstream submission is claimed by this pack. Several upstream projects restrict direct contributions, require maintainer assignment or use independent package distribution. Existing contributions are not duplicated.

Implementation, testing and documentation were AI-assisted. Authored executable examples under AGPL-3.0-only; adapted public AIGov harnesses retain their original terms. No other license grant is made for documentation, metadata or result summaries. Third-party dependencies retain their respective licenses. See [hub notice](NOTICE.md).
