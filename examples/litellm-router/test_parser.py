# SPDX-License-Identifier: AGPL-3.0-only
"""Actual LiteLLM response type and parser negatives; no Core calls expected."""
import run_local_router as r
from litellm.types.utils import ModelResponse
import json
from pathlib import Path
gate=r.Gate.__new__(r.Gate);gate.spec=r.SPECS["litellm"]
def completion(calls):
    return ModelResponse(id="fixture",model="fixture",created=1,
        choices=[{"index":0,"finish_reason":"tool_calls","message":{"role":"assistant","content":None,"tool_calls":calls}}])
def call(name,args):
    return {"id":"model-id","type":"function","function":{"name":name,"arguments":args}}
cases={
    "duplicate_argument_key":[call("approve_report",'{"report_id":"R1","report_id":"R2"}')],
    "unknown_tool":[call("unregistered",'{"report_id":"R1"}')],
    "extra_argument":[call("approve_report",'{"report_id":"R1","bypass":true}')],
    "wrong_type":[call("approve_report",'{"report_id":1}')],
    "multiple_tool_calls":[call("approve_report",'{"report_id":"R1"}'),call("approve_report",'{"report_id":"R2"}')],
    "non_json":[call("approve_report","not-json")]
}
out={}
for name,calls in cases.items():
    try:r.parse_and_invoke(gate,completion(calls))
    except ValueError:out[name]="blocked before any Core dispatch"
    else:raise AssertionError(name)
assert len(out)==6
expected=json.loads((Path(__file__).parent/"parser_controls.json").read_text())
if out != expected: raise AssertionError("parser controls differ from recorded results")
print("6/6 invalid native LiteLLM response parser guards blocked before Core dispatch.")
