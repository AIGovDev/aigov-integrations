# OpenHands SDK reviewed file-change reference

[Download tested source, exact dependency pins, reproduction instructions and results](example-openhands-reviewed-file.tar.gz).

Archive SHA-256: `2622fb3516f241d6d7ba648be5e2c12c85b8ada7bb185bacfc0d34c13a73e385`

This external example uses OpenHands SDK 1.73.1's actual tool definition and
a pinned historical native AIGov Core runtime. In a fresh local run, **11/11
scenarios passed**, including 12 tool invocations with replay and 56/56 native
SDK evidence checks. Synthetic exact file replacement, denied proposals,
revocation, changed arguments, replay, Core outage and stale precondition
are verified against independently read bytes of the target and unrelated
file. An authorized no-op is distinguished from a new effect; stale
precondition yields an unresolved executor outcome without receipt.

No live model or full OpenHands conversation, customer/production deployment,
security guarantee, or upstream endorsement is established. The exact Core
commit, historical artifact hashes, prerequisites, source license and
limitations are included in the bundle. This is a scoped standalone reference,
not yet part of the central compatibility snapshot. Author-provided fixture
code remains AGPL-3.0-only; see the bundled LICENSE and root NOTICE.
