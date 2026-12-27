"""Offline regression checks for the exact published-runtime routing guide."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
CORE = "b5c898ec5218e21e39a0e42031c149a6f3a33e9d"
BINARY = "1e22e22af1af6a5fcbd91b9b0c2cec72db2beb8570801353444b49a4990606c9"
WHEEL = "1fd76e29a0939eba7ef600a7da6c5d57838634b799087f737863550e4b25302f"
ARCHIVE = "7739cb1479321c46a2e917a70e7c5353dde493d4fcdf0b4b587405719fbead2f"
CURRENT = {
    2: "developer-tools/bruno/README.md",
    3: "examples/postman/README.md",
    4: "example-prefect-core-gate.tar.gz",
    5: "example-hatchet-core-gate.tar.gz",
    6: "examples/litellm-router/README.md",
    7: "benchmarks/partial-workflow-recovery/README.md",
    8: "example-openhands-reviewed-file.tar.gz",
    9: "example-haystack-core.tar.gz",
    10: "example-bfcl-native-dispatcher.tar.gz",
    11: "example-a2a-proposal-boundary.tar.gz",
    12: "example-strands-reviewed-ticket.tar.gz",
    13: "example-mastra-core-gate.tar.gz",
}


class DownloadRoutes(unittest.TestCase):
    def test_exact_recorded_pins(self):
        rows = json.loads((ROOT / "pending-integrations.json").read_text())["entries"]
        self.assertEqual([row["number"] for row in rows], list(range(1, 14)))
        guide = (ROOT / "DOWNLOAD-AND-REPRODUCE.md").read_text()
        self.assertIn(ARCHIVE, guide)
        for number, name in CURRENT.items():
            with self.subTest(reference=number):
                path = ROOT / name
                if name.endswith(".tar.gz"):
                    with tarfile.open(path) as archive:
                        readmes = [m for m in archive if m.isfile() and m.name.endswith("README.md")]
                        self.assertEqual(len(readmes), 1)
                        text = archive.extractfile(readmes[0]).read().decode()
                else:
                    text = path.read_text()
                self.assertIn(CORE, text)
                self.assertIn(BINARY, text)
                if number != 3:  # Newman uses only the native executable.
                    self.assertIn(WHEEL, text)
                self.assertIn(f"[#{number}]", guide)
                pin = next(f for f in rows[number - 1]["files"] if f["path"] == name)
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), pin["sha256"])

    def test_legacy_pin_is_not_relabelled(self):
        historical = (ROOT / "AGENT_RUNTIME_REFERENCES.md").read_text()
        guide = (ROOT / "DOWNLOAD-AND-REPRODUCE.md").read_text()
        for value in ("b4c6991690a652083f5746e98d71a42949ee5ac5",
                      "3cd9f24e9da765b62afad8cd6e54598f3d9a39039fa82cc504d1070987235f7b"):
            self.assertIn(value, historical)
            self.assertIn(value, guide)
        self.assertNotIn(BINARY, historical)
        self.assertIn("Different historical Core build", guide)
        self.assertIn("New revalidated variant", guide)
        self.assertIn("AGENT_RUNTIME_REVALIDATED.md", guide)
        self.assertIn("HTTP 404", guide)

    def test_helper_pins_and_tamper_fail_closed(self):
        script = ROOT / "get-core-snapshot.sh"
        for value in (ARCHIVE, BINARY, WHEEL):
            self.assertIn(value, script.read_text())
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad = root / "bad.tar.gz"
            bad.write_bytes(b"not the verified archive")
            result = subprocess.run(
                ["bash", str(script), "--parent", str(root), "--archive", str(bad)],
                capture_output=True, text=True, timeout=15, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertEqual(list(root.iterdir()), [bad])
            self.assertIn("FAILED", result.stderr)


if __name__ == "__main__":
    unittest.main()
