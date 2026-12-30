"""Reference boundary for a host-owned AIGov Integration and pinned IdP keys."""
from dataclasses import dataclass
from dataclasses import replace
from threading import Lock
import hmac
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import jwt


@dataclass(frozen=True)
class Provider:
    issuer: str
    audience: str
    public_key: str


@dataclass(frozen=True)
class Request:
    subject: str
    tool: str
    arguments: dict
    call_id: str
    approval_id: str = ""
    reviewer_subject: str = ""
    approver_name: str = "lead"


class Bridge:
    def __init__(self, provider, requests, integration):
        self.provider = provider
        self.requests = requests
        self.integration = integration
        self.lock = Lock()
        self.reviewed = set()

    def subject(self, token):
        # The issuer, audience and key are host configuration, never token URLs.
        claims = jwt.decode(
            token, self.provider.public_key, algorithms=["RS256"],
            issuer=self.provider.issuer, audience=self.provider.audience,
            options={"require": ["iss", "aud", "exp", "sub"]},
        )
        subject = claims["sub"]
        if not isinstance(subject, str) or not subject:
            raise PermissionError("missing subject")
        return subject

    def review(self, token, reference, approve):
        subject = self.subject(token)
        if type(approve) is not bool:
            raise ValueError("invalid review")
        with self.lock:
            request = self.requests.get(reference)
            if not request or not request.reviewer_subject or subject != request.reviewer_subject or subject == request.subject or reference in self.reviewed or request.approval_id:
                raise PermissionError("review not permitted")
            pending = self.integration.request_approval(request.tool, request.arguments, request.call_id)
            if pending.decision.value != "ALLOW" or not pending.event_id or pending.authorization:
                raise PermissionError("approval request not recorded")
            result = self.integration.approve(request.approver_name, pending, request.tool, request.arguments, request.call_id, approve=approve)
            if result.decision.value != "ALLOW" or not result.event_id:
                raise PermissionError("review refused")
            self.reviewed.add(reference)
            if approve:
                self.requests[reference] = replace(request, approval_id=result.event_id)
            return {"review_recorded": True, "approved": approve}

    def execute(self, token, reference):
        subject = self.subject(token)
        with self.lock:
            return self._execute(subject, reference)

    def _execute(self, subject, reference):
        request = self.requests.get(reference)
        if request is None or request.subject != subject or not request.approval_id:
            raise PermissionError("request is not bound to this subject")
        # Arguments and approval references come from the trusted host store.
        decision = self.integration.call(
            request.tool, request.arguments, request.call_id, request.approval_id
        )
        if decision.decision.value != "ALLOW" or not decision.authorization:
            raise PermissionError("Core did not issue authorization")
        outcome = self.integration.execute(request.tool, request.arguments, decision)
        return {"executed": bool(outcome.executed),
                "receipt_recorded": bool(outcome.receipt_recorded)}


def serve(bridge, secret, port=18765):
    """Loopback-only demo listener. For containers deploy an authenticated TLS channel."""
    if len(secret) < 32:
        raise ValueError("use a random secret of at least 32 characters")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            if self.path not in ("/execute", "/review") or not hmac.compare_digest(
                self.headers.get("X-AIGov-Bridge-Key", ""), secret
            ):
                self.send_error(403)
                return
            try:
                auth = self.headers.get("Authorization", "")
                if not auth.startswith("Bearer "):
                    raise PermissionError("missing bearer token")
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 4096:
                    raise ValueError("invalid body size")
                body = json.loads(self.rfile.read(size))
                expected = {"reference"} if self.path == "/execute" else {"reference", "approve"}
                if not isinstance(body, dict) or set(body) != expected or not isinstance(body["reference"], str):
                    raise ValueError("invalid reference")
                result = (bridge.execute(auth[7:], body["reference"]) if self.path == "/execute"
                          else bridge.review(auth[7:], body["reference"], body["approve"]))
                status = 200
            except (jwt.PyJWTError, PermissionError, ValueError, TypeError):
                status, result = 403, {"error": "refused"}
            except Exception:
                status, result = 503, {"error": "unavailable"}
            data = json.dumps(result).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
