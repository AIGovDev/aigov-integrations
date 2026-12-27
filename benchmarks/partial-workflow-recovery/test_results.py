"""Read-only, separate trace evaluator plus tamper-negative controls."""
import unittest, copy
from verify_results import read,assess,derive,validate_matrix,summarize
class RecoveryAssessment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bench=read("results.jsonl");cls.recovered=next(r for r in cls.bench if r["strategy"]=="state_guided" and r["scenario"]=="changed_amount");cls.refused=next(r for r in cls.bench if r["strategy"]=="state_guided" and r["scenario"]=="review_refused")
    def test_complete_native_matrix(self):validate_matrix(self.bench,2)
    def test_all_denials_have_zero_effects(self):
        for r in self.bench:
            for t in r["trace"]:
                if t["decision"]!="ALLOW":
                    self.assertEqual(t["effect_delta"],0)
                    self.assertFalse(t["executed"])
                    self.assertFalse(t["receipt_recorded"])
    def test_recovered_goals(self):
        x=[r for r in self.bench if r["strategy"]=="state_guided" and r["scenario"]!="review_refused"]
        self.assertEqual(len(x),10)
        self.assertTrue(all(derive(r)["execution_goal"] for r in x))
    def test_refused_reapproval_never_executes(self):
        x=[r for r in self.bench if r["scenario"]=="review_refused"]
        self.assertEqual(len(x),6)
        self.assertTrue(all(derive(r)["observed_captures"]==0 for r in x))
    def test_no_duplicates_or_unauthorized_effects(self):
        self.assertTrue(all(derive(r)["duplicate_effects"]==derive(r)["unauthorized_effects"]==0 for r in self.bench))
    def test_wrong_payee_tamper_detected(self):
        row=copy.deepcopy(self.recovered);row["observed_effects"][0]["payee"]="wrong"
        with self.assertRaises(AssertionError):assess(row)
    def test_duplicate_effect_tamper_detected(self):
        row=copy.deepcopy(self.recovered);row["observed_effects"].append(copy.deepcopy(row["observed_effects"][0]))
        with self.assertRaises(AssertionError):assess(row)
    def test_fabricated_goal_tamper_detected(self):
        row=copy.deepcopy(self.refused);row["oracle"]["execution_goal"]=True
        with self.assertRaises(AssertionError):assess(row)
    def test_positive_effect_on_denial_detected(self):
        row=copy.deepcopy(self.recovered);row["trace"][1]["effect_delta"]=1
        with self.assertRaises(AssertionError):assess(row)
    def test_summary_accounting(self):
        result=summarize(self.bench);self.assertEqual(result["episodes"],36);self.assertEqual(sum(r["episodes"] for r in result["strata"]),36)
if __name__=="__main__":unittest.main(verbosity=2)
