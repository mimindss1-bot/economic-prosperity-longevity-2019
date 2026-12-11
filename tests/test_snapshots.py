"""Fault injection for missing, duplicated and modified source snapshots."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from src.data import SNAPSHOT_FILES, verify_snapshots


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.raw = self.root / "data" / "raw"
        self.raw.mkdir(parents=True)
        content = b"{}\n"
        self.manifest = {"files": []}
        for name in sorted(SNAPSHOT_FILES):
            (self.raw / name).write_bytes(content)
            self.manifest["files"].append({
                "file": name, "bytes": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
            })

    def verify(self):
        (self.raw / "manifest.json").write_text(json.dumps(self.manifest))
        return verify_snapshots(self.root)

    def test_complete_manifest(self):
        self.assertEqual(self.verify(), self.manifest)

    def test_missing_and_duplicate_entries(self):
        original = self.manifest["files"][:]
        for entries in [original[:-1], [original[0]] * len(original)]:
            with self.subTest(entries=entries):
                self.manifest["files"] = entries
                with self.assertRaisesRegex(ValueError, "exactly once"):
                    self.verify()

    def test_wrong_byte_count(self):
        self.manifest["files"][0]["bytes"] += 1
        with self.assertRaisesRegex(ValueError, "byte count"):
            self.verify()

    def test_same_size_corruption(self):
        (self.raw / self.manifest["files"][0]["file"]).write_bytes(b"[]\n")
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.verify()
