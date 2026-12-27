# SPDX-License-Identifier: AGPL-3.0-only
"""Fail before native fixture execution on ambiguous runtime inputs."""
import hashlib
from importlib.metadata import distribution, version
from pathlib import Path
import os
import re
import sys
from urllib.parse import urlsplit
from zipfile import ZipFile

CORE_COMMIT = "b5c898ec5218e21e39a0e42031c149a6f3a33e9d"
CORE_SHA256 = "1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9"
SDK_SHA256 = "1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f"
# Synthetic identifiers and credentials only, literal IPv4, no escapes,
# multi-host routing, SSL/other overrides, socket paths, query or fragment.
_DB_URL = re.compile(r"postgresql://([A-Za-z0-9_]+)(?::([A-Za-z0-9_]+))?@127\.0\.0\.1:([1-9][0-9]{0,4})/(aigov_fixture_[A-Za-z0-9_]{1,40})")
_PG_OVERRIDES = frozenset(("PGHOST", "PGHOSTADDR", "PGPORT", "PGDATABASE", "PGUSER", "PGPASSWORD", "PGPASSFILE", "PGSERVICE", "PGSERVICEFILE", "PGOPTIONS", "PGSSLMODE", "PGSSLROOTCERT", "PGSSLCERT", "PGSSLKEY", "PGTARGETSESSIONATTRS"))

def db_target(url):
    m = _DB_URL.fullmatch(url)
    if not m:
        raise ValueError("use a literal loopback URL and a fresh aigov_fixture_* database; no escapes or overrides")
    parsed = urlsplit(url)
    if (parsed.scheme != "postgresql" or parsed.hostname != "127.0.0.1"
            or parsed.query or parsed.fragment or not 1 <= parsed.port <= 65535):
        raise ValueError("invalid disposable loopback database endpoint")
    return (parsed.hostname, parsed.port, parsed.path[1:])

def validate_db(url, *, confirmed, separate_from=None):
    if not confirmed:
        raise ValueError("explicit --confirm-disposable-db required")
    if _PG_OVERRIDES.intersection(os.environ):
        raise ValueError("unset ambient PostgreSQL connection overrides")
    target = db_target(url)
    if separate_from is not None and target == db_target(separate_from):
        raise ValueError("Core and Hatchet require distinct disposable databases")
    return target

def sha256(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def verify_digest(path, expected):
    if sha256(path) != expected:
        raise ValueError("runtime artifact SHA-256 mismatch")

def check_runtime(binary, wheel, package_pins):
    if sys.flags.optimize:
        raise ValueError("do not run this assertion-based regression with Python -O")
    verify_digest(binary, CORE_SHA256)
    verify_digest(wheel, SDK_SHA256)
    pins = {"aigov-py": "0.4.0rc1", **package_pins}
    for package, expected in pins.items():
        if version(package) != expected:
            raise ValueError("runtime package version mismatch: " + package)
    # Verify the installed SDK package against the known wheel, not merely
    # a version string. The selected virtualenv is a trusted fixture input.
    dist = distribution("aigov-py")
    with ZipFile(wheel) as z:
        names = {n for n in z.namelist() if n.startswith("aigov_py/") and not n.endswith("/")}
        if not names:
            raise ValueError("verified SDK wheel missing package")
        for name in names:
            if Path(dist.locate_file(name)).read_bytes() != z.read(name):
                raise ValueError("installed SDK differs from verified wheel: " + name)
    # Also prevent an already imported package or shadowed module from
    # silently substituting another aigov_py installation.
    import aigov_py
    if Path(aigov_py.__file__).resolve() != Path(dist.locate_file("aigov_py/__init__.py")).resolve():
        raise ValueError("installed SDK package is shadowed")
    return {"core_source": CORE_COMMIT, "core_binary_sha256": CORE_SHA256,
            "sdk_wheel_sha256": SDK_SHA256, "versions": pins}
