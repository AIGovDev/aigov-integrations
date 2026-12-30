# AIGov identity and Kong Gateway reference

This local reference combines an Okta or Keycloak access-token verifier, a
separate reviewer identity, a Kong plugin and the AIGov trusted-execution SDK.
The protected operation changes a synthetic local file. Kong returns the
bridge result and does not forward the operation to an upstream service.

## Evidence and limits

Eight Python unit tests passed using generated RSA keys and a fake Core
adapter. Python source compiled. Docker, Kong, Keycloak, Okta and the native
Core were unavailable in the authoring environment and were not run together.
The Compose and native demo are provided for validation. No upstream
endorsement, hosted integration or production deployment is claimed.

The demo binds a request to an authenticated requester and a separately
configured reviewer subject. The reviewer maps to one configured Core approver.
The trusted host must display the exact action before recording approval.
The demonstration runs all roles in one process and uses a shared local bridge
secret. It is not a production trust boundary. Real deployments need separate
credential holders, a protected review UI, secure transport, durable request
storage, trusted key rotation and reconciliation of uncertain effects. The
example pins one RSA key and does not implement JWKS refresh or token revocation.
Use access tokens issued for this API, not ID tokens. Do not expose the demo
listener or use real customer data.

## Offline checks

```sh
python3 -m pip install -r requirements.txt
python3 -m unittest -v test_bridge
```

## Local integration run

Requires Linux Docker with host networking, a disposable PostgreSQL database,
Python 3.12 and the AIGov Core binary and matching SDK. Build and install Core
from the same reviewed checkout following
[the Core integration guide](https://github.com/AIGovDev/aigov-core/blob/40d103a4a7fa280a3be77798475131060222a07a/examples/agent-reference/INTEGRATION.md).
The Compose images are fetched from their public registries. No paid account
is required for this local path. Image availability and system prerequisites
still apply.

```sh
# In this directory, in a private shell
export AIGOV_BRIDGE_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
python3 render_kong.py
docker compose up -d
# Wait for Keycloak to finish importing the demo realm.
python3 export_demo_key.py > .local/issuer.pem
```

The realm contains local-only test accounts alice (local-demo-only) and
reviewer (local-review-only), with direct grants enabled solely for this demo.
Obtain access tokens from the realm token endpoint and keep them in shell
variables. Use the verified account subject IDs as the two arguments below.
For local setup, the token payload can be inspected to locate the subject,
but the bridge independently verifies the signature, issuer, audience and
expiry. Do not use decoded claims as authentication.

```sh
curl --fail --silent --show-error \
  http://localhost:8080/realms/aigov-demo/protocol/openid-connect/token \
  -d grant_type=password -d client_id=aigov-demo-client \
  -d username=alice -d password=local-demo-only
```

Start the demo with a fresh disposable loopback database and matching Core
binary. The process prints the reference and exact synthetic action for review.

```sh
python3 demo.py --binary /path/to/aigov_audit \
  --database-url 'postgresql://localhost/aigov_gateway_demo' \
  --issuer http://localhost:8080/realms/aigov-demo \
  --audience aigov-gateway --public-key .local/issuer.pem \
  --subject ALICE_SUB --reviewer-subject REVIEWER_SUB
```

In a second private shell with the same bridge key, obtain the reviewer token
using the same token endpoint and reviewer credentials. Set
`REVIEWER_ACCESS_TOKEN` without logging it. Review the action printed by the
host, then run `python3 review_demo.py` and enter the reference. In a third
shell submit the reference through Kong using Alice's access token.

```sh
curl --fail --silent --show-error http://127.0.0.1:8000/execute \
  -H "Authorization: Bearer $ALICE_ACCESS_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"reference":"REFERENCE_FROM_DEMO"}'
```

Check the synthetic effect file printed by the host independently. An
unreviewed or rejected request must not execute. Core enforces the approval
binding and consumption. A missing receipt needs reconciliation, and an
uncertain result must not be blindly retried. Restart the demo for a fresh
request. The demo approval expires after five minutes.

## Okta

Use an authorized Okta test tenant and a configured authorization server
issuing RS256 access tokens for the dedicated gateway audience. Supply its
trusted signing public key, exact issuer and subject IDs to the same demo.
Tenant access and custom authorization server availability depend on the
Okta subscription and configuration. No paid tenant was purchased or tested.
For a real integration maintain a reviewed mapping from issuer and subject
to the appropriate Core approver identity.

## Cleanup

Stop the demo and run `docker compose down`. Remove the local secret-bearing
`.local/kong.yaml` and revoke any test tokens. Use only a disposable database.

## References

- https://developer.konghq.com/custom-plugins/
- https://www.keycloak.org/guides
- https://developer.okta.com/docs/guides/validate-access-tokens/
- https://github.com/AIGovDev/aigov-core/tree/40d103a4a7fa280a3be77798475131060222a07a/examples/integrations/temporal

Authored reference code is offered under AGPL-3.0-only. Dependencies retain
their own terms.
