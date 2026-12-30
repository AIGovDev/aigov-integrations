"""Local demo only. A simulated approver creates a single synthetic ticket grant."""
import argparse
import json
from pathlib import Path
import tempfile
from uuid import uuid4

from aigov_py.trusted import (
    Decision, Integration, IntegrationConfig, Tool, migrate, start_core, stop_core,
)
from bridge import Bridge, Provider, Request, serve


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--database-url", required=True)
    parser.add_argument("--issuer", required=True)
    parser.add_argument("--audience", required=True)
    parser.add_argument("--public-key", type=Path, required=True)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--reviewer-subject", required=True)
    args = parser.parse_args()
    from urllib.parse import urlparse
    import os
    db = urlparse(args.database_url)
    if db.scheme not in ("postgres", "postgresql") or db.hostname not in ("127.0.0.1", "::1", "localhost"):
        parser.error("use a fresh disposable loopback PostgreSQL database")
    secret = os.environ["AIGOV_BRIDGE_KEY"]
    if len(secret) < 32:
        parser.error("AIGOV_BRIDGE_KEY must have at least 32 characters")
    provider = Provider(args.issuer, args.audience, args.public_key.read_text())
    config = IntegrationConfig(
        tenant="gateway-demo", policy_id="gateway-demo",
        tools=(Tool("update_ticket", "ticket:write", "write", resource_key="ticket_id"),),
        approvers={"lead": "lead@example.test"},
        agent_identity="agent:gateway-demo", executor_identity="executor:gateway-demo",
        approval_max_age_seconds=300, auth_ttl_seconds=60,
    )
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "core"
        running, prefix = start_core(config, root, port=18591, mode="binary",
                                     binary=args.binary.resolve(), database_url=args.database_url)
        try:
            state = json.loads(running.state_file.read_text())
            work = Path(tmp) / "executor"
            work.mkdir()
            migrate(work / "executor.sqlite", backup_dir=None)

            def perform(tool, arguments, execution_id):
                # Demo effect is a new local file, never an external ticket.
                (work / "ticket.json").write_text(json.dumps(arguments))
                return {"success": True, "data": {"synthetic": True}}

            integration = Integration(config, running.core_url, state, work, perform)
            call_id = uuid4().hex
            arguments = {"ticket_id": "demo-" + call_id, "status": "closed"}
            if args.subject == args.reviewer_subject:
                parser.error("requester and reviewer must be distinct")
            reference = uuid4().hex
            print("Synthetic request reference:", reference, flush=True)
            print("Synthetic effect file:", work / "ticket.json", flush=True)
            print("Action for review:", json.dumps({"tool": "update_ticket", "arguments": arguments}), flush=True)
            print("Use POST /execute through Kong with a matching access token.", flush=True)
            serve(Bridge(provider, {reference: Request(args.subject, "update_ticket", arguments,
                                                       call_id, reviewer_subject=args.reviewer_subject)}, integration), secret)
        finally:
            stop_core(root, prefix)


if __name__ == "__main__":
    main()
