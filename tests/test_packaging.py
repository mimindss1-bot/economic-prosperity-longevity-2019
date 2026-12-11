"""Verify archive contents and detect edits after packaging."""

from pathlib import Path
import tempfile
import unittest
import zipfile

from scripts.package_project import PREFIX, create_archive, verify_archive


class PackagingTests(unittest.TestCase):
    def test_roundtrip_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("Original project text\n")
            archive = root / "project.zip"
            self.assertEqual(create_archive(root, ["README.md"], archive, "example"), 1)
            self.assertEqual(verify_archive(archive), 1)
            with zipfile.ZipFile(archive) as source:
                entries = {name: source.read(name) for name in source.namelist()}
            entries[PREFIX + "README.md"] = b"Modified project text\n"
            with zipfile.ZipFile(archive, "w") as target:
                for name, content in entries.items():
                    target.writestr(name, content)
            with self.assertRaisesRegex(ValueError, "checksum"):
                verify_archive(archive)
