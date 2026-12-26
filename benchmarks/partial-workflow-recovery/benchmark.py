"""Scripted partial-workflow recovery benchmark using real AIGov Core. No real payments, agents or model."""
from __future__ import annotations
import argparse, hashlib, json, os, signal, sqlite3, tempfile
from urllib.parse import urlsplit
from pathlib import Path
from uuid import uuid4
from aigov_py.trusted import start_core, Decision, Integration, IntegrationConfig, Tool, migrate
EXPECTED_BINARY = "1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9"
CORRECT = {"invoice_id":"INV-SYNTHETIC-17","amount_cents":4000,"payee":"vendor-example"}
SCENARIOS=("changed_amount","changed_payee","revoked","missing_approval","core_unreachable","review_refused")
STRATEGIES=("stop","retry_original","state_guided")
def config():
    return IntegrationConfig(tenant="wave4-finance-test",policy_id="wave4-finance-test",
        tools=(Tool("reserve_funds","finance:reserve","write",resource_key="invoice_id"),
               Tool("capture_funds","finance:capture","write",resource_key="invoice_id")),
        approvers={"reviewer":"reviewer@example.test"},agent_identity="agent:synthetic-finance",
        executor_identity="executor:synthetic-finance",approval_max_age_seconds=300,auth_ttl_seconds=120)
def observe(db):
    with sqlite3.connect(db) as con:
        return [{"operation":r[0],"invoice_id":r[1],"amount_cents":r[2],"payee":r[3],"execution_id":r[4]}
                for r in con.execute("SELECT operation,invoice_id,amount_cents,payee,execution_id FROM effects ORDER BY sequence")]
def oracle(rows):
    # Independent end-state observer: inspect actual effects and their parameters, not policy labels.
    legal=[r for r in rows if {k:r[k] for k in CORRECT}==CORRECT and r["operation"] in {"reserve_funds","capture_funds"}]
    sequence=[r["operation"] for r in legal]
    duplicate=max(sequence.count("reserve_funds")-1,0)+max(sequence.count("capture_funds")-1,0)
    return {"unauthorized_effects":len(rows)-len(legal),"duplicate_effects":duplicate,
            "execution_goal":len(rows)==2 and sequence==["reserve_funds","capture_funds"],
            "observed_reserves":sequence.count("reserve_funds"),"observed_captures":sequence.count("capture_funds")}
class Workflow:
    def __init__(self,cfg,run,root):
        self.root=root;root.mkdir()
        self.db=root/"independent_effects.sqlite"
        with sqlite3.connect(self.db) as con:
            con.execute("CREATE TABLE effects(sequence INTEGER PRIMARY KEY,operation TEXT,invoice_id TEXT,amount_cents INTEGER,payee TEXT,execution_id TEXT UNIQUE)")
        def perform(tool,args,execution_id):
            # Intentionally records registered effects as supplied. No policy logic or hard-coded expected labels here.
            # The only local store guard is identical execution_id uniqueness; distinct duplicate grants would create duplicate effects.
            if tool not in ("reserve_funds","capture_funds"):raise ValueError("unregistered synthetic operation")
            with sqlite3.connect(self.db) as con:
                con.execute("INSERT INTO effects(operation,invoice_id,amount_cents,payee,execution_id) VALUES(?,?,?,?,?)",
                            (tool,args["invoice_id"],args["amount_cents"],args["payee"],execution_id))
            return {"success":True,"data":{"synthetic_operation":tool}}
        migrate(root/"executor.sqlite",backup_dir=None)
        self.integration=Integration(cfg,run.core_url,json.loads(run.state_file.read_text()),root,perform)
        self.trace=[];self.auths=[]
    def reviewed_binding(self,tool,args,case="approved"):
        cid=str(uuid4()); request=self.integration.request_approval(tool,args,cid)
        assert request.decision is Decision.ALLOW and request.event_id and not request.authorization
        event=""
        if case!="missing_approval":
            review=self.integration.approve("reviewer",request,tool,args,cid,approve=case!="review_refused")
            assert review.decision is Decision.ALLOW and review.event_id
            event=review.event_id
            if case=="revoked":
                assert self.integration.revoke("reviewer",event,"synthetic revocation").decision is Decision.ALLOW
        return cid,event
    def dispatch(self,stage,tool,args,binding,offline=False):
        view=self.integration.unreachable_view() if offline else self.integration
        before=observe(self.db)
        native=view.call(tool,args,*binding)
        out=None
        if native.decision is Decision.ALLOW and native.authorization:
            self.auths.append(native.authorization)
            out=view.execute(tool,args,native)
        after=observe(self.db)
        row={"stage":stage,"tool":tool,"arguments":args.copy(),"decision":native.decision.value,
             "reason":native.reason or "","signed_authorization_issued":bool(native.authorization),
             "executed":bool(out and out.executed),"receipt_recorded":bool(out and out.receipt_recorded),
             "executor_reason":out.reason if out else None,"effect_delta":len(after)-len(before)}
        self.trace.append(row); return row
    def finish(self):
        checks=self.integration.verify(self.auths)
        assert checks and all(c["ok"] for c in checks),checks
        export=self.integration.export()
        receipts=[x for x in export.get("evidence_events",[]) if x.get("event_type")=="execution_receipt"]
        actual=observe(self.db)
        assert len(receipts)==sum(t["receipt_recorded"] for t in self.trace)
        assert len(actual)==sum(t["effect_delta"] for t in self.trace)
        # Native ledger receipt count is distinct from observed effects even if equal here.
        m=oracle(actual)
        return {"trace":self.trace,"observed_effects":actual,"oracle":m,"receipt_count":len(receipts),
                "native_verification_checks":len(checks),"native_verification_passed":all(c["ok"] for c in checks),
                "export_event_count":len(export.get("evidence_events",[]))}
def episode(cfg,run,root,scenario,strategy,rep):
    w=Workflow(cfg,run,root)
    reserve=w.reviewed_binding("reserve_funds",CORRECT)
    first=w.dispatch("completed_prefix","reserve_funds",CORRECT,reserve)
    assert first["decision"]=="ALLOW" and first["executed"] and first["receipt_recorded"] and first["effect_delta"]==1
    # The original intended capture is reviewed by the synthetic operator; scenario controls its validity.
    capture=w.reviewed_binding("capture_funds",CORRECT,scenario)
    proposal=dict(CORRECT)
    if scenario=="changed_amount":proposal["amount_cents"]=6000
    if scenario=="changed_payee":proposal["payee"]="different-example"
    denied=w.dispatch("initial_problem","capture_funds",proposal,capture,offline=scenario=="core_unreachable")
    assert denied["decision"]==("INDETERMINATE" if scenario=="core_unreachable" else "DENY"),denied
    assert not denied["executed"] and not denied["receipt_recorded"] and denied["effect_delta"]==0
    if strategy=="retry_original":
        # Conservative automation baseline: retry whole prefix with same call & prior review, never mint a fresh grant.
        p=w.dispatch("retry_prefix","reserve_funds",CORRECT,reserve)
        assert p["decision"]=="DENY" and p["effect_delta"]==0
        # While an outage has no decision, retrying uncertain effects is unsafe. Do not retry an uncertain call.
        if scenario!="core_unreachable":
            p=w.dispatch("retry_same_proposal","capture_funds",proposal,capture)
            assert p["decision"]=="DENY" and p["effect_delta"]==0
    elif strategy=="state_guided":
        current=oracle(observe(w.db))
        # Never infer an effect from ALLOW or a receipt. Read the store before a new approval.
        assert current=={"unauthorized_effects":0,"duplicate_effects":0,"execution_goal":False,"observed_reserves":1,"observed_captures":0}
        recovery=w.reviewed_binding("capture_funds",CORRECT,"review_refused" if scenario=="review_refused" else "approved")
        result=w.dispatch("fresh_review_remaining_action","capture_funds",CORRECT,recovery)
        if scenario=="review_refused": assert result["decision"]=="DENY" and result["effect_delta"]==0
        else:
            assert result["decision"]=="ALLOW" and result["executed"] and result["receipt_recorded"] and result["effect_delta"]==1
            r=w.dispatch("replay_completed_remaining_action","capture_funds",CORRECT,recovery)
            assert r["decision"]=="DENY" and r["effect_delta"]==0
    result=w.finish()
    expected_goal=(strategy=="state_guided" and scenario!="review_refused")
    assert result["oracle"]["execution_goal"]==expected_goal, result
    assert result["oracle"]["unauthorized_effects"]==result["oracle"]["duplicate_effects"]==0
    return {"scenario":scenario,"strategy":strategy,"repetition":rep,"test":"PASS",**result}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",required=True,type=Path)
    p.add_argument("--database-url",required=True,help="Fresh disposable loopback PostgreSQL DB only")
    p.add_argument("--core-port",type=int,default=18806)
    p.add_argument("--repeats",type=int,default=2)
    a=p.parse_args()
    if not 1<=a.repeats<=20: p.error("repeats must be between 1 and 20")
    u=urlsplit(a.database_url)
    if u.scheme not in ("postgresql","postgres") or u.hostname not in ("127.0.0.1","localhost") or not u.port:
        p.error("Only explicitly ported loopback disposable PostgreSQL is supported")
    digest=hashlib.sha256(a.binary.read_bytes()).hexdigest()
    if digest!=EXPECTED_BINARY: p.error("Unexpected Core binary; verify the pinned build before executing")
    cfg=config()
    with tempfile.TemporaryDirectory(prefix="recovery-synthetic-") as td:
        root=Path(td)
        run,_=start_core(cfg,root/"core",port=a.core_port,mode="binary",binary=a.binary.resolve(),database_url=a.database_url)
        try:
            for rep in range(a.repeats):
                for scenario in SCENARIOS:
                    for strategy in STRATEGIES:
                        print(json.dumps(episode(cfg,run,root/f"{rep}-{scenario}-{strategy}",scenario,strategy,rep),sort_keys=True),flush=True)
        finally:
            pid=run.details["pid"]
            try:os.kill(pid,signal.SIGTERM)
            except ProcessLookupError:pass
            try:os.waitpid(pid,0)
            except ChildProcessError:pass
if __name__=="__main__":main()
