"""Disposable Linux-only Keycloak/Kong/native Core smoke test; synthetic fixtures only."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import secrets
import shutil
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import urlencode
from urllib.request import Request as HTTPRequest, ProxyHandler, build_opener
from uuid import uuid4

import jwt
from cryptography.hazmat.primitives import serialization
from bridge import Bridge, Provider, Request, serve

PIN = "40d103a4a7fa280a3be77798475131060222a07a"
ISSUER = "http://127.0.0.1:8080/realms/aigov-demo"
AUDIENCE = "aigov-gateway"
PORTS = (8000, 8080, 18591, 18592, 18765)
HERE = Path(__file__).resolve().parent


def capture(args, **kwargs):
    return subprocess.check_output(args, text=True, timeout=30, **kwargs).strip()


def require(condition, label):
    if not condition:
        raise RuntimeError(label)
    print("PASS:", label, flush=True)


def ready(probe, label, timeout=120):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        try:
            if probe():
                return
        except (OSError, ValueError):
            pass
        time.sleep(1)
    raise RuntimeError(label + " readiness timeout")


def json_fetch(url, data=None):
    req = HTTPRequest(url, data=data,
                      headers={"Content-Type": "application/x-www-form-urlencoded"} if data else {})
    with build_opener(ProxyHandler({})).open(req, timeout=5) as response:
        return json.load(response)


def local_post(port, path, token, body, secret=None):
    headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
    if secret is not None:
        headers["X-AIGov-Bridge-Key"] = secret
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        conn.request("POST", path, json.dumps(body), headers)
        response = conn.getresponse()
        return response.status, json.loads(response.read())
    finally:
        conn.close()


def run(core_checkout):
    import aigov_py
    from aigov_py.trusted import (
        ExecutionStore, Integration, IntegrationConfig, Tool, migrate, start_core, stop_core,
    )

    require(sys.platform.startswith("linux"), "Linux host")
    require(not any(k.startswith("AIGOV_") for k in os.environ),
            "dedicated test environment without inherited AIGov configuration")
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"
    require(not (os.environ.get("DOCKER_HOST") or os.environ.get("DOCKER_CONTEXT")),
            "no remote Docker/context override")
    context = capture(["docker", "context", "show"])
    endpoint = json.loads(capture(["docker", "context", "inspect", context]))[0]["Endpoints"]["docker"]["Host"]
    require(endpoint.startswith("unix://"), "local Unix Docker socket")
    subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"], check=True, timeout=30)
    subprocess.run(["docker", "compose", "version"], check=True, timeout=30)
    require(capture(["git", "-C", str(core_checkout), "rev-parse", "HEAD"]) == PIN,
            "exact reviewed Core source pin")
    require(subprocess.run(["git", "-C", str(core_checkout), "diff", "--quiet", "HEAD",
                            "--", "python", "rust"]).returncode == 0,
            "Core/SDK tracked source unchanged")
    require(Path(aigov_py.__file__).resolve().is_relative_to(core_checkout / "python"),
            "matching editable SDK from the pinned checkout")
    binary = core_checkout / "rust/target/release/aigov_audit"
    require(binary.is_file() and os.access(binary, os.X_OK), "local release Core binary")
    print("Core revision:", PIN, "binary SHA-256:", hashlib.sha256(binary.read_bytes()).hexdigest())
    for port in PORTS:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", port))

    with tempfile.TemporaryDirectory(prefix="identity-gateway-e2e-") as directory:
        root = Path(directory)
        require(stat.S_IMODE(root.stat().st_mode) == 0o700, "private disposable directory")
        demo = root / "demo"
        demo.mkdir(mode=0o700)
        for name in ("compose.yaml", "realm.json", "render_kong.py", "handler.lua", "schema.lua"):
            shutil.copyfile(HERE / name, demo / name)
        secret, db_password = secrets.token_hex(32), secrets.token_hex(24)
        env = dict(os.environ, AIGOV_BRIDGE_KEY=secret, AIGOV_E2E_DB_PASSWORD=db_password)
        subprocess.run([sys.executable, "render_kong.py"], cwd=demo, env=env, check=True, timeout=30)
        require(stat.S_IMODE((demo / ".local").stat().st_mode) == 0o700,
                "private local Kong configuration directory")
        # Host-only parents remain 0700; only the read-only bind-mounted test
        # configuration is readable by Kong's container UID.
        (demo / ".local/kong.yaml").chmod(0o444)
        (demo / "compose.pg.yaml").write_text(
            "services:\n  kong:\n    environment:\n      KONG_ADMIN_GUI_LISTEN: 'off'\n      KONG_STATUS_LISTEN: 'off'\n      KONG_STREAM_LISTEN: 'off'\n  postgres:\n    image: postgres:18-alpine\n"
            "    environment:\n      POSTGRES_DB: gateway_test\n"
            "      POSTGRES_USER: aigov\n"
            '      POSTGRES_PASSWORD: "${AIGOV_E2E_DB_PASSWORD:?missing disposable password}"\n'
            '    ports: ["127.0.0.1:18592:5432"]\n'
            '    healthcheck:\n      test: ["CMD", "pg_isready", "-U", "aigov", "-d", "gateway_test"]\n'
            "      interval: 2s\n      timeout: 5s\n      retries: 45\n",
            encoding="utf-8",
        )
        project = "aigov-idgw-" + secrets.token_hex(5)
        compose = ["docker", "compose", "--project-name", project,
                   "-f", "compose.yaml", "-f", "compose.pg.yaml"]
        state_dir, running, prefix = root / "core", None, None
        try:
            subprocess.run(compose + ["config", "--quiet"], cwd=demo, env=env,
                           check=True, timeout=30)
            subprocess.run(compose + ["up", "-d", "--wait", "--wait-timeout", "180"],
                           cwd=demo, env=env, check=True, timeout=300)
            kong = capture(compose + ["exec", "-T", "kong", "kong", "version"], cwd=demo, env=env)
            require(kong.splitlines()[-1].split()[-1] == "3.9.1", "actual pinned Kong 3.9.1 container")
            require(capture(compose + ["port", "keycloak", "8080"], cwd=demo, env=env)
                    == "127.0.0.1:8080", "Keycloak loopback publishing")
            require(capture(compose + ["port", "postgres", "5432"], cwd=demo, env=env)
                    == "127.0.0.1:18592", "PostgreSQL loopback publishing")
            discovery = ISSUER + "/.well-known/openid-configuration"
            ready(lambda: json_fetch(discovery)["issuer"] == ISSUER, "Keycloak")
            keys = json_fetch(ISSUER + "/protocol/openid-connect/certs")["keys"]
            candidates = [k for k in keys if k.get("use") == "sig" and k.get("alg") == "RS256"]
            require(len(candidates) == 1, "unique trusted local Keycloak RS256 signing key")
            public = jwt.PyJWK.from_dict(candidates[0]).key.public_bytes(
                serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
            ).decode()
            users = {u["username"]: u for u in json.loads((demo / "realm.json").read_text())["users"]}

            def token(name):
                form = urlencode({"grant_type": "password", "client_id": "aigov-demo-client",
                                  "username": name, "password": users[name]["credentials"][0]["value"]}).encode()
                value = json_fetch(ISSUER + "/protocol/openid-connect/token", form)["access_token"]
                claims = jwt.decode(value, public, algorithms=["RS256"], issuer=ISSUER,
                                    audience=AUDIENCE, options={"require": ["iss", "aud", "exp", "sub"]})
                return value, claims["sub"]

            alice, alice_sub = token("alice")
            reviewer, reviewer_sub = token("reviewer")
            require(alice_sub != reviewer_sub, "two distinct independently verified Keycloak subjects")
            config = IntegrationConfig(
                tenant="gateway-e2e", policy_id="gateway-e2e",
                tools=(Tool("update_ticket", "ticket:write", "write", resource_key="ticket_id"),),
                approvers={"lead": "lead@example.test"}, agent_identity="agent:gateway-e2e",
                executor_identity="executor:gateway-e2e", approval_max_age_seconds=8, auth_ttl_seconds=60,
            )
            running, prefix = start_core(
                config, state_dir, port=18591, mode="binary", binary=binary,
                database_url=f"postgresql://aigov:{db_password}@127.0.0.1:18592/gateway_test",
            )
            work = root / "executor"
            work.mkdir()
            migrate(work / "executor.sqlite", backup_dir=None)
            effects = root / "effects.jsonl"

            def perform(tool, args, execution_id):
                with effects.open("a", encoding="utf-8") as file:
                    file.write(json.dumps({"tool": tool, "arguments": args, "execution_id": execution_id}) + "\n")
                    file.flush()
                    os.fsync(file.fileno())
                return {"success": True, "data": {"synthetic": True}}

            integration = Integration(config, running.core_url,
                                      json.loads(running.state_file.read_text()), work, perform)
            authorizations = []

            class ObservedIntegration:
                def __getattr__(self, name):
                    return getattr(integration, name)

                def call(self, *args, **kwargs):
                    decision = integration.call(*args, **kwargs)
                    if decision.authorization:
                        authorizations.append(decision.authorization)
                    return decision

            refs = {label: Request(alice_sub, "update_ticket", {"ticket_id": label, "status": "closed"},
                                   uuid4().hex, reviewer_subject=reviewer_sub)
                    for label in ("approved", "rejected", "expired", "untouched", "different-subject")}
            bridge = Bridge(Provider(ISSUER, AUDIENCE, public), refs, ObservedIntegration())
            threading.Thread(target=serve, args=(bridge, secret), daemon=True).start()

            def bridge_ready():
                with socket.create_connection(("127.0.0.1", 18765), timeout=1):
                    return True

            ready(bridge_ready, "protected local bridge")

            def state():
                return [json.loads(line)["arguments"] for line in effects.read_text().splitlines()] if effects.exists() else []

            def review(label, approve):
                status, result = local_post(18765, "/review", reviewer,
                                            {"reference": label, "approve": approve}, secret)
                require(status == 200 and result == {"review_recorded": True, "approved": approve},
                        "review recorded")

            def execute(label, access_token=alice):
                # The requester always goes through Kong; only the review call reaches the protected bridge directly.
                return local_post(8000, "/execute", access_token, {"reference": label})

            expected = [{"ticket_id": "approved", "status": "closed"}]
            require(execute("untouched")[0] == 403 and not state(), "unreviewed request refused")
            review("approved", True)
            require(execute("approved") == (200, {"executed": True, "receipt_recorded": True})
                    and state() == expected, "approved request through Kong causes one independently observed effect")
            require(execute("approved")[0] == 403 and state() == expected, "repeat request adds no effect")
            review("rejected", False)
            require(execute("rejected")[0] == 403 and state() == expected, "rejected request adds no effect")
            review("different-subject", True)
            require(execute("different-subject", reviewer)[0] == 403 and state() == expected,
                    "distinct review identity cannot execute requester-bound action")
            review("expired", True)
            time.sleep(9)
            require(execute("expired")[0] == 403 and state() == expected, "expired approval adds no effect")
            exported = integration.export()
            receipts = [e for e in exported["evidence_events"] if e["event_type"] == "execution_receipt"]
            rows = ExecutionStore(work / "executor.sqlite").all_rows()
            require(len(receipts) == len(rows) == len(state()) == 1
                    and rows[0]["state"] == "succeeded" and rows[0]["receipt_state"] == "recorded",
                    "one durable executor result and one persisted Core receipt")
            checks = integration.verify(authorizations)
            require(len(checks) == 7 and all(check["ok"] for check in checks),
                    "all seven native evidence checks passed")
        finally:
            try:
                if running is not None:
                    try:
                        stop_core(state_dir, prefix)
                    finally:
                        # Reap only the Core child created by this invocation.
                        pid = running.details["pid"]
                        try:
                            waited, _ = os.waitpid(pid, os.WNOHANG)
                            if waited == 0:
                                os.kill(pid, signal.SIGTERM)
                                until = time.monotonic() + 10
                                while time.monotonic() < until:
                                    waited, _ = os.waitpid(pid, os.WNOHANG)
                                    if waited:
                                        break
                                    time.sleep(0.1)
                                if waited == 0:
                                    os.kill(pid, signal.SIGKILL)
                                    os.waitpid(pid, 0)
                        except (ChildProcessError, ProcessLookupError):
                            pass
            finally:
                subprocess.run(compose + ["down", "--volumes", "--remove-orphans"], cwd=demo,
                               env=env, check=True, timeout=120)
        print("PASS: actual Keycloak + Kong + matching native Core synthetic smoke and scoped cleanup")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core-checkout", type=Path, required=True)
    args = parser.parse_args()
    run(args.core_checkout.resolve())
