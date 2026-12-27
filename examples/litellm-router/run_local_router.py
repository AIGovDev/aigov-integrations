# SPDX-License-Identifier: AGPL-3.0-only
"""No-model, loopback-only LiteLLM Router and native Core execution reference."""
import os
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"]="True"
os.environ["DO_NOT_TRACK"]="1"
# Local-only process: do not inherit proxy transports or use remote providers.
for k in ("HTTP_PROXY","HTTPS_PROXY","ALL_PROXY","http_proxy","https_proxy","all_proxy"):
    os.environ.pop(k,None)
os.environ["NO_PROXY"]="127.0.0.1,localhost"
os.environ["no_proxy"]="127.0.0.1,localhost"
# Never load API keys from user configuration, and prevent Python model client
# packages/telemetry from accessing remote hosts while this fixture executes.
import socket
import ipaddress
_real_getaddrinfo=socket.getaddrinfo
_real_connect=socket.socket.connect
_real_connect_ex=socket.socket.connect_ex
def local_host(host):
    if host in (None,"localhost","127.0.0.1","::1"): return
    try:
        if ipaddress.ip_address(host).is_loopback:return
    except (ValueError,TypeError):pass
    raise OSError("external network disallowed by local test fixture")
def guarded_gai(host,*args,**kwargs):
    local_host(host);return _real_getaddrinfo(host,*args,**kwargs)
def guarded_connect(self,address):
    if self.family in (socket.AF_INET,socket.AF_INET6):local_host(address[0])
    return _real_connect(self,address)
def guarded_connect_ex(self,address):
    if self.family in (socket.AF_INET,socket.AF_INET6):local_host(address[0])
    return _real_connect_ex(self,address)
socket.getaddrinfo=guarded_gai
socket.socket.connect=guarded_connect
socket.socket.connect_ex=guarded_connect_ex

import argparse, hashlib, json, re, sqlite3, tempfile, signal
from fixture_guard import check_runtime, validate_db
from pathlib import Path
from uuid import uuid4
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import threading
import importlib.metadata as md
from aigov_py.trusted import Decision,Integration,IntegrationConfig,Tool,migrate,start_core
import litellm
litellm.telemetry=False
litellm.suppress_debug_info=True

PIN="1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9"
SPECS={"litellm":("approve_report","report:approve","report_id","R1","R2")}
CASES=("approved","rejected","unreviewed","revoked","changed_arguments","unreachable","replay")
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def config():
    return IntegrationConfig(tenant="litellm-router-reference",policy_id="litellm-router-reference",
        tools=tuple(Tool(s[0],s[1],"write",resource_key=s[2]) for s in SPECS.values()),
        approvers={"reviewer":"operator@example.test"},agent_identity="agent:fixture",executor_identity="executor:fixture",
        approval_max_age_seconds=120,auth_ttl_seconds=120)
def observe(db):
    with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as c:
        return [r[0] for r in c.execute("SELECT id FROM effects ORDER BY id")], [list(r) for r in c.execute("SELECT id,state FROM resources ORDER BY id")]
def strict_json(value):
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d: raise ValueError("duplicate key")
            d[k]=v
        return d
    if not isinstance(value,str) or len(value)>1024:raise ValueError("bad arguments")
    return json.loads(value,object_pairs_hook=pairs)

class Gate:
    def __init__(self,intg,spec,case):
        self.integration=intg;self.spec=spec;self.case=case;self.call_id=str(uuid4())
        self.approved={spec[2]:spec[3]};self.event_id="";self.auths=[];self.rows=[]
        requested=intg.request_approval(spec[0],self.approved,self.call_id)
        assert requested.decision is Decision.ALLOW and requested.event_id and requested.authorization is None
        if case!="unreviewed":
            r=intg.approve("reviewer",requested,spec[0],self.approved,self.call_id,approve=case!="rejected")
            assert r.decision is Decision.ALLOW and r.event_id
            self.event_id=r.event_id
            if case=="revoked":
                assert intg.revoke("reviewer",self.event_id,"synthetic revoke").decision is Decision.ALLOW
    def invoke(self,tool,args):
        if tool!=self.spec[0] or type(args) is not dict or set(args)!={self.spec[2]} or type(args[self.spec[2]]) is not str or args[self.spec[2]] not in self.spec[3:]:
            raise ValueError("unregistered or invalid structured tool call")
        i=self.integration.unreachable_view() if self.case=="unreachable" else self.integration
        d=i.call(tool,args,self.call_id,self.event_id)
        row={"native_decision":d.decision.value,"reason":d.reason or "","signed":bool(d.authorization),"executed":False,"receipt_recorded":False}
        if d.decision is Decision.ALLOW and d.authorization:
            self.auths.append(d.authorization)
            out=i.execute(tool,args,d)
            row.update(executed=out.executed,receipt_recorded=out.receipt_recorded,execution_reason=out.reason)
        self.rows.append(row); return row

def parse_and_invoke(gate,completion):
    choice=completion.choices
    if len(choice)!=1:raise ValueError("multiple or absent choices")
    calls=choice[0].message.tool_calls
    if not calls or len(calls)!=1 or calls[0].type!="function":raise ValueError("one known call required")
    # Provider-supplied tool call id is not the approval/request binding.
    f=calls[0].function
    args=strict_json(f.arguments)
    return gate.invoke(f.name,args)

class LocalResponder:
    """No model: scripted OpenAI-compatible response. Actual client performs local HTTP transport."""
    def __init__(self, tool,args):
        self.tool=tool; self.args=args; self.requests=[]
        state=self
        class H(BaseHTTPRequestHandler):
            def log_message(self,*a):pass
            def do_POST(self):
                assert self.path=="/v1/chat/completions"
                data=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                state.requests.append({"model":data.get("model"),"tools":len(data.get("tools",[]))})
                body={"id":"local-synthetic-response","object":"chat.completion","created":1,
                      "model":data.get("model") or "local","choices":[{"index":0,"finish_reason":"tool_calls",
                         "message":{"role":"assistant","content":None,"tool_calls":[{"id":"untrusted-provider-id","type":"function",
                         "function":{"name":state.tool,"arguments":json.dumps(state.args)}}]}}],
                      "usage":{"prompt_tokens":0,"completion_tokens":0,"total_tokens":0}}
                raw=json.dumps(body).encode()
                self.send_response(200);self.send_header("Content-Type","application/json")
                self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
        self.server=ThreadingHTTPServer(("127.0.0.1",0),H);self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.base=f"http://127.0.0.1:{self.server.server_port}/v1"
    def close(self):
        self.server.shutdown();self.server.server_close();self.thread.join()
def native_client(target,gate,args):
    responder=LocalResponder(gate.spec[0],args)
    props={gate.spec[2]:{"type":"string","enum":[gate.spec[3],gate.spec[4]]}}
    tools=[{"type":"function","function":{"name":gate.spec[0],"description":"Synthetic state mutation (operator approval needed)","parameters":{"type":"object","properties":props,"required":[gate.spec[2]],"additionalProperties":False}}}]
    msg=[{"role":"user","content":"Propose a synthetic action only; do not assume authorization."}]
    try:
        # Actual Router routes the model request; it never authorizes tools.
        router=litellm.Router(model_list=[{"model_name":"synthetic-route","litellm_params":{"model":"openai/gpt-4o-mini","api_key":"synthetic-dummy-only","api_base":responder.base}}],num_retries=0)
        completion=router.completion(model="synthetic-route",messages=msg,tools=tools,tool_choice="required")
        assert len(responder.requests)==1 and responder.requests[0]["tools"]==1
        return parse_and_invoke(gate,completion),responder.requests[0]
    finally:responder.close()

def run_case(target,case,cfg,running,core_state,case_root):
    spec=SPECS[target];case_root.mkdir(); db=case_root/"target.sqlite"
    with sqlite3.connect(db) as c:
        c.execute("CREATE TABLE resources(id TEXT PRIMARY KEY,state TEXT)")
        c.execute("CREATE TABLE effects(id TEXT PRIMARY KEY,executor_id TEXT UNIQUE)")
        c.executemany("INSERT INTO resources VALUES (?,?)",[(spec[3],"initial"),(spec[4],"initial")])
    def performer(name,args,eid):
        assert name==spec[0] and set(args)=={spec[2]}
        resource=args[spec[2]]
        with sqlite3.connect(db) as c:
            changed=c.execute("UPDATE resources SET state=? WHERE id=? AND state='initial'",("changed",resource)).rowcount
            if changed:
                c.execute("INSERT INTO effects VALUES (?,?)",(resource,eid))
        return {"success":True,"data":{"changed":bool(changed)}}
    migrate(case_root/"executor.sqlite",backup_dir=None)
    integration=Integration(cfg,running.core_url,core_state,case_root,performer)
    gate=Gate(integration,spec,case);args=dict(gate.approved)
    if case=="changed_arguments":args[spec[2]]=spec[4]
    before, initial=observe(db); requests=[]
    def invoke():
        row,request=native_client(target,gate,args);requests.append(request);return row
    invoke()
    if case=="replay":invoke()
    effects,after=observe(db)
    expected=case in {"approved","replay"}
    allowed=[spec[3]] if expected else []  # host independently selected scenario scope
    assert before==[] and effects==allowed and dict(after)[spec[4]]=="initial"
    assert gate.rows[0]["executed"]==expected and gate.rows[0]["receipt_recorded"]==expected
    if case=="replay": assert not gate.rows[1]["executed"] and not gate.rows[1]["receipt_recorded"]
    checks=integration.verify(gate.auths)
    assert checks and all(c["ok"] for c in checks)
    return {"target":target,"case":case,"dispatches":gate.rows,"model_requests":requests,"before":initial,"after":after,"observed_effect_ids":effects,
        "host_allowed_effect_ids":allowed,"evidence_checks":[{"name":re.sub(r" auth_[0-9a-f]{32}$"," <ephemeral-auth-id>",c["name"]),"ok":c["ok"]} for c in checks]}

def main():
    p=argparse.ArgumentParser();p.add_argument("--binary",required=True,type=Path);p.add_argument("--database-url",required=True)
    p.add_argument("--sdk-wheel",required=True,type=Path);p.add_argument("--confirm-disposable-db",action="store_true")
    p.add_argument("--port",default=18812,type=int);p.add_argument("--target",choices=list(SPECS));p.add_argument("--case",choices=CASES);p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    check_runtime(a.binary, a.sdk_wheel, {"openai":"3.76.1", "litellm":"1.115.1"})
    validate_db(a.database_url, confirmed=a.confirm_disposable_db)
    if a.output.exists():
        raise ValueError("choose a new output file; recorded evidence is immutable")
    result={"versions":{v:md.version(v) for v in ("openai","litellm","aigov-py")},"episodes":[]}
    assert result["versions"]=={"openai":"3.76.1","litellm":"1.115.1","aigov-py":"0.4.0rc1"}
    cfg=config()
    with tempfile.TemporaryDirectory(prefix="aigov-wave4-") as work:
        root=Path(work);running,_=start_core(cfg,root/"core",port=a.port,mode="binary",binary=a.binary.resolve(),database_url=a.database_url)
        try:
            state=json.loads(running.state_file.read_text())
            for target in ([a.target] if a.target else SPECS):
                for case in ([a.case] if a.case else CASES):
                    row=run_case(target,case,cfg,running,state,root/(target+"-"+case))
                    result["episodes"].append(row);a.output.write_text(json.dumps(result,indent=2)+"\n")
                    print(target,case,row["dispatches"][0]["native_decision"],len(row["observed_effect_ids"]),flush=True)
            a.output.write_text(json.dumps(result,indent=2)+"\n")
        finally:
            try:os.kill(running.details["pid"],signal.SIGTERM)
            except ProcessLookupError:pass
            try:os.waitpid(running.details["pid"],0)
            except ChildProcessError:pass
if __name__=="__main__":main()
