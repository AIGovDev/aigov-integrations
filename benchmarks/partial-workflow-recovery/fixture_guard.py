"""Fail-closed preflight for synthetic native Core fixtures, not a production boundary."""
from __future__ import annotations
import hashlib, re, zipfile
from importlib.metadata import distribution
from pathlib import Path
from urllib.parse import urlsplit

CORE_BINARY_SHA="1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9"
SDK_WHEEL_SHA="1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f"
SDK_VERSION="0.4.0rc1"

def require_unoptimized():
    if not __debug__:
        raise RuntimeError("Run without -O: assertions enforce fixture invariants")

def validate_database_url(value):
    """Reject alternate hosts, multi-host and libpq query/fragment overrides."""
    if not isinstance(value,str) or not re.fullmatch(r"postgres(?:ql)?://[A-Za-z0-9_]+@127\.0\.0\.1:[0-9]{1,5}/aigov_fixture_[A-Za-z0-9_]+", value):
        raise ValueError("Use a fresh disposable loopback DB named aigov_fixture_* with local-only trust auth")
    p=urlsplit(value)
    if p.scheme not in {"postgres","postgresql"} or p.hostname!="127.0.0.1" or not p.port or p.query or p.fragment:
        raise ValueError("Invalid disposable loopback database URL")
    return value

def verify_artifacts(binary, sdk_wheel):
    binary=Path(binary).resolve(strict=True)
    sdk_wheel=Path(sdk_wheel).resolve(strict=True)
    if not binary.is_file() or hashlib.sha256(binary.read_bytes()).hexdigest()!=CORE_BINARY_SHA:
        raise ValueError("Unexpected Core binary SHA-256")
    if not sdk_wheel.is_file() or hashlib.sha256(sdk_wheel.read_bytes()).hexdigest()!=SDK_WHEEL_SHA:
        raise ValueError("Unexpected SDK wheel SHA-256")
    d=distribution("aigov-py")
    if d.version!=SDK_VERSION:
        raise ValueError("Unexpected installed SDK version")
    with zipfile.ZipFile(sdk_wheel) as z:
        members=[n for n in z.namelist() if n.startswith(("aigov/","aigov_py/")) and not n.endswith("/")]
        if not members:
            raise ValueError("Missing SDK package files")
        for name in members:
            if Path(d.locate_file(name)).read_bytes()!=z.read(name):
                raise ValueError("Installed SDK file differs from pinned wheel: "+name)
    return binary

def preflight(binary,sdk_wheel,database_url):
    require_unoptimized()
    validate_database_url(database_url)
    return verify_artifacts(binary,sdk_wheel)
