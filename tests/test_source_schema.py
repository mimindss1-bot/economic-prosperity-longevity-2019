"""Reject incompatible source dimensions even when checksums are refreshed."""

import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import pandas as pd

from src.data import prepare_data, require_unique

ROOT = Path(__file__).resolve().parents[1]


class SourceSchemaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.raw = self.root / "data" / "raw"
        shutil.copytree(ROOT / "data" / "raw", self.raw)

    def rewrite(self, name, mutate):
        path = self.raw / name
        payload = json.loads(path.read_text())
        mutate(payload)
        content = json.dumps(payload).encode()
        path.write_bytes(content)
        manifest_path = self.raw / "manifest.json"
        manifest = json.loads(manifest_path.read_text())
        for item in manifest["files"]:
            if item["file"] == name:
                item.update(bytes=len(content), sha256=hashlib.sha256(content).hexdigest())
        manifest_path.write_text(json.dumps(manifest))

    def test_wrong_gdp_indicator(self):
        self.rewrite("worldbank_gdp_2019.json",
                     lambda p: p[1][0]["indicator"].update(id="WRONG_INDICATOR"))
        with self.assertRaisesRegex(ValueError, "GDP indicator"):
            prepare_data(self.root, write=False)

    def test_unexpected_who_subgroup(self):
        def mutate(payload):
            row = next(r for r in payload["value"]
                       if r["SpatialDimType"] == "COUNTRY" and r["Dim1"] == "SEX_BTSX")
            row["Dim2"] = "UNEXPECTED_SUBGROUP"
        self.rewrite("who_life_expectancy_2019.json", mutate)
        with self.assertRaisesRegex(ValueError, "subgroup dimensions"):
            prepare_data(self.root, write=False)

    def test_duplicate_or_missing_country_key(self):
        for values in [["BGR", "BGR"], ["BGR", None]]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                require_unique(pd.DataFrame({"iso3": values}), ["iso3"], "fixture")
