# Strands Agents: Core-reviewed tool call

[Standalone tested source, result log, dependency pins, license and reproduction instructions](example-strands-reviewed-ticket.tar.gz)

- Archive SHA256: `83e735cbb06cb17d89554a77344a85f487251c977c42381cf3958e0f638c309b`
- Tested version: Strands Agents 1.63.0 direct registered `Agent.tool` invocation, on a pinned historical native AIGov Core runtime. 7/7 scoped scenarios, 8 native tool invocations, 34/34 evidence checks.
- Synthetic local SQLite readback: one legitimate ticket transition; no unauthorized or duplicate transitions in the tested cases. Authorized no-op records a receipt without a state change. Replay retains a historical ALLOW verdict (not a fresh authorization) but does not execute. Fail closed on Core unavailability.
- No model inference, full agent-loop test, external account, production claim, or upstream endorsement. Documentation and implementation AI-assisted; authored code AGPL-3.0-only, dependencies external. No new license terms.

The archive includes exact Core binary and SDK-wheel hashes, workflow head, independently observed outcomes and explicit trust/scope limitations. This is a separate standalone reference, not an update to the existing compatibility snapshot.
