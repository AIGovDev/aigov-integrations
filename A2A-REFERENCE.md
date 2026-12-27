# A2A proposal authorization reference

[Download the A2A-only reproducibility bundle](example-a2a-proposal-boundary.tar.gz), SHA-256 `02e381fb2e8f82c6115dd687344bf995b12f6759842f49394d1aba907a3b99b7`.

Actual A2A Python SDK 0.3.26 in-process ASGI JSON-RPC endpoint and Agent Card, with a fixed authenticated synthetic caller mapped to a downstream AIGov Core principal. The scoped native Core rerun passed 8/8 cases and 41/41 evidence checks. Both approved and replay fixtures observed one legitimate synthetic SQLite effect; all other fixtures and all control tickets remained unchanged. This is a local reference, not an upstream A2A endorsement or a production/distributed-authority guarantee. No external model inference, OAuth delegation, multi-hop identity authority, or TCP transport was evaluated. See the bundle README and sanitized actual results.

Core source revision: `b5c898ec5218e21e39a0e42031c149a6f3a33e9d`. The original broader private review archive checksum was `43d2585b4a33e5797c40d795adfd5b28c507efabb0587fc6e8c452984217c761`; only the A2A scope is republished here.

Authored executable code: AGPL-3.0-only; external dependencies retain their licenses. No upstream source or executable is vendored. See the [hub notice](NOTICE.md).
