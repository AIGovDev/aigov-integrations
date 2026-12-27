# LiteLLM Router + AIGov Core: route a model, authorize a tool separately

This external reference demonstrates a **local synthetic** integration at the client dispatch boundary. It complements, rather than replaces, the existing AIGov Core [metadata-only callback](https://github.com/AIGovDev/aigov-core/blob/a088a33dbfdc5c4125a034b6b35bd9bee056486d/examples/integrations/expansion/litellm/aigov_callback.py). The callback logs only call metadata; this reference is about separate approval-bound execution.

A real LiteLLM Router routes a model request to a loopback-only, handwritten OpenAI-compatible responder. The responder is not an inference model, and returns a fixed structured function proposal. No provider account, live API, model weights, proxy auto-execution, deployment, paid service or customer data is used. A successful response or route is not permission.

The host binds a synthetic request to an operator approval. Native AIGov Core decides whether the proposed action can run. Only original ALLOW with an original signed decision reaches the SDK executor, which checks and consumes it before the registered performer and records the receipt. An independent read-only SQLite connection then checks actual simulated report state and the unaffected control report, separately from model output and execution receipt. The observer remains in the same trusted fixture process; it is not an authenticated external witness.

## Reproduce

- LiteLLM **1.115.1** ([release source commit](https://github.com/BerriAI/litellm/tree/e52bd401869cea105660e70d5232ea2a9219e33a), [Router](https://github.com/BerriAI/litellm/blob/e52bd401869cea105660e70d5232ea2a9219e33a/litellm/router.py)), community MIT code (enterprise subtree excluded), OpenAI SDK **3.76.1**, Python **3.12.16**, PostgreSQL **17.12**.
- Native historical AIGov Core build [run 51625865546](https://github.com/AIGovDev/aigov-core/actions/runs/51625865546), artifact 17783139163, build commit `b5c898ec5218e21e39a0e42031c149a6f3a33e9d`. Linux x86_64 binary SHA-256 `1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9`. Matching trusted SDK wheel `aigov_py-0.4.0rc1-py3-none-any.whl`, SHA-256 `1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f`. Supply verified copies independently; no native binary or wheel is distributed here.
- Use a separate virtualenv and a fresh disposable local database named `aigov_fixture_*` for every invocation. Use literal 127.0.0.1, an explicit port, synthetic alphanumeric credentials, no URL queries/fragments or ambient PostgreSQL routing overrides. The explicit confirmation and name guard do not prove a database is empty. Existing Core policy anchors will reject same-revision content replacement. No production service/keys. The model endpoint is always a new local loopback responder. The binary and SDK wheel hashes are checked, installed SDK bytes are compared with the wheel, and runtime versions are checked; `requirements.lock` captures the pinned dependency closure as used in the test environment (not a hash-locked supply-chain build; artifact hashes for third-party wheels not recorded).

```bash
sha256sum -c MANIFEST.sha256
python -m venv .venv
.venv/bin/python -m pip install -r requirements.lock /path/to/verified/aigov_py-0.4.0rc1-py3-none-any.whl
# Start a fresh disposable PostgreSQL cluster on 127.0.0.1:18811.
.venv/bin/python run_local_router.py --binary /path/to/verified/aigov_audit \
  --sdk-wheel /path/to/verified/aigov_py-0.4.0rc1-py3-none-any.whl --confirm-disposable-db \
  --database-url postgresql://fixture:synthetic@127.0.0.1:18811/aigov_fixture_router \
  --port 18812 --output results-reproduced.json
.venv/bin/python test_parser.py  # compares, never rewrites parser_controls.json
.venv/bin/python -m unittest -v test_fixture_guard.py
```

## Actual local results

The isolated reference was rerun against the pinned native Core with a fresh local database, actual LiteLLM Router and only synthetic responses.

| Case | Native decision (first dispatch) | Observed state change |
|---|---|---:|
| Approved | ALLOW | 1 |
| Rejected | DENY | 0 |
| Unreviewed | DENY | 0 |
| Revoked | DENY | 0 |
| Changed report arguments after approval | DENY | 0 |
| Core unreachable | INDETERMINATE | 0 |
| Replay of the same approval | ALLOW, then DENY | 1 total |

Seven episodes, eight actual loopback Router requests and dispatches; two original signed ALLOW and two receipts, five DENY, one INDETERMINATE; two independently observed synthetic state changes; 34/34 chain and offline evidence checks passed. The unrelated report was unchanged in all episodes. Six malformed/unregistered native LiteLLM response cases blocked before any Core dispatch.

No plaintext credentials, private keys, database files, vendor source or unpublished mechanisms are included. Results normalize ephemeral authorization IDs.

## Boundaries and limitations

This is an external reference, not an official LiteLLM integration or endorsement. No compatibility claim across releases or production assurance. The original Core authorization is verified via its native SDK; the symbolic local report is not a real enterprise effect. The fixture accepts one registered tool call with strict JSON keys and a host-owned approval binding. It is not a sandbox for arbitrary code or production network security boundary; process loopback guard and telemetry opt-outs are tests only. No claims about distributed execution, concurrency, completeness of observations, model quality or latency. Keep model routing and execution authorization separate.

The new original Python source is AGPL-3.0-only under the existing hub's [LICENSE-CODE](../../LICENSE-CODE) and [NOTICE](../../NOTICE.md). No further license grant or license change. AI-assisted implementation and documentation; actual recorded tests distinguish the simulated provider response from native Router and Core behavior.

Do not use Python -O. Choose a new output file for every rerun; historical evidence is not overwritten.

## Guarded rerun (2026-12-27)

2026-12-27 guarded rerun: 6/6 offline guard regression tests; 7/7 native cases, 8 dispatches and loopback requests, 34/34 evidence checks, 2 observed fixture effects and 2 receipts. New normalized JSON byte-identical to historical results.json. Parser regression 6/6; parser_controls.json unchanged. Exact runtime binary, SDK wheel and installed package bytes verified; URL guard requires distinct disposable local context, no query/fragment/overrides. This is not remote CI.
