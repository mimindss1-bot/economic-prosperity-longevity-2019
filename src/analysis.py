"""Descriptive statistics and explicitly exploratory reference inference."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

SEED = 20261211


def require_resamples(value, name):
    """Reject invalid resampling counts before expensive numerical work."""
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or value < 1:
        raise ValueError(f"{name} must be a positive integer")


def paired_values(x, y):
    """Require equally sized, finite vectors with variation in both inputs."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.ndim != 1 or y.ndim != 1 or x.shape != y.shape or len(x) < 2:
        raise ValueError("Expected equally sized one-dimensional paired vectors")
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Paired vectors must contain only finite values")
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        raise ValueError("Both paired vectors must vary")
    return x, y


def fit_line(x, y):
    """Ordinary least squares with an intercept; no causal interpretation."""
    x, y = paired_values(x, y)
    design = np.column_stack([np.ones(len(x)), x])
    coefficients, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank != 2:
        raise ValueError("The explanatory variable is constant")
    fitted = design @ coefficients
    residuals = y - fitted
    r_squared = 1 - np.sum(residuals ** 2) / np.sum((y - y.mean()) ** 2)
    return {"intercept": float(coefficients[0]), "slope": float(coefficients[1]),
            "r_squared": float(r_squared), "fitted": fitted, "residuals": residuals}


def permutation_rank_test(x, y, rng, n_resamples):
    """Two-sided rank-pairing test under independent exchangeable countries.

    A plus-one Monte Carlo correction prevents zero p-values. Regional
    dependence makes this an illustrative reference test, not design-based
    evidence from a randomized country sample.
    """
    require_resamples(n_resamples, "n_resamples")
    x, y = paired_values(x, y)
    rx = stats.rankdata(x) - (len(x) + 1) / 2
    ry = stats.rankdata(y) - (len(y) + 1) / 2
    scale = np.linalg.norm(rx) * np.linalg.norm(ry)
    observed = float(np.dot(rx, ry) / scale)
    extreme = 0
    for _ in range(n_resamples):
        permuted = float(np.dot(rx, rng.permutation(ry)) / scale)
        extreme += abs(permuted) >= abs(observed) - 1e-12
    return observed, (extreme + 1) / (n_resamples + 1), int(extreme)


def compute_analysis(countries, root: Path | None = None,
                     n_bootstrap=2000, n_permutations=9999, seed=SEED):
    """Compute reproducible estimates and return metrics, tables, and fit data."""
    require_resamples(n_bootstrap, "n_bootstrap")
    require_resamples(n_permutations, "n_permutations")
    data = countries.copy()
    x = data["gdp_ppp_per_capita"].to_numpy(dtype=float)
    lx = data["log_gdp"].to_numpy(dtype=float)
    y = data["life_expectancy"].to_numpy(dtype=float)
    if len(data) < 20 or not np.isfinite(np.column_stack([x, lx, y])).all():
        raise ValueError("Insufficient or nonfinite complete country data")
    if np.any(x <= 0) or not np.allclose(lx, np.log(x)):
        raise ValueError("GDP must be positive and log_gdp must be its natural logarithm")
    if data["iso3"].isna().any() or data["iso3"].duplicated().any():
        raise ValueError("Analysis requires one nonmissing row per country")
    raw_fit, log_fit = fit_line(x, y), fit_line(lx, y)
    data["fitted_life_expectancy"] = log_fit["fitted"]
    data["residual_years"] = log_fit["residuals"]
    rng_permutation = np.random.default_rng(seed)
    rho, p_permutation, exceedances = permutation_rank_test(
        x, y, rng_permutation, n_permutations)

    # Resample whole country pairs. GDP and life expectancy must stay paired.
    rng_bootstrap = np.random.default_rng(seed + 1)
    bootstrap_rows = []
    for _ in range(n_bootstrap):
        indices = rng_bootstrap.integers(0, len(data), len(data))
        boot_rho = float(stats.spearmanr(x[indices], y[indices]).statistic)
        boot_slope = fit_line(lx[indices], y[indices])["slope"]
        bootstrap_rows.append((boot_rho, boot_slope * np.log(2)))
    bootstrap = pd.DataFrame(bootstrap_rows, columns=["spearman_rho", "years_per_gdp_doubling"])

    group_summary = data.groupby("gdp_quartile", observed=True).agg(
        countries=("iso3", "size"),
        gdp_min=("gdp_ppp_per_capita", "min"),
        gdp_max=("gdp_ppp_per_capita", "max"),
        mean_life_expectancy=("life_expectancy", "mean"),
        median_life_expectancy=("life_expectancy", "median"),
        std_life_expectancy=("life_expectancy", "std"),
    ).reset_index()
    low = data.loc[data["gdp_quartile"] == "Q1 lowest GDP", "life_expectancy"].to_numpy()
    high = data.loc[data["gdp_quartile"] == "Q4 highest GDP", "life_expectancy"].to_numpy()
    welch = stats.ttest_ind(high, low, equal_var=False, alternative="two-sided")
    welch_ci = welch.confidence_interval(confidence_level=0.95)

    region_rows = []
    for region, group in data.groupby("who_region", observed=True):
        region_rows.append({
            "who_region": region, "countries": len(group),
            "spearman_rho": float(stats.spearmanr(group["gdp_ppp_per_capita"], group["life_expectancy"]).statistic),
            "median_gdp": float(group["gdp_ppp_per_capita"].median()),
            "median_life_expectancy": float(group["life_expectancy"].median()),
        })
    regions = pd.DataFrame(region_rows)

    centered_log_gdp = data["log_gdp"] - data.groupby("who_region")["log_gdp"].transform("mean")
    centered_life = data["life_expectancy"] - data.groupby("who_region")["life_expectancy"].transform("mean")
    within_slope = float(np.dot(centered_log_gdp, centered_life) / np.dot(centered_log_gdp, centered_log_gdp))

    leave_one_out = pd.DataFrame([
        {"omitted_iso3": data.iloc[i]["iso3"], "omitted_country": data.iloc[i]["country"],
         "spearman_rho": float(stats.spearmanr(np.delete(x, i), np.delete(y, i)).statistic)}
        for i in range(len(data))
    ])
    lower_gdp, upper_gdp = np.quantile(x, [0.01, 0.99])
    trimmed = data[data["gdp_ppp_per_capita"].between(lower_gdp, upper_gdp)]
    trimmed_rho = float(stats.spearmanr(trimmed["gdp_ppp_per_capita"], trimmed["life_expectancy"]).statistic)
    without_caf = data[data["iso3"] != "CAF"]
    without_caf_rho = float(stats.spearmanr(without_caf["gdp_ppp_per_capita"], without_caf["life_expectancy"]).statistic)
    sensitivity = pd.DataFrame([
        {"check": "All included countries", "countries": len(data), "spearman_rho": rho},
        {"check": "GDP tails outside 1st/99th percentiles omitted", "countries": len(trimmed), "spearman_rho": trimmed_rho},
        {"check": "Central African Republic omitted", "countries": len(without_caf), "spearman_rho": without_caf_rho},
    ])

    bulgaria = data.loc[data["iso3"] == "BGR"].iloc[0]
    peers = data[data["iso3"] != "BGR"].copy()
    peers["log_gdp_distance_from_bulgaria"] = abs(peers["log_gdp"] - bulgaria["log_gdp"])
    peers = peers.nsmallest(5, "log_gdp_distance_from_bulgaria")
    bulgaria_peers = pd.concat([data[data["iso3"] == "BGR"], peers], ignore_index=True)

    metrics = {
        "year": 2019, "countries": len(data), "seed": seed,
        "bootstrap_resamples": n_bootstrap, "permutation_resamples": n_permutations,
        "spearman_rho": rho,
        "spearman_bootstrap_ci95": bootstrap["spearman_rho"].quantile([0.025, 0.975]).tolist(),
        "spearman_pairing_permutation_pvalue": p_permutation,
        "permutation_exceedances": exceedances,
        "permutation_pvalue_resolution": 1 / (n_permutations + 1),
        "pearson_raw_gdp": float(stats.pearsonr(x, y).statistic),
        "pearson_log_gdp": float(stats.pearsonr(lx, y).statistic),
        "raw_linear_r_squared": raw_fit["r_squared"],
        "log_linear_r_squared": log_fit["r_squared"],
        "log_linear_intercept": log_fit["intercept"],
        "log_linear_slope": log_fit["slope"],
        "years_per_gdp_doubling": log_fit["slope"] * float(np.log(2)),
        "doubling_bootstrap_ci95": bootstrap["years_per_gdp_doubling"].quantile([0.025, 0.975]).tolist(),
        "within_region_years_per_doubling": within_slope * float(np.log(2)),
        "quartile_low_n": len(low), "quartile_high_n": len(high),
        "quartile_low_mean": float(low.mean()), "quartile_high_mean": float(high.mean()),
        "quartile_mean_difference_years": float(high.mean() - low.mean()),
        "welch_t_statistic": float(welch.statistic), "welch_df": float(welch.df),
        "welch_pvalue": float(welch.pvalue),
        "welch_difference_ci95": [float(welch_ci.low), float(welch_ci.high)],
        "leave_one_out_rho_min": float(leave_one_out["spearman_rho"].min()),
        "leave_one_out_rho_max": float(leave_one_out["spearman_rho"].max()),
        "bulgaria_gdp_ppp_per_capita": float(bulgaria["gdp_ppp_per_capita"]),
        "bulgaria_life_expectancy": float(bulgaria["life_expectancy"]),
        "bulgaria_fitted_life_expectancy": float(bulgaria["fitted_life_expectancy"]),
        "bulgaria_residual_years": float(bulgaria["residual_years"]),
    }
    tables = {
        "quartile_summary": group_summary,
        "regional_summary": regions,
        "bootstrap_estimates": bootstrap,
        "leave_one_country_out": leave_one_out,
        "sensitivity_checks": sensitivity,
        "country_model_residuals": data.sort_values("residual_years"),
        "bulgaria_and_gdp_peers": bulgaria_peers,
    }
    if root is not None:
        output = root / "results"
        (output / "tables").mkdir(parents=True, exist_ok=True)
        for name, table in tables.items():
            table.to_csv(output / "tables" / f"{name}.csv", index=False)
        (output / "metrics.json").write_text(json.dumps(metrics, indent=2, allow_nan=False) + "\n")
    return metrics, tables, data
