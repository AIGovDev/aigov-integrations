# A2A proposal authorization reference

[Download the A2A-only reproducibility bundle](example-a2a-proposal-boundary.tar.gz), SHA-256 `1106fa5443a0786cf4d88e24bd5bab65e9711af7ccc838116fb376f8307acadd`.

A2A Python SDK 0.3.26 in-process ASGI JSON-RPC endpoint and Agent Card, fixed authenticated synthetic caller mapped to a downstream AIGov Core principal. Native Core rerun: 8/8 cases, 41/41 evidence checks; guards 5/5. Nine HTTP requests, eight proposal evaluations; bad bearer refused before receiver dispatch (NOT_EVALUATED). Revoked signed ALLOW is refused by executor without effect; replay uses cached prior ALLOW (not a fresh Core decision), executor refuses repeated grant. Approved and replay cases each saw one legitimate effect; controls unchanged. No external inference, TCP transport, production/distributed-authority guarantee or upstream endorsement. See bundle README and sanitized actual results.

Core source revision: `b5c898ec5218e21e39a0e42031c149a6f3a33e9d`. Original broader private review SHA-256 `43d2585b4a33e5797c40d795adfd5b28c507efabb0587fc6e8c452984217c761`. Only A2A scope is republished here.

Authored executable code: AGPL-3.0-only; unchanged hub license included. External dependencies retain their licenses, no upstream source or executable vendored. Documentation/results receive no additional license grant. See [NOTICE](NOTICE.md).
