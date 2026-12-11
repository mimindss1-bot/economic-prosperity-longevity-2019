"""Reproduce the candidate analysis from frozen snapshots, without network."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".mplconfig"))

from src.analysis import compute_analysis
from src.data import prepare_data
from src.plots import make_figures
from src.provenance import save_environment


def main():
    save_environment(ROOT)
    countries, audit, quality = prepare_data(ROOT)
    metrics, tables, modeled = compute_analysis(countries, root=ROOT)
    figures = make_figures(modeled, audit, metrics, tables, ROOT)
    print(f"Included {quality['included_countries']} countries in {metrics['year']}.")
    print(f"Spearman rho: {metrics['spearman_rho']:.3f}")
    print(f"Top-minus-bottom quartile mean gap: {metrics['quartile_mean_difference_years']:.2f} years")
    print("These are cross-country associations, not causal effects.")
    print(f"Exported {len(figures)} analytical figures.")
    print(f"Saved results in {ROOT / 'results'}")


if __name__ == "__main__":
    main()
