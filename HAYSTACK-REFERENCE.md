# Haystack + AIGov Core local reference

[Download the reproducible source, tests, results and pins](example-haystack-core.tar.gz)
(SHA-256 `3928981e104027f3582515537e9c6446865685a7a902ae904aad166e80d5894d`).

Actual Haystack Agent.run (haystack-ai 3.6.0) with a registered Tool and
scripted ChatGenerator uses a narrow host-owned authorization bridge backed
by native AIGov Core and trusted SDK (historical source b5c898ec5218e21e39a0e42031c149a6f3a33e9d).
Focused local run: 9/9 scenarios, 10 framework invocations, 45/45 Core evidence
checks, two observed synthetic queue transitions across separate fixtures,
and three receipts (including an authorized no-op). Negative and replay
controls produced no unauthorized or duplicate effects. No live model or paid
API. No production guarantee, upstream endorsement, CLA submission, or
licensing change. See the archived README for precise scope and reproduction.

Guard-hardened native rerun and offline regressions: 9/9 native cases and 9/9 offline checks. The exact Core binary, SDK wheel, installed SDK bytes and strict disposable loopback DB guard are enforced before startup; precise verdicts, receipts and observed effects are independently asserted. Earlier local results remain in the archive.
