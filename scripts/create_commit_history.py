"""Record ten substantive project components after the user supplies Git identity."""

import argparse
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]

COMPONENTS = [
    ("Define research questions and reproducible project structure", [
        "README.md", ".gitignore", ".gitattributes", "requirements.txt", "src/__init__.py", "docs/project_scope.md"]),
    ("Preserve World Bank GDP source snapshot", ["data/raw/worldbank_gdp_2019.json"]),
    ("Preserve WHO life-expectancy source snapshot", ["data/raw/who_life_expectancy_2019.json"]),
    ("Document independent sources and snapshot provenance", [
        "data/raw/worldbank_countries.json", "data/raw/manifest.json", "docs/data_sources.md", "docs/data_dictionary.md"]),
    ("Validate country keys and audit missing source coverage", ["src/data.py", "data/processed"]),
    ("Add association reference tests and sensitivity analyses", ["src/analysis.py", "results/metrics.json", "results/tables"]),
    ("Visualize functional form regions and Bulgaria comparison", ["src/plots.py", "results/figures"]),
    ("Write and execute the English analytical report", ["analysis.ipynb", "analysis.html"]),
    ("Add repeatable execution and optional source refresh", [
        "scripts/run_analysis.py", "scripts/build_notebook.py", "scripts/execute_notebook.py", "scripts/download_data.py", "requirements-tested.txt"]),
    ("Independently validate outputs and document final review", [
        "scripts/validate_project.py", "scripts/create_commit_history.py", "docs/methods.md", "docs/review_checklist.md", "docs/commit_plan.md", "docs/self_assessment.md"]),
]


def git(*arguments, check=True):
    result = subprocess.run(["git", *arguments], cwd=ROOT, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout.strip())
    if check and result.returncode:
        raise RuntimeError(result.stderr.strip())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="User-supplied commit author name")
    parser.add_argument("--email", required=True, help="User-supplied author email or GitHub noreply address")
    args = parser.parse_args()
    if not args.name.strip() or "@" not in args.email:
        parser.error("Supply a nonempty author name and an email address.")
    if not (ROOT / ".git").exists():
        parser.error("This script expects the existing, initialized project repository.")
    if git("rev-parse", "--verify", "HEAD", check=False).returncode == 0:
        parser.error("History already exists. Commit future changes normally rather than rebuilding history.")
    if git("diff", "--cached", "--quiet", check=False).returncode != 0:
        parser.error("The index already has staged changes. Review those changes first.")
    for _, paths in COMPONENTS:
        for path in paths:
            if not (ROOT / path).exists():
                parser.error(f"Missing project component: {path}")
    git("config", "--local", "user.name", args.name)
    git("config", "--local", "user.email", args.email)
    for subject, paths in COMPONENTS:
        git("add", "--", *paths)
        if git("diff", "--cached", "--quiet", check=False).returncode == 0:
            raise RuntimeError(f"No substantive content for commit: {subject}")
        git("commit", "-m", subject)
    git("log", "--oneline", "-10")
    git("status", "--short")


if __name__ == "__main__":
    main()
