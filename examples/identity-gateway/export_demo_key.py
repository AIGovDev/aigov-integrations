"""Pin a signing key from the local demo realm only."""
import json
from urllib.request import urlopen
import jwt
from cryptography.hazmat.primitives import serialization

url = "http://localhost:8080/realms/aigov-demo/protocol/openid-connect/certs"
with urlopen(url, timeout=5) as response:
    keys = json.load(response)["keys"]
candidates = [k for k in keys if k.get("use") == "sig" and k.get("alg") == "RS256"]
if len(candidates) != 1:
    raise SystemExit("Expected exactly one RS256 signing key; select the trusted key manually")
print(jwt.PyJWK.from_dict(candidates[0]).key.public_bytes(
    serialization.Encoding.PEM,
    serialization.PublicFormat.SubjectPublicKeyInfo
).decode(), end="")
