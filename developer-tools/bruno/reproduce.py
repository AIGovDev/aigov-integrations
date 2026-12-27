"""Reproduce the read-only collection against a disposable native AIGov Core.

Run against an EMPTY dedicated local PostgreSQL database only. Never production.
"""
from pathlib import Path
import json
import hashlib
from importlib.metadata import version
import os
import re
import signal
import subprocess
import tempfile
from uuid import uuid4
from urllib.parse import urlparse
from aigov_py.trusted import IntegrationConfig, Tool, start_core
from aigov_py.trusted.actors import AgentActor
from aigov_py.trusted.core import CoreClient, Decision

db_url = os.environ["TEST_DATABASE_URL"]
parsed = urlparse(db_url)
if (parsed.scheme != "postgresql" or parsed.hostname != "127.0.0.1" or not parsed.port
    or not re.fullmatch(r"/bruno_fixture_[A-Za-z0-9_]+", parsed.path)
    or parsed.query or parsed.fragment or "," in parsed.netloc):
    raise SystemExit("Require literal loopback PostgreSQL URL with explicit port, bruno_fixture_<suffix> name and no overrides")
binary = Path(os.environ["CORE_BINARY"]).resolve(strict=True)
bru_cli = os.environ.get("BRU_CLI", "bru")
wheel = Path(os.environ["CORE_WHEEL"]).resolve(strict=True)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
if digest(binary) != "1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9":
    raise SystemExit("Unverified Core binary")
if digest(wheel) != "1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f" or version("aigov-py") != "0.4.0rc1":
    raise SystemExit("Unverified matching SDK wheel/version")
if subprocess.check_output([bru_cli, "--version"], text=True).strip() != "4.4.0":
    raise SystemExit("Require Bruno CLI 4.4.0")
port = int(os.environ.get("CORE_PORT", "19768"))
config = IntegrationConfig(tenant="growth-fixture", policy_id="growth-read-fixture",
    tools=(Tool("synthetic_update","fixture:write","write"),), approvers={"reviewer":"fixture-reviewer"},
    agent_identity="fixture-agent", executor_identity="fixture-executor")
with tempfile.TemporaryDirectory(prefix="aigov-bruno-") as tmp:
    state = Path(tmp) / "state"
    running, _ = start_core(config, state, port=port, mode="binary", binary=binary, database_url=db_url)
    try:
        keys=json.loads(running.state_file.read_text())["keys"]
        run_id="bruno-fixture-"+uuid4().hex[:12]
        actor=AgentActor(CoreClient(running.core_url,keys["agent"],actor="fixture-agent",system="growth-fixture"),run_id,config.registry)
        decision=actor.request_approval("synthetic_update",{"resource_id":"synthetic-target"},str(uuid4()))
        if decision.decision is not Decision.ALLOW or not decision.event_id:
            raise RuntimeError("Synthetic approval-request setup refused")
        print("Synthetic approval request recorded by actual Core; no tool approved or executed",flush=True)
        env_file=Path(tmp)/"local.private.bru"
        fd=os.open(env_file,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"w") as f:
            f.write("vars {\n  base_url: "+running.core_url+"\n  run_id: "+run_id+"\n  expected_verdict: BLOCKED\n  api_key: "+keys["executor"]+"\n}\n")
        p=subprocess.run([bru_cli,"run","--env-file",str(env_file),"--bail","--noproxy"],cwd=Path(__file__).parent,capture_output=True,text=True,timeout=90)
        output=p.stdout+p.stderr
        for key in keys.values():
            if isinstance(key,str): output=output.replace(key,"[REDACTED]")
        print(output.replace(run_id,"<run>"),flush=True)
        if p.returncode: raise SystemExit(p.returncode)
    finally:
        try: os.kill(running.details["pid"],signal.SIGTERM)
        except ProcessLookupError: pass
