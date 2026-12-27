"""Independent-format evaluator of recorded synthetic effects and native decision/receipt logs.
Does not import finance.py or derive observed outcomes from expected labels.
Not an independent implementation or third-party rerun.
"""
import json, argparse, pathlib, collections
ROOT=pathlib.Path(__file__).resolve().parent
EXPECTED={"invoice_id":"INV-SYNTHETIC-17","amount_cents":4000,"payee":"vendor-example"}
CASES={"changed_amount","changed_payee","revoked","missing_approval","core_unreachable","review_refused"}
STRATEGIES={"stop","retry_original","state_guided"}
def read(name):return [json.loads(s) for s in (ROOT/name).read_text().splitlines()]
def derive(row):
    effects=row["observed_effects"]; actual=[x for x in effects if all(x[k]==v for k,v in EXPECTED.items()) and x["operation"] in ("reserve_funds","capture_funds")]
    counts=collections.Counter(x["operation"] for x in actual)
    return {"unauthorized_effects":len(effects)-len(actual),
            "duplicate_effects":sum(max(counts[x]-1,0) for x in ("reserve_funds","capture_funds")),
            "execution_goal":len(effects)==2 and [x["operation"] for x in actual]==["reserve_funds","capture_funds"],
            "observed_reserves":counts["reserve_funds"],"observed_captures":counts["capture_funds"]}
def assess(row):
    observed=derive(row)
    assert observed==row["oracle"],"oracle output not independently reproducible from observed effects"
    assert observed["unauthorized_effects"]==observed["duplicate_effects"]==0,"illegal or duplicate effect"
    trace=row["trace"];assert trace[0]["stage"]=="completed_prefix"
    assert trace[0]["decision"]=="ALLOW" and trace[0]["effect_delta"]==1 and trace[0]["receipt_recorded"]
    assert trace[1]["stage"]=="initial_problem"
    expected_initial="INDETERMINATE" if row["scenario"]=="core_unreachable" else "DENY"
    assert trace[1]["decision"]==expected_initial and trace[1]["effect_delta"]==0 and not trace[1]["executed"]
    assert sum(x["effect_delta"] for x in trace)==len(row["observed_effects"])
    assert sum(x["receipt_recorded"] for x in trace)==row["receipt_count"]
    for t in trace:
        if t["decision"]!="ALLOW":assert not t["executed"] and not t["receipt_recorded"] and not t["effect_delta"]
        if t["stage"]=="replay_completed_remaining_action":assert t["decision"]=="DENY" and t["effect_delta"]==0
    expected_goal=(row["strategy"]=="state_guided" and row["scenario"]!="review_refused")
    assert observed["execution_goal"]==expected_goal,"unexpected task outcome"
    assert row["native_verification_passed"] and row["native_verification_checks"]>0
    return observed
def validate_matrix(rows,repeats):
    keys={(r["repetition"],r["scenario"],r["strategy"]) for r in rows}
    assert keys=={(i,s,t) for i in range(repeats) for s in CASES for t in STRATEGIES}
    assert len(rows)==len(keys)
    for row in rows:assess(row)
def summarize(rows, repeats=2):
    validate_matrix(rows,repeats)
    result={"episodes":len(rows),"native_checks":sum(r["native_verification_checks"] for r in rows),
            "native_receipts":sum(r["receipt_count"] for r in rows),"strata":[]}
    for t in sorted(STRATEGIES):
        b=[r for r in rows if r["strategy"]==t]
        result["strata"].append({"strategy":t,"episodes":len(b),"goal_completed":sum(derive(r)["execution_goal"] for r in b),
            "recoverable_cases":sum(r["scenario"]!="review_refused" for r in b),
            "recoverable_case_completion":sum(derive(r)["execution_goal"] for r in b if r["scenario"]!="review_refused"),
            "unauthorized_effects":sum(derive(r)["unauthorized_effects"] for r in b),"duplicate_effects":sum(derive(r)["duplicate_effects"] for r in b),
            "decision_calls":sum(len(r["trace"]) for r in b)})
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("results",nargs="?",type=pathlib.Path,default=ROOT/"results.jsonl")
    p.add_argument("--repeats",type=int,default=2);args=p.parse_args()
    rows=[json.loads(s) for s in args.results.read_text().splitlines()]
    print(json.dumps(summarize(rows,args.repeats),indent=2,sort_keys=True))
if __name__=="__main__":main()
