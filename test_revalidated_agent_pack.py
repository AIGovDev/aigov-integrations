"""Static checks of the additive b5c898ec agent-pack reproduction variants."""

import hashlib
import pathlib
import tarfile
import unittest

import integration_integrity

ROOT = pathlib.Path(__file__).resolve().parent
PINS = {
    "agent-ref-sdk-tools-b5c898ec.tar.gz": "2f8dfec5087d6aca5a0f45bde956dd7d1dde9e61299c8e8b1fbc008467ab14a6",
    "agent-ref-lang-frameworks-b5c898ec.tar.gz": "379c467fc67a557a094321c6b4acf943e7929935073523d7b7123c3d0d39efad",
    "agent-ref-pydantic-vercel-b5c898ec.tar.gz": "5a49165fbc8a1422a73a6b068228a749b56c4957205bdd4567e4ad1e689daf7d",
    "agent-ref-promptfoo-b5c898ec.tar.gz": "8569b68b86292e6f677a92951d901c5824ca89240e917814f4191e6b4d2c34ec",
    "agent-ref-crew-nemo-b5c898ec.tar.gz": "dc4e920fc7a30e0ef4d2cb53e9b9cd1103278123d8fa257ebd78cc6749701544",
    "agent-ref-observers-sdk-b5c898ec.tar.gz": "c1838d429d162f229cfa3016dd2b34245d239c1cd6a3032bea0f4cc2ea69963a",
}
RUNTIME_PINS = (
    "b5c898ec5218e21e39a0e42031c149a6f3a33e9d",
    "1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9",
    "1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f",
)


class RevalidatedAgentPack(unittest.TestCase):
    def test_six_additive_archives(self):
        guide = (ROOT / "AGENT_RUNTIME_REVALIDATED.md").read_text()
        total = 0
        for archive, digest in PINS.items():
            with self.subTest(archive=archive):
                path = ROOT / archive
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
                self.assertIn(archive, guide)
                self.assertIn(digest, guide)
                files, checks, license_found = integration_integrity.archive_check(ROOT, archive)
                self.assertTrue(license_found)
                self.assertGreater(files, checks)
                total += checks
                with tarfile.open(path) as tar:
                    payload = [tar.extractfile(m).read() for m in tar if m.isfile()]
                for pin in RUNTIME_PINS:
                    self.assertTrue(any(pin.encode() in p for p in payload))
        self.assertEqual(total, 104)

    def test_shared_fixture_is_byte_identical(self):
        def read_reference(name):
            # The archives are checked by archive_check separately before
            # any native execution; here only their bounded bytes are read.
            integration_integrity.archive_check(ROOT, name)
            with tarfile.open(ROOT / name) as archive:
                return {
                    m.name: archive.extractfile(m).read()
                    for m in archive if m.isfile() and m.name.startswith("reference/")
                }
        pydantic = read_reference("agent-ref-pydantic-vercel-b5c898ec.tar.gz")
        observer = read_reference("agent-ref-observers-sdk-b5c898ec.tar.gz")
        self.assertTrue(pydantic)
        self.assertEqual(pydantic, observer)


if __name__ == "__main__":
    unittest.main()
