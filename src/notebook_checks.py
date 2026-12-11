"""Detect stale notebook outputs and incomplete saved executions."""

import hashlib
import json
from pathlib import Path

import nbformat


def execution_fingerprint(notebook, root: Path) -> str:
    """Hash report sources, analysis modules and the frozen-source manifest."""
    digest = hashlib.sha256()
    digest.update(json.dumps([(c.cell_type, c.source) for c in notebook.cells],
                             ensure_ascii=False).encode())
    paths = sorted((root / "src").glob("*.py")) + [root / "data/raw/manifest.json"]
    for path in paths:
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def validate_execution(notebook, root: Path, expected_figures=7) -> dict:
    """Check schema, executed cells, error outputs, figures and source currency."""
    nbformat.validate(notebook)
    code = [cell for cell in notebook.cells if cell.cell_type == "code"]
    if not code or [cell.execution_count for cell in code] != list(range(1, len(code) + 1)):
        raise ValueError("Notebook must have a complete sequential kernel execution")
    outputs = [output for cell in code for output in cell.get("outputs", [])]
    if any(output.output_type == "error" for output in outputs):
        raise ValueError("Notebook contains error outputs")
    figures = sum("image/png" in output.get("data", {}) for output in outputs)
    if figures != expected_figures:
        raise ValueError(f"Expected {expected_figures} embedded figures, found {figures}")
    saved = notebook.metadata.get("project_execution", {}).get("source_sha256")
    if saved != execution_fingerprint(notebook, root):
        raise ValueError("Notebook outputs are stale: rerun scripts/execute_notebook.py")
    return {"code_cells": len(code), "figures": figures}
