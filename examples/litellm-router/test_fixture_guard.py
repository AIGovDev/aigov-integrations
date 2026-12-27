# SPDX-License-Identifier: AGPL-3.0-only
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fixture_guard import db_target, validate_db, verify_digest, CORE_SHA256, SDK_SHA256, check_runtime

GOOD="postgresql://fixture:synthetic@127.0.0.1:29999/aigov_fixture_demo"

class FixtureGuardTests(unittest.TestCase):
    def test_literal_fixture(self):
        self.assertEqual(db_target(GOOD), ("127.0.0.1",29999,"aigov_fixture_demo"))
    def test_malformed_and_nonlocal(self):
        for value in (GOOD.replace("127.0.0.1","example.test"), GOOD.replace("127.0.0.1","localhost"),
                      GOOD.replace(":29999",""), GOOD.replace("29999","65536"), GOOD.replace("postgresql:","http:"),
                      GOOD.replace("aigov_fixture_demo","postgres"), GOOD+"?host=example.test",
                      GOOD+"#fragment", GOOD.replace("fixture:","fixture%3A"),
                      GOOD.replace("@127.0.0.1","@evil.test,127.0.0.1"), GOOD+"\n"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                db_target(value)
    def test_explicit_opt_in(self):
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(ValueError):
            validate_db(GOOD, confirmed=False)
    def test_environment_override(self):
        with patch.dict(os.environ, {"PGSERVICE":"external"}, clear=True), self.assertRaises(ValueError):
            validate_db(GOOD, confirmed=True)
    def test_distinct_databases(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                validate_db(GOOD.replace("fixture:synthetic","other:synthetic"), confirmed=True, separate_from=GOOD)
            self.assertNotEqual(validate_db(GOOD+"2", confirmed=True, separate_from=GOOD), db_target(GOOD))
    def test_digest_mismatch(self):
        with tempfile.TemporaryDirectory() as work:
            path=Path(work)/"fake"
            path.write_bytes(b"not the approved build")
            for digest in (CORE_SHA256, SDK_SHA256):
                with self.assertRaises(ValueError):
                    verify_digest(path,digest)
            with self.assertRaises(ValueError):
                check_runtime(path,path,{})

if __name__ == "__main__":
    unittest.main()
