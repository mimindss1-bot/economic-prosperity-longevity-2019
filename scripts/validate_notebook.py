"""Validate the saved notebook without executing or changing it."""

from pathlib import Path
import sys

import nbformat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.notebook_checks import validate_execution


if __name__ == "__main__":
    result = validate_execution(nbformat.read(ROOT / "analysis.ipynb", as_version=4), ROOT)
    if not (ROOT / "analysis.html").is_file():
        raise FileNotFoundError("The HTML preview is missing")
    print(f"PASS: {result['code_cells']} sequential code cells, "
          f"{result['figures']} figures, no errors and current source fingerprint.")
