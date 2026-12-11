"""Static analytical figures with explicit units, comparisons and attribution."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

REGION_COLORS = {
    "Africa": "#D55E00",
    "Americas": "#0072B2",
    "Eastern Mediterranean": "#CC79A7",
    "Europe": "#009E73",
    "South-East Asia": "#A57C00",
    "Western Pacific": "#6F63A8",
}
BLUE = "#245A81"
ORANGE = "#B84B2D"
SOURCE = "Sources: World Bank WDI and WHO GHO. 2019 observations; snapshots retrieved 11 December 2026."


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.16)
    ax.set_axisbelow(True)


def make_figures(data, audit, metrics, tables, root: Path):
    """Export all figures, close each figure, and return a name-to-path mapping."""
    output = root / "results" / "figures"
    output.mkdir(parents=True, exist_ok=True)
    paths = {}
    settings = {"font.family": "DejaVu Sans", "font.size": 10,
                "axes.titlesize": 12, "axes.labelsize": 10,
                "figure.facecolor": "white", "savefig.facecolor": "white"}

    def save(fig, name):
        path = output / f"{name}.png"
        fig.savefig(path, dpi=180, bbox_inches="tight")
        plt.close(fig)
        paths[name] = path

    with plt.rc_context(settings):
        labels = ["Included: both outcomes", "WHO estimate; GDP missing",
                  "GDP available; WHO estimate absent", "Both outcomes absent"]
        statuses = ["included", "missing_gdp", "missing_who", "missing_both"]
        counts = [int(audit["coverage_status"].eq(s).sum()) for s in statuses]
        fig, ax = plt.subplots(figsize=(11, 4.8))
        bars = ax.barh(labels, counts, color=[BLUE, ORANGE, "#888888", "#B7B7B7"])
        ax.invert_yaxis()
        ax.bar_label(bars, padding=5)
        ax.set_xlim(0, max(counts) * 1.14)
        ax.set_xlabel("Country/economy entities in the World Bank directory")
        ax.set_title("179 country pairs remain after an explicit coverage audit", loc="left", weight="bold", pad=15)
        _style(ax)
        fig.text(0.01, 0.01, "The directory includes territories and small economies outside the available WHO estimate set.\n" + SOURCE,
                 fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0, 0.12, 1, 1))
        save(fig, "01_coverage_audit")

        x = data["gdp_ppp_per_capita"].to_numpy(dtype=float)
        y = data["life_expectancy"].to_numpy(dtype=float)
        grid = np.geomspace(x.min(), x.max(), 250)
        raw_coefficients = np.polyfit(x, y, 1)
        raw_fitted = np.polyval(raw_coefficients, grid)
        log_fitted = metrics["log_linear_intercept"] + metrics["log_linear_slope"] * np.log(grid)
        fig, axes = plt.subplots(1, 2, figsize=(13, 5.7), sharey=True)
        for ax in axes:
            ax.scatter(x, y, color=BLUE, alpha=0.65, s=22)
            ax.set_xlabel("GDP per capita (constant 2021 PPP international $)")
            ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value / 1000:g}k"))
            _style(ax)
        axes[0].plot(grid, raw_fitted, color=ORANGE, linewidth=2)
        axes[0].set_title(f"Raw-GDP linear fit: R² = {metrics['raw_linear_r_squared']:.2f}")
        axes[0].set_ylabel("Life expectancy at birth (years)")
        axes[1].set_xscale("log")
        axes[1].set_xticks([1000, 3000, 10000, 30000, 100000])
        axes[1].xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value / 1000:g}k"))
        axes[1].plot(grid, log_fitted, color=ORANGE, linewidth=2)
        axes[1].set_title(f"Log-GDP linear fit: R² = {metrics['log_linear_r_squared']:.2f}")
        fig.suptitle("The log-GDP form describes the included countries more closely", x=0.04, ha="left", weight="bold", fontsize=14)
        fig.text(0.02, 0.01, "Same countries and outcome in both panels. R² is in-sample descriptive fit, not forecast accuracy.\n" + SOURCE,
                 fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0, 0.12, 1, 0.96))
        save(fig, "02_raw_and_log_comparison")

        fig, ax = plt.subplots(figsize=(11.8, 7.7))
        for region, group in data.groupby("who_region", observed=True):
            ax.scatter(group["gdp_ppp_per_capita"], group["life_expectancy"],
                       color=REGION_COLORS[region], s=34, alpha=0.8,
                       linewidths=0.3, edgecolors="white", label=region)
        ax.plot(grid, log_fitted, color="#333333", linewidth=1.6,
                linestyle="--", label="Descriptive log-GDP fit")
        annotations = {"BGR": (12, -20), "USA": (10, -19), "JPN": (-50, 16),
                       "CAF": (16, -3), "QAT": (-45, -19), "CRI": (-75, 12)}
        for iso3, offset in annotations.items():
            row = data.loc[data["iso3"] == iso3]
            if not row.empty:
                row = row.iloc[0]
                ax.annotate(row["country"], (row["gdp_ppp_per_capita"], row["life_expectancy"]),
                            xytext=offset, textcoords="offset points", fontsize=9,
                            arrowprops={"arrowstyle": "-", "color": "#666666", "lw": 0.7},
                            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 1})
        ax.set_xscale("log")
        ax.set_xticks([1000, 3000, 10000, 30000, 100000])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}"))
        ax.set_xlabel("GDP per capita (constant 2021 PPP international $; logarithmic scale)")
        ax.set_ylabel("Life expectancy at birth (years; both sexes)")
        ax.set_ylim(y.min() - 3, y.max() + 5)
        ax.set_title("Prosperity and longevity are strongly associated, with substantial exceptions", loc="left", weight="bold", pad=29)
        ax.text(0, 1.02, f"2019 | {len(data)} equally weighted countries | Spearman ρ = {metrics['spearman_rho']:.3f}",
                transform=ax.transAxes, color="#555555", fontsize=10)
        ax.legend(loc="lower right", fontsize=8.3, frameon=False)
        _style(ax)
        fig.text(0.02, 0.02, "Each dot is one country. The dashed curve summarizes an association, not a causal effect.\n" + SOURCE,
                 fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0, 0.09, 1, 1))
        save(fig, "03_prosperity_and_longevity")

        quartiles = ["Q1 lowest GDP", "Q2", "Q3", "Q4 highest GDP"]
        values = [data.loc[data["gdp_quartile"] == group, "life_expectancy"].to_numpy() for group in quartiles]
        fig, ax = plt.subplots(figsize=(10.5, 6.2))
        boxes = ax.boxplot(values, patch_artist=True, showfliers=False,
                           medianprops={"color": "#222222", "linewidth": 1.6})
        for patch, color in zip(boxes["boxes"], ["#E8B09C", "#DAD6CB", "#A8C4C8", "#79A8C7"]):
            patch.set_facecolor(color)
        rng = np.random.default_rng(20261211)
        for i, group_values in enumerate(values, 1):
            ax.scatter(i + rng.uniform(-0.15, 0.15, len(group_values)), group_values,
                       color=BLUE, alpha=0.5, s=18, zorder=3)
        ax.set_xticks(range(1, 5), [f"{name}\n(n={len(group_values)})" for name, group_values in zip(quartiles, values)])
        ax.set_xlabel("GDP quartiles defined within the included-country sample")
        ax.set_ylabel("Life expectancy at birth (years)")
        ax.set_title(f"Top and bottom GDP quartiles differ by {metrics['quartile_mean_difference_years']:.1f} years on average", loc="left", weight="bold", pad=15)
        _style(ax)
        ci = metrics["welch_difference_ci95"]
        fig.text(0.02, 0.015, f"Welch 95% reference interval for the mean difference: {ci[0]:.1f} to {ci[1]:.1f} years.\n"
                 "Dots show all country observations; boxes show quartiles and medians. Reference inference assumes independent countries.\n" + SOURCE,
                 fontsize=8.3, color="#555555")
        fig.tight_layout(rect=(0, 0.15, 1, 1))
        save(fig, "04_gdp_quartile_comparison")

        regions = tables["regional_summary"].sort_values("spearman_rho")
        fig, ax = plt.subplots(figsize=(10.5, 5.6))
        positions = np.arange(len(regions))
        ax.barh(positions, regions["spearman_rho"], color=[REGION_COLORS[r] for r in regions["who_region"]], height=0.55)
        ax.set_yticks(positions, [f"{r.who_region} (n={r.countries})" for r in regions.itertuples()])
        ax.axvline(metrics["spearman_rho"], color="#333333", linestyle="--", label="All countries")
        ax.axvline(0, color="#777777", linewidth=0.8)
        for pos, rho in zip(positions, regions["spearman_rho"]):
            ax.text(rho + 0.02, pos, f"{rho:.2f}", va="center", fontsize=9)
        ax.set_xlim(-0.12, 1.05)
        ax.set_xlabel("Spearman rank correlation (theoretical range: -1 to +1)")
        ax.set_title("The global association varies across WHO regions", loc="left", weight="bold", pad=15)
        ax.legend(loc="lower right", frameon=False)
        _style(ax)
        fig.text(0.02, 0.015, "Within-region estimates are descriptive, with unequal and sometimes small group sizes.\n" + SOURCE,
                 fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0, 0.12, 1, 1))
        save(fig, "05_regional_associations")

        peers = tables["bulgaria_and_gdp_peers"].sort_values("gdp_ppp_per_capita").reset_index(drop=True)
        fig, ax = plt.subplots(figsize=(11, 6))
        for i, row in enumerate(peers.itertuples()):
            color = ORANGE if row.iso3 == "BGR" else BLUE
            ax.errorbar(row.life_expectancy, i,
                        xerr=np.array([[row.life_expectancy - row.who_lower], [row.who_upper - row.life_expectancy]]),
                        fmt="o", color=color, capsize=3, markersize=7)
            ax.text(1.025, i, f"{row.gdp_ppp_per_capita:,.0f}", transform=ax.get_yaxis_transform(), va="center", fontsize=9)
        ax.set_yticks(range(len(peers)), peers["country"])
        ax.invert_yaxis()
        ax.set_xlabel("Life expectancy at birth (years; point estimate and WHO-reported bounds)")
        ax.set_ylabel("")
        ax.set_title("Similar GDP levels do not imply identical longevity", loc="left", weight="bold", pad=30)
        ax.text(1.025, 1.04, "GDP per capita\n(PPP international $)", transform=ax.transAxes, fontsize=9)
        _style(ax)
        fig.text(0.02, 0.02, "Bulgaria and the five countries closest in absolute log GDP per capita. Countries are ordered by GDP.\n"
                 "WHO bounds are provider uncertainty, not the bootstrap intervals used elsewhere; this is not a controlled comparison.\n" + SOURCE,
                 fontsize=8.1, color="#555555")
        fig.subplots_adjust(left=0.23, right=0.79, top=0.81, bottom=0.21)
        save(fig, "06_bulgaria_and_gdp_peers")

        fig, axes = plt.subplots(1, 2, figsize=(12, 5.3))
        axes[0].scatter(data["log_gdp"], data["residual_years"], color=BLUE, alpha=0.6, s=25)
        axes[0].axhline(0, color=ORANGE, linewidth=1.2)
        axes[0].set_xlabel("Natural logarithm of GDP per capita")
        axes[0].set_ylabel("Observed minus fitted life expectancy (years)")
        axes[0].set_title("Residuals reveal remaining structure and extremes")
        axes[1].hist(data["residual_years"], bins=18, color=BLUE, edgecolor="white")
        axes[1].set_xlabel("Log-GDP model residual (years)")
        axes[1].set_ylabel("Countries")
        axes[1].set_title("Residual distribution is not assumed to be normal")
        for ax in axes:
            _style(ax)
        fig.text(0.02, 0.01, "Diagnostics describe the fitted relationship; they do not validate a causal mechanism or forecast model.\n" + SOURCE,
                 fontsize=8.3, color="#555555")
        fig.tight_layout(rect=(0, 0.13, 1, 1))
        save(fig, "07_model_diagnostics")

    return paths
