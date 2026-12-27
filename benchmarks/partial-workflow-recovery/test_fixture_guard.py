"""Offline regression controls for the fail-closed native fixture preflight."""
import unittest, subprocess, sys
from unittest.mock import patch
from pathlib import Path
import fixture_guard as g

class GuardTests(unittest.TestCase):
    def test_strict_local(self):
        value="postgresql://agent@127.0.0.1:18805/aigov_fixture_test"
        self.assertEqual(g.validate_database_url(value),value)
    def test_reject_unsafe_urls(self):
        for v in ("postgresql://agent@remote:18805/aigov_fixture_test",
                  "postgresql://agent@127.0.0.1:18805/postgres",
                  "postgresql://agent@127.0.0.1/aigov_fixture_test",
                  "postgresql://agent@127.0.0.1:18805/aigov_fixture_test?host=remote",
                  "postgresql://agent@127.0.0.1:18805/aigov_fixture_test#frag",
                  "postgresql://agent@127.0.0.1,remote:18805/aigov_fixture_test",
                  "postgresql://agent@127.0.0.1:18805/aigov_fixture_test?options=-c",
                  "postgresql://agent@127.0.0.1:0/aigov_fixture_test",
                  "postgresql://agent:password@127.0.0.1:18805/aigov_fixture_test",
                  "postgresql://agent@127.0.0.1:99999/aigov_fixture_test",
                  "postgresql://agent@127.0.0.1:18805/aigov_fixture_test%3fhost=remote"):
            with self.subTest(v=v), self.assertRaises(ValueError):g.validate_database_url(v)
    def test_reject_optimized_python(self):
        result=subprocess.run([sys.executable,"-B","-O","-c","import fixture_guard; fixture_guard.require_unoptimized()"],cwd=Path(__file__).parent,capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn("without -O",result.stderr)
    def test_reject_wrong_binary(self):
        with self.assertRaises(ValueError):
            g.verify_artifacts(Path(__file__),Path(__file__))
    def test_reject_wrong_wheel(self):
        with patch.object(g,"CORE_BINARY_SHA",g.hashlib.sha256(Path(__file__).read_bytes()).hexdigest()), self.assertRaises(ValueError):
            g.verify_artifacts(Path(__file__),Path(__file__))

if __name__=="__main__":unittest.main()
