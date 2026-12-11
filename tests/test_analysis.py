"""Known analytical examples and invalid inputs for statistical helpers."""

import unittest

import numpy as np
from scipy import stats

from src.analysis import fit_line, permutation_rank_test, require_resamples


class AnalysisTests(unittest.TestCase):
    def test_exact_line(self):
        fitted = fit_line([1, 2, 3, 4], [7, 9, 11, 13])
        self.assertAlmostEqual(fitted["intercept"], 5)
        self.assertAlmostEqual(fitted["slope"], 2)
        self.assertAlmostEqual(fitted["r_squared"], 1)
        np.testing.assert_allclose(fitted["residuals"], 0, atol=1e-12)

    def test_invalid_pairs(self):
        examples = [([1], [2]), ([1, 2], [1]), ([1, 1], [1, 2]),
                    ([1, 2], [3, 3]), ([1, np.inf], [1, 2]),
                    ([[1, 2]], [[3, 4]])]
        for x, y in examples:
            with self.subTest(x=x, y=y), self.assertRaises(ValueError):
                fit_line(x, y)

    def test_resample_counts(self):
        for invalid in [0, -1, 1.5, True]:
            with self.subTest(value=invalid), self.assertRaises(ValueError):
                require_resamples(invalid, "count")

    def test_rank_ties_and_reproducibility(self):
        x, y = [1, 2, 3, 4, 5], [2, 2, 4, 3, 5]
        first = permutation_rank_test(x, y, np.random.default_rng(42), 99)
        second = permutation_rank_test(x, y, np.random.default_rng(42), 99)
        self.assertEqual(first, second)
        self.assertAlmostEqual(first[0], stats.spearmanr(x, y).statistic)
        self.assertGreaterEqual(first[1], 0.01)
        self.assertLessEqual(first[1], 1)
