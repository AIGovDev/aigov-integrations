#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Local synthetic-only native Newman test. No secrets retained; no network beyond loopback."""
import subprocess, hashlib, json, os, sys, tempfile, time, socket, secrets, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

path=Path(__file__).resolve().parent
collection=path/'AIGov-Core.postman_collection.json'
native_binary=Path(os.environ['AIGOV_CORE_BIN']).resolve()
newman=os.environ.get('NEWMAN_BIN','newman')
sha=hashlib.sha256(native_binary.read_bytes()).hexdigest()
expected='1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9'
if sha!=expected:
    raise RuntimeError("Core binary SHA256 differs from the verified CI artifact; test this separately and do not claim identical provenance")
results={'core_source_ref':'b5c898ec5218e21e39a0e42031c149a6f3a33e9d','core_workflow_run':51625865546,'core_artifact_id':17783139163,'core_artifact_sha256':'4374399e414c68e0b489a3bd745d8464cfd7ea5be16da19e3605a8a609af9fc6','core_binary_sha256':sha,'newman_version':subprocess.check_output([newman,'--version'],text=True).strip(),'collection_sha256':hashlib.sha256(collection.read_bytes()).hexdigest()}
assert results['newman_version']=='6.2.3'
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        port=s.getsockname()[1]
    token=secrets.token_urlsafe(32)
    ledger=t/'ledger'; ledger.mkdir()
    env={k:v for k,v in os.environ.items() if not k.startswith('AIGOV_') and k!='DATABASE_URL'}
    env.update(AIGOV_ENVIRONMENT='dev',AIGOV_BIND=f'127.0.0.1:{port}',AIGOV_LEDGER_DIR=str(ledger),AIGOV_AUTO_MIGRATE='false',AIGOV_API_KEYS=token,AIGOV_API_KEYS_JSON=json.dumps({token:'local-dev'}))
    (t/'empty-policies').mkdir()
    env['AIGOV_POLICY_DIR']=str(t/'empty-policies')
    def run(base, report_name):
        e=json.loads((path/'local.postman_environment.json').read_text())
        for v in e['values']:
            v['value']={'base_url':base,'api_key':token}[v['key']]
        f=t/'env.json'
        f.write_text(json.dumps(e));f.chmod(0o600)
        report=t/report_name
        cp=subprocess.run([newman,'run',str(collection),'--environment',str(f),'--ignore-redirects','--timeout-request','5000','--timeout','30000','--reporters','json','--reporter-json-export',str(report)],text=True,capture_output=True,env=env,cwd=t)
        if not report.exists(): raise RuntimeError("Newman did not generate JSON report")
        # Never output the raw JSON report: it contains the disposable bearer.
        run=json.loads(report.read_text())['run']
        stats=run['stats']
        summary={'exit':cp.returncode,'request_stats':stats['requests'],'assertion_stats':stats['assertions'],'failures':len(run['failures']),'executions':[{'name':x['item']['name'],'status':x.get('response',{}).get('code'),'assertions':len(x.get('assertions') or [])} for x in run['executions']]}
        return summary
    with (t/'core.log').open('w') as log:
        proc=subprocess.Popen([str(native_binary)],env=env,cwd=t,stdout=log,stderr=log)
        try:
            for _ in range(50):
                try:
                    with urlopen(f'http://127.0.0.1:{port}/health',timeout=.4) as resp:
                        assert resp.status==200
                    break
                except Exception: time.sleep(.1)
            else: raise RuntimeError("Core failed to become ready")
            r=run(f'http://127.0.0.1:{port}','normal.json')
            results['native_core_run']=r
            print(json.dumps(results,indent=2))
            assert r['exit']==0 and r['failures']==0
            assert r['request_stats']['total']==7 and r['assertion_stats']['total']==11
            assert [x['status'] for x in r['executions']]==[200]*6+[401]
        finally:
            proc.terminate();proc.wait(timeout=10)
    calls=[]
    class Canary(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def do_GET(self): calls.append(self.path); self.send_response(200);self.end_headers()
        def do_POST(self): self.do_GET()
    server=ThreadingHTTPServer(('127.0.0.1',0),Canary)
    th=threading.Thread(target=server.serve_forever,daemon=True); th.start()
    try:
        # A disallowed base containing an extra path, still targeting only loopback.
        g=run(f'http://127.0.0.1:{server.server_port}/not-allowed','guard.json')
        results['local_canary_guard']={'calls_received':len(calls),**g}
        assert len(calls)==0 and all(x['status'] is None for x in g['executions'])
    finally:
        server.shutdown();server.server_close();th.join(timeout=3)
print(json.dumps(results,indent=2))
