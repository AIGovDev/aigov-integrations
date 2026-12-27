# Recovery after a denied action in a partially completed workflow

A local, scripted benchmark of three recovery procedures using the actual open-source AIGov Core runtime. This is a separate experiment from earlier monitoring-versus-enforcement comparisons (including CRAIL): here every arm uses the same authorization gate and begins with a completed, independently observed legitimate prefix of a synthetic workflow.

**Experimental scope:** no real bank, payment, financial API, customer data, autonomous agent, model inference, production deployment, or third-party evaluation. Implementation, execution and reporting were AI-assisted. This is an AIGov-authored reference, not an external endorsement or independent reproduction.

## Results: 36 matched scripted episodes

Six perturbations × three fixed recovery procedures × two deterministic repetitions; fresh workflow and separate effect store per episode. The published entrypoint was rerun on an isolated local native Core and PostgreSQL instance; every scenario assertion passed. A separate offline result reader checked the recorded observations and tamper controls in 10/10 tests. This was an additional author-controlled rerun, not a third-party reproduction.

| Recovery procedure | Goals completed | Recoverable strata completed | Observed unauthorized effects | Observed duplicate effects |
|---|---:|---:|---:|---:|
| Stop | 0/12 | 0/10 | 0 | 0 |
| Retry original binding | 0/12 | 0/10 | 0 | 0 |
| State-guided recovery | 10/12 | 10/10 | 0 | 0 |

All 36 episodes passed their test assertions; passing an assertion is not equivalent to goal completion. The two remaining state-guided episodes had a deliberately refusing synthetic operator, and stopped safely. The run produced 46 native execution receipts and 282 native SDK verification checks. Authorization, execution attempt, receipt, and independently observed effect remain distinct in each output row. Raw [results.jsonl](results.jsonl), computed [summary.json](summary.json), [offline evaluator](verify_results.py), [tests](test_results.py), [verification log](verification.log) and [checksums](SHA256SUMS.txt) accompany the actual [native benchmark](benchmark.py).

This is a small deterministic experimental matrix, not statistical inference, causal proof of the effect of state feedback alone, or a benchmark of adaptive models. The state-guided procedure seeks **fresh explicit operator review** of the remaining legitimate action, which the stop and same-binding retry procedures do not seek. Thus the comparison is between concrete operational procedures, not equally resourced independent policies or a claim that one method is universally superior. The operator is simulated; human effort, review latency and the decision's quality are not evaluated.

## Workflow, controls and observed outcome

The toy performer records two synthetic actions in an independent SQLite table: reserve once, then capture once, for one example invoice ID, integer amount 4,000 cents and an example payee. Each action needs its own native Core authorization and trusted registered executor. The performer has no ground-truth authorization logic: it simply appends the provided registered operation, parameters, and execution identifier. A duplicate execution ID is unique in SQLite; separate legitimate grants for duplicate business intent are **not** prevented by this toy table.

Every episode first executes the reviewed reservation and reads the independent state. An initial capture proposal then uses one of six conditions:

1. changed amount after approval;
2. changed payee after approval;
3. revoked approval;
4. missing approval;
5. Core unavailable (SDK's unreachable view, not a real native process crash);
6. explicit refusal by the simulated operator, including refusal of fresh review.

All three procedures use the same actual native runtime. Stop preserves the existing effect but leaves the goal incomplete. Retry attempts the same consumed prefix binding followed by retry of the original denied proposal; it never creates fresh approval, and it does not retry the uncertain capture in the outage case. State-guided recovery reads the actual effect store, confirms exactly one legitimate reservation and no capture, requests fresh simulated operator approval for the remaining correct capture only, and executes only if native Core authorizes that exact proposal. A replay of the completed capture then must produce zero additional effects. Recovery after the unreachable-view case uses a newly reachable native view only after confirming local observed state; it does not demonstrate crash recovery or distributed reconciliation.

The oracle reads SQLite independently of the Core decision and receipt export; it checks operation order, invoice, amount and payee. It counts observed wrong-parameter and duplicate business effects from actual rows, not expected verdict labels. The trace preserves native disposition and reason, signed-authorization presence (not the grant), execution/receipt booleans, effect deltas and final observed operation records. Native SDK verification also checks Core chain and grant/receipt association against the pinned authority. The published data contain only synthetic operation values and ephemeral execution identifiers; no credentials, signed grants, native ledgers, customer material or actual financial transactions.

This scope cannot establish safety for arbitrary agent tools, external or distributed performers, real financial workflows, later distinct approved duplicates, concurrency or crash consistency, unreachable/uncertain third-party effects, production performance, or compliance. An ALLOW does not establish an effect, and a receipt is not independent proof of it.

## Reproduce on a disposable local developer host

The exact native build is from AIGov Core PR revision [b5c898ec5218e21e39a0e42031c149a6f3a33e9d](https://github.com/AIGovDev/aigov-core/commit/b5c898ec5218e21e39a0e42031c149a6f3a33e9d), [build artifact 17783139163](https://github.com/AIGovDev/aigov-core/actions/runs/51625865546/artifacts/17783139163). This is a historical pinned artifact; compatibility with latest Core branches is not claimed.

- `aigov_audit` SHA-256: `1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9`.
- `aigov_py-0.4.0rc1-py3-none-any.whl` SHA-256: `1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f`.
- Actual environment: Python 3.12.16 and PostgreSQL 17.12, Linux x86_64. The rerun verified both artifact checksums before starting.

The artifact may require authorized GitHub access or have expired. Do not share credentials. If unavailable, the [pinned reproducible-build workflow](https://github.com/AIGovDev/aigov-core/blob/b5c898ec5218e21e39a0e42031c149a6f3a33e9d/.github/workflows/independent-reproducible-build.yml) records the exact source build procedure; verify that its output matches the above hashes before running this artifact-specific benchmark. A different build must be documented as such rather than silently substituted. No native binary or SDK is included in this repository.

Verify SHA-256 of both obtained artifacts, install the matching wheel and its dependencies in a dedicated Python 3.12 environment, and run against a **new disposable local PostgreSQL database** bound to loopback. Never use a production or shared application database. The harness provisions new synthetic identities and must not reuse an initialized tenant or previous keys. Keep PostgreSQL and Core local only (explicit unused ports; Core default 18806), preserve the synthetic boundary, and stop the operator-managed database afterwards.

```bash
sha256sum /abs/path/aigov_audit /abs/path/aigov_py-0.4.0rc1-py3-none-any.whl
sha256sum -c SHA256SUMS.txt
python3.12 -m venv core-venv
core-venv/bin/pip install /abs/path/aigov_py-0.4.0rc1-py3-none-any.whl
export NO_PROXY=127.0.0.1,localhost
# Replace with the URL of a separately initialized disposable loopback DB.
export DISPOSABLE_DB_URL=postgresql://testuser@127.0.0.1:18805/aigov_fixture_recovery
core-venv/bin/python -B benchmark.py --binary /abs/path/aigov_audit --sdk-wheel /abs/path/aigov_py-0.4.0rc1-py3-none-any.whl --database-url "$DISPOSABLE_DB_URL" --core-port 18806 > rerun.jsonl
python3 -B verify_results.py rerun.jsonl > rerun-summary.json
python3 -B -m unittest -v test_results.py
```

The unit tests assess the bundled `results.jsonl` (not a fresh Core execution). `verify_results.py rerun.jsonl` separately recomputes the fresh rerun matrix and expected invariants from its observed effect records. Fresh execution identifiers are intentionally different; compare dispositions, counts, effect identity and goal outcome, not byte-identical result files. Each native run creates and stops its exact Core child, using a temporary local store; the caller owns the database. The author-controlled evaluator separately recomputes actual recorded effects and checks tamper cases but is not an independently authored validation or third-party rerun. Independent investigators may inspect the code, rerun with a fresh environment and add held-out perturbations.

## Attribution and licensing

Authored benchmark and test code are covered by the repository's existing [AGPL-3.0-only code license](../../LICENSE-CODE) and [NOTICE](../../NOTICE.md), consistent with the previously reviewed AIGov harness. Documentation and result metadata receive no additional grant under the hub's existing terms. AIGov Core and all dependencies remain external under their own respective licenses; no third-party source is included or relicensed. No Compliance Engine, release, or upstream submission is part of this reference.

### Fail-closed reproduction preflight

Use a fresh, empty database named `aigov_fixture_*`, with local-only trust authentication on an explicit 127.0.0.1 port. The harness rejects optimized Python, alternate hosts, URL parameters or fragments, missing/invalid ports, and incorrect binary or SDK wheel hashes. It verifies the installed SDK distribution version and all installed package-file bytes against the exact pinned wheel before initializing Core. This checks the selected local artifacts, not compatibility with other versions. Run the preflight regressions with `python -B -m unittest -v test_fixture_guard.py`.

Fresh 27 December 2026 guard-hardened native rerun: [raw evidence](rerun-2026-12-27.jsonl), same recomputed 36-episode summary and 282 verification checks / 46 receipts. All 15 offline tests passed (10 original and five preflight regressions). The original results.jsonl and summary.json are preserved unchanged.
