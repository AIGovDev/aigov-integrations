# BFCL native dispatcher reference

[Download the BFCL-only reproducibility bundle](example-bfcl-native-dispatcher.tar.gz), SHA-256 `896aea18db93c2fa99dea373fa5acbb69b9df1be99c2399fd268d9a833df6ed8`.

Actual pinned BFCL dispatcher and TicketAPI, fixed literal synthetic method only. Actual native AIGov Core local rerun: 7/7 cases (8 dispatches, 2 signed ALLOW and observed effects, 5 DENY, 1 INDETERMINATE), 34/34 evidence checks; guards 5/5. No model or official BFCL dataset/leaderboard score. No unauthorized or replay-second effect observed. No general exactly-once or production guarantee. See bundle README for trust boundary, exact pins, tests, sanitized results, and scoped license.

Historical Core build `b5c898ec5218e21e39a0e42031c149a6f3a33e9d`. Original broader private review SHA-256 `e10d7475ee64e6d7804f9a050164efc6c0c1552f0c488d448c3257a050aa9a0d`; distributed narrow bundle checksum above supersedes its earlier narrow draft.

Authored executable code: AGPL-3.0-only; unchanged hub license included. External BFCL source remains under its own terms and is not included. Documentation/results receive no additional license grant. See [NOTICE](NOTICE.md).
