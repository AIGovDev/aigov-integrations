"""Static test: validate new reference archives and exact published snapshot pins."""
import hashlib
from pathlib import Path
import tarfile
import unittest
import integration_integrity

ROOT = Path(__file__).resolve().parent
PINS = {
    'agent-ref-duckdb-b5c898ec.tar.gz': ('339b00600d8a8c7ace846af126ef926d7bd6d3166c8ffb55429ff9a4f14e5a4d', 16, 17),
    'example-celery-native-core-gate.tar.gz': ('041e38a417e2fac8a31fc9d973f50960a6148c1b020b8a223a45ba51eae5f239', 14, 15),
    'example-pyarrow-core-gate-b5c898ec.tar.gz': ('76f58632ad27333cf1de4303645b84bb2f7d8e2897232814a1e002037c6b4cb3', 11, 12),
    'example-qdrant-core-local.tar.gz': ('4a7247826a826d40cc9468e271455548338e8c97ca43f2750c3f49dd308942d1', 11, 12),
    'flyte-reference-b5c898ec.tar.gz': ('3bc87d4d0d7d019dfbf3d555fc234e76f347a82db409f2ac3cfc96a3aecc434f', 15, 16),
}
RUNTIME_PINS = (
    b"b5c898ec5218e21e39a0e42031c149a6f3a33e9d",
    b"1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9",
    b"1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f",
)


class DataWorkflowReferences(unittest.TestCase):
    def test_exact_five_archives(self):
        self.assertEqual(len(PINS), 5)
        guide = (ROOT / 'DATA_WORKFLOW_REFERENCES.md').read_text()
        for archive, (digest, expected_inner, expected_files) in PINS.items():
            with self.subTest(archive=archive):
                path = ROOT / archive
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
                self.assertIn(archive, guide)
                self.assertIn(digest, guide)
                files, checks, license_found = integration_integrity.archive_check(ROOT, archive)
                self.assertEqual((files, checks, license_found), (expected_files, expected_inner, True))
                with tarfile.open(path) as tar:
                    payload = [tar.extractfile(m).read() for m in tar if m.isfile()]
                for pin in RUNTIME_PINS:
                    self.assertTrue(any(pin in p for p in payload))

    def test_manifest_covers_new_references(self):
        manifest = integration_integrity.manifest_lines((ROOT / 'MANIFEST.sha256').read_bytes())
        for path in (*PINS, 'DATA_WORKFLOW_REFERENCES.md', Path(__file__).name):
            self.assertIn(path, manifest)
            self.assertEqual(manifest[path], hashlib.sha256((ROOT / path).read_bytes()).hexdigest())


if __name__ == '__main__':
    unittest.main()
