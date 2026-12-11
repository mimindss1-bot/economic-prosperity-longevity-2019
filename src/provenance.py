"""Record software versions without usernames, paths or environment secrets."""

from importlib.metadata import version
import json
from pathlib import Path
import platform

PACKAGES = ("numpy", "pandas", "scipy", "matplotlib", "nbformat", "nbclient",
            "nbconvert", "ipykernel", "jupyter_client")


def save_environment(root: Path) -> dict:
    """Save the interpreter and package versions used by a reproduction run."""
    report = {
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "operating_system": platform.system(),
        "architecture": platform.machine(),
        "packages": {name: version(name) for name in PACKAGES},
    }
    output = root / "results" / "environment.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report
