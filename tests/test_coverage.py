"""Coverage denominators exclude directory entities without WHO outcomes."""

import unittest

import pandas as pd

from src.data import summarize_who_coverage


class CoverageTests(unittest.TestCase):
    def test_denominator_and_missing_gdp(self):
        audit = pd.DataFrame({
            "iso3": ["AAA", "BBB", "CCC", "DDD"],
            "who_region": ["Region A", "Region A", "Region B", None],
            "life_expectancy": [60, 70, 80, None],
            "included": [True, False, True, False],
        })
        result = summarize_who_coverage(audit).set_index("who_region")
        self.assertEqual(result["who_countries"].sum(), 3)
        self.assertEqual(result.loc["Region A", "missing_gdp_countries"], 1)
        self.assertEqual(result.loc["Region A", "included_percent"], 50)
        self.assertEqual(result.loc["Region B", "included_percent"], 100)
