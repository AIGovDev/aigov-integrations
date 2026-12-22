import copy
import importlib.util
import json
from pathlib import Path
import unittest

root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("catalog", root / "catalog.py")
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((root / "compatibility.json").read_text())

    def test_valid(self):
        self.assertEqual(catalog.validate(self.data), len(self.data["entries"])+len(self.data["bundled_entries"])+1)

    def test_render_deterministic(self):
        self.assertEqual(catalog.render(self.data), (root / "COMPATIBILITY.md").read_text())

    def check_rejected(self, edit):
        data = copy.deepcopy(self.data)
        edit(data["entries"])
        with self.assertRaises((ValueError, TypeError)):
            catalog.validate(data)

    def test_duplicate(self):
        self.check_rejected(lambda rows: rows.append(copy.deepcopy(rows[0])))

    def test_branch_instead_of_exact_commit(self):
        self.check_rejected(lambda rows: rows[0].update(commit="main"))

    def test_private(self):
        self.check_rejected(lambda rows: rows[0].update(reference_visibility="private"))

    def test_production_claim(self):
        self.check_rejected(lambda rows: rows[0].update(production_tested=True))

    def test_wrong_source_reference(self):
        self.check_rejected(lambda rows: rows[0]["evidence"][0].update(url="https://github.com/AIGovDev/aigov-inspect/blob/main/README.md"))

    def test_invalid_source_hash(self):
        self.check_rejected(lambda rows: rows[0]["source_files"][0].update(blob_sha=""))

    def test_missing_results(self):
        self.check_rejected(lambda rows: rows[0].update(evidence=rows[0]["evidence"][:1]))

    def test_upstream_status_without_url(self):
        self.check_rejected(lambda rows: rows[0]["upstream_submission"].update(url=None))

    def test_independent_assessment_claim(self):
        self.check_rejected(lambda rows: rows[0].update(independent_evaluation=True))

    def check_bundle_rejected(self, edit):
        data = copy.deepcopy(self.data)
        edit(data["bundled_entries"])
        with self.assertRaises((ValueError, TypeError)):
            catalog.validate(data)

    def test_duplicate_bundle(self):
        self.check_bundle_rejected(lambda rows: rows.append(copy.deepcopy(rows[0])))

    def test_bundle_archive_digest(self):
        self.check_bundle_rejected(lambda rows: rows[0].update(archive_sha256="0" * 64))

    def test_bundle_missing_result(self):
        self.check_bundle_rejected(lambda rows: rows[0].update(result_evidence_path="absent.txt"))

    def test_bundle_license(self):
        self.check_bundle_rejected(lambda rows: rows[0].update(new_code_license="MIT"))

    def test_case_study_separate_number(self):
        self.data['case_study']['point']=28
        with self.assertRaises(ValueError):
            catalog.validate(self.data)

    def test_blocked_diagnostic_not_success(self):
        self.data['blocked_diagnostic']['integrated_core_tests']=1
        with self.assertRaises(ValueError):
            catalog.validate(self.data)

    def test_bool_is_not_valid_test_count(self):
        self.check_rejected(lambda rows: rows[0].update(test_count=True))


if __name__ == "__main__":
    unittest.main()
