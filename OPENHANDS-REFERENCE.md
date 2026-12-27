# OpenHands SDK reviewed file-change reference

[Download tested source, exact dependency pins, reproduction instructions and results](example-openhands-reviewed-file.tar.gz).

Archive SHA-256: `37ec09918e330e765ec8fb674d713472eda72c92c690e2c6665eddf122ceea20`

This external example uses OpenHands SDK 1.73.1's actual tool definition and a pinned historical native AIGov Core runtime. In a fresh local guard-hardened rerun, **11/11 scenarios passed**, including 12 tool invocations with replay, 11 native dispatches, 56/56 evidence checks and 9/9 offline guard/dispatch regressions. Independent byte readback observed two legitimate synthetic writes across separate fixtures; three receipts include an authorized no-op. Denials, Core unavailability, wrong bearer, replay-second and stale precondition produce no additional effect; stale signed ALLOW has unresolved executor outcome and no receipt. Exact binary, SDK wheel and installed SDK bytes are verified before startup. Earlier local results are retained.

No live model or full OpenHands conversation, customer/production deployment, security guarantee, or upstream endorsement is established. The exact Core commit, historical artifact hashes, prerequisites, source license and limitations are included in the bundle. This is a scoped standalone reference, not yet part of the central compatibility snapshot. Author-provided fixture code remains AGPL-3.0-only; see the bundled LICENSE and root NOTICE.
