"""Run the notebook in a new kernel and export a self-contained HTML preview."""

import os
from pathlib import Path
import sys

import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.provenance import save_environment
from src.notebook_checks import execution_fingerprint, validate_execution


def main():
    save_environment(ROOT)
    environment = os.environ.copy()
    for name, folder in [("MPLCONFIGDIR", ".mplconfig"),
                         ("IPYTHONDIR", ".ipython"),
                         ("JUPYTER_RUNTIME_DIR", ".jupyter_runtime")]:
        path = ROOT / folder
        path.mkdir(exist_ok=True)
        environment[name] = str(path)
    environment["MPLBACKEND"] = "Agg"
    notebook_path = ROOT / "analysis.ipynb"
    notebook = nbformat.read(notebook_path, as_version=4)
    client = NotebookClient(
        notebook, timeout=240, kernel_name="python3",
        resources={"metadata": {"path": str(ROOT)}},
        allow_errors=False,
    )
    client.execute(env=environment)
    notebook.metadata["project_execution"] = {
        "source_sha256": execution_fingerprint(notebook, ROOT)
    }
    validate_execution(notebook, ROOT)
    nbformat.validate(notebook)
    nbformat.write(notebook, notebook_path)
    exporter = HTMLExporter(template_name="lab")
    exporter.exclude_input_prompt = True
    exporter.exclude_output_prompt = True
    html, _ = exporter.from_notebook_node(notebook)
    (ROOT / "analysis.html").write_text(html, encoding="utf-8")
    errors = [output for cell in notebook.cells if cell.cell_type == "code"
              for output in cell.get("outputs", []) if output.output_type == "error"]
    if errors:
        raise RuntimeError("An error output remained in the executed notebook")
    count = sum(cell.cell_type == "code" for cell in notebook.cells)
    print(f"Executed {count} code cells in a fresh kernel with no errors.")
    print("Saved analysis.ipynb and analysis.html.")


if __name__ == "__main__":
    main()
