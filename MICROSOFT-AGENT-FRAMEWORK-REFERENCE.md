# Microsoft Agent Framework (Python) — local tool authorization reference

A community-maintained AIGov reference for the Microsoft Agent Framework Python SDK. It demonstrates a registered `@tool` / `FunctionTool.invoke` call with a native, local AIGov Core authorization service and an independent SQLite readback of a fictitious invoice record. This is a scoped, historical reference integration, not middleware intercepting all tool calls, production support, or Microsoft endorsement.

## Reproduce the pinned reference

- [Public source, fixture, pinned dependencies, and test log](agent-ref-sdk-tools-b5c898ec.tar.gz)
- Archive SHA-256: `2f8dfec5087d6aca5a0f45bde956dd7d1dde9e61299c8e8b1fbc008467ab14a6`
- [Exact Core research snapshot and download instructions](DOWNLOAD-AND-REPRODUCE.md)
- [Recorded validation and restrictions](AGENT_RUNTIME_REVALIDATED.md)
- SDK: `agent-framework-core==1.29.0`
- Runtime source: `b5c898ec5218e21e39a0e42031c149a6f3a33e9d`

Download the referenced archive, verify the external checksum and the internal manifest, then follow its README using disposable Linux x86_64, Python 3.12 and PostgreSQL 17 resources. No inference API, hosted service or real invoice is required. The archived reproducibility script runs the full three-SDK fixture pack; the five Microsoft cases are identified in `results-b5c898ec.txt`.

## Recorded outcomes

On 27 December 2026 the full fixture pack reported 27/27 tests passing, including all five Microsoft-specific invocations. The two authorized fixture cases each recorded one initial synthetic state change, the repeated invocation did not produce another change, and the other controls produced no observed state changes. Authorization decisions, receipts and the observer readback are distinct.

On 2 January 2027 the downloaded archive matched its published SHA-256, all ten internal manifest entries matched, and all five Microsoft-specific PASS lines were present in the archived log. The native tests were not rerun on this date.

## Scope and support

The fixture explicitly wraps only its registered tool. It does not claim general containment, support for an arbitrary current SDK version, production availability, or independent external replication. Use only disposable local synthetic data. Report questions or issues to the [AIGov Integrations repository](https://github.com/AIGovDev/aigov-integrations/issues/new/choose). The AIGov reference code is AGPL-3.0-only; Agent Framework retains its own license.
