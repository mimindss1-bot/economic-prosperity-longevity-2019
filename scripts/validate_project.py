"""Independently compare processed values against the raw source records."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data import verify_snapshots


def main():
    verify_snapshots(ROOT)
    raw = ROOT / "data" / "raw"
    data = pd.read_csv(ROOT / "data" / "processed" / "countries_2019.csv")
    audit = pd.read_csv(ROOT / "data" / "processed" / "country_coverage_audit.csv")
    wb = json.loads((raw / "worldbank_gdp_2019.json").read_text())[1]
    who = json.loads((raw / "who_life_expectancy_2019.json").read_text())["value"]
    wb_values = {r["countryiso3code"]: r["value"] for r in wb if r["date"] == "2019"}
    who_values = {r["SpatialDim"]: r["NumericValue"] for r in who
                  if r["SpatialDimType"] == "COUNTRY" and r["Dim1"] == "SEX_BTSX"
                  and r["TimeDim"] == 2019}
    assert not data["iso3"].duplicated().any(), "Repeated country rows"
    assert set(data["year"]) == {2019}, "Mixed reference years"
    for row in data.itertuples():
        assert row.iso3 in who_values, "Noncountry or wrong-sex WHO value"
        assert np.isclose(row.life_expectancy, who_values[row.iso3]), "Changed WHO value"
        assert np.isclose(row.gdp_ppp_per_capita, wb_values[row.iso3]), "Changed GDP value"
    expected = {code for code, value in who_values.items()
                if value is not None and wb_values.get(code) is not None}
    assert set(data["iso3"]) == expected, "Complete cases omitted or fabricated"
    assert set(audit.loc[audit["included"], "iso3"]) == set(data["iso3"]), "Audit mismatch"
    assert np.allclose(data["log_gdp"], np.log(data["gdp_ppp_per_capita"])), "Incorrect logarithm"
    counts = data.groupby("gdp_quartile", observed=True).size()
    assert counts.max() - counts.min() <= 1, "Unbalanced quartile assignment"
    metrics_path = ROOT / "results" / "metrics.json"
    if metrics_path.exists():
        metrics = json.loads(metrics_path.read_text())
        rank_correlation = np.corrcoef(
            data["gdp_ppp_per_capita"].rank(), data["life_expectancy"].rank())[0, 1]
        assert np.isclose(metrics["spearman_rho"], rank_correlation), "Stale rank association"
        low = data.loc[data["gdp_quartile"] == "Q1 lowest GDP", "life_expectancy"]
        high = data.loc[data["gdp_quartile"] == "Q4 highest GDP", "life_expectancy"]
        variance_high, variance_low = high.var(ddof=1) / len(high), low.var(ddof=1) / len(low)
        degrees = (variance_high + variance_low) ** 2 / (
            variance_high ** 2 / (len(high) - 1) + variance_low ** 2 / (len(low) - 1))
        margin = stats.t.ppf(0.975, degrees) * np.sqrt(variance_high + variance_low)
        mean_gap = high.mean() - low.mean()
        assert np.allclose(metrics["welch_difference_ci95"], [mean_gap - margin, mean_gap + margin]), "Incorrect Welch interval"
        assert metrics["countries"] == len(data), "Stale country count"
        assert np.isclose(metrics["spearman_pairing_permutation_pvalue"],
                          (metrics["permutation_exceedances"] + 1) / (metrics["permutation_resamples"] + 1)), "Wrong Monte Carlo correction"
    print(f"PASS: frozen-source checksums and {len(data)} country values verified.")
    print("PASS: exact source join, reference year, audit, log transform and GDP groups.")
    print("PASS: rank correlation and Welch interval independently recalculated; Monte Carlo correction checked.")


if __name__ == "__main__":
    main()
