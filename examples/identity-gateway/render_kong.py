"""Write a local Kong configuration without putting the bridge secret in Git."""
import json
import os
from pathlib import Path

key = os.environ["AIGOV_BRIDGE_KEY"]
if len(key) < 32:
    raise SystemExit("AIGOV_BRIDGE_KEY must have at least 32 characters")
directory = Path(".local")
directory.mkdir(mode=0o700, exist_ok=True)
path = directory / "kong.yaml"
config = {
    "_format_version": "3.0",
    "services": [{
        "name": "synthetic-ticket",
        "url": "http://127.0.0.1:9",
        "routes": [{"name": "execute", "paths": ["/execute"], "methods": ["POST"]}],
        "plugins": [{"name": "aigov-execute", "config": {
            "bridge_url": "http://127.0.0.1:18765/execute", "bridge_key": key, "timeout_ms": 5000
        }}]
    }]
}
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w") as out:
    json.dump(config, out)
