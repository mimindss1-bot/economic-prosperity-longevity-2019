# Automated validation

Run the following commands from the project directory:

```bash
python -m unittest discover -s tests -v
python scripts/run_analysis.py
python scripts/validate_project.py
python scripts/execute_notebook.py
python scripts/validate_notebook.py
```

The tests inject damaged snapshots, duplicate keys, incompatible source
dimensions and invalid numerical inputs. Known analytical examples check a
straight-line fit, tied ranks and reproducible resampling. Coverage tests check
the WHO-based denominator. Notebook tests reject failed or outdated outputs.
The independent validator compares country values to their frozen raw records
and recalculates the rank correlation and Welch interval separately.

The GitHub Actions workflow runs the same checks on pushes to `main`, pull
requests and manual dispatch. It checks the submitted notebook before creating
new outputs, so an accidentally stale report cannot be hidden by regeneration.
The workflow has read-only repository permissions and does not publish changes.

`results/environment.json` records Python and package versions. The package
ranges in `requirements.txt` support installation on another system; exact
versions used locally are in `requirements-tested.txt`. Platform-specific
formatting and floating-point differences can occur. These checks do not prove
the source providers' estimates are correct or eliminate inferential bias.

Workflow setup follows the official
[GitHub Python testing guide](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
and the official [checkout](https://github.com/actions/checkout) and
[setup-python](https://github.com/actions/setup-python) actions.
