"""Saved report checks reject stale results and failed execution artifacts."""

from pathlib import Path
import tempfile
import unittest

import nbformat as nbf

from src.notebook_checks import execution_fingerprint, validate_execution


class NotebookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "src").mkdir()
        (self.root / "src/example.py").write_text("value = 1\n")
        (self.root / "data/raw").mkdir(parents=True)
        (self.root / "data/raw/manifest.json").write_text("{}")
        self.nb = nbf.v4.new_notebook(cells=[nbf.v4.new_code_cell("1 + 1", execution_count=1)])
        self.nb.metadata["project_execution"] = {
            "source_sha256": execution_fingerprint(self.nb, self.root)
        }

    def check(self):
        return validate_execution(self.nb, self.root, expected_figures=0)

    def test_completed_notebook(self):
        self.assertEqual(self.check()["code_cells"], 1)

    def test_changed_module_invalidates_outputs(self):
        (self.root / "src/example.py").write_text("value = 2\n")
        with self.assertRaisesRegex(ValueError, "stale"):
            self.check()

    def test_unexecuted_cell(self):
        self.nb.cells[0].execution_count = None
        with self.assertRaisesRegex(ValueError, "sequential"):
            self.check()

    def test_error_output(self):
        self.nb.cells[0].outputs = [nbf.v4.new_output(
            "error", ename="ValueError", evalue="failure", traceback=[])]
        with self.assertRaisesRegex(ValueError, "error outputs"):
            self.check()
