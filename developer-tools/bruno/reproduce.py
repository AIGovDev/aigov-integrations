"""Reproduce the read-only collection against a disposable native AIGov Core.

Run against an EMPTY dedicated local PostgreSQL database only. Never production.
"""
from pathlib import Path
import json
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
if parsed.hostname not in ("127.0.0.1", "localhost", "::1") or not parsed.path.startswith("/bruno_fixture_"):
    raise SystemExit("Require dedicated loopback PostgreSQL database named bruno_fixture_<unique suffix>")
binary = Path(os.environ["CORE_BINARY"]).resolve(strict=True)
bru_cli = os.environ.get("BRU_CLI", "bru")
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
