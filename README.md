# Economic Prosperity and Longevity in 2019

The local analysis and English notebook have been executed successfully. The first ten substantive project components are recorded in local Git history. Before submission, complete student review and verify access to the project on GitHub using `docs/review_checklist.md`.

This course project examines the association between GDP per capita, adjusted for purchasing power, and life expectancy at birth. It combines World Bank economic data with independently produced World Health Organization health estimates for the same year.

The unit of analysis is a country. Health and material prosperity are two dimensions of quality of life; neither variable represents quality of life in full. GDP per capita measures economic output, not a person's salary or household income.

## Research questions

1. How strongly are GDP per capita and life expectancy associated across countries in 2019?
2. Is the association better described using GDP itself or its logarithm?
3. How do life expectancies differ between the bottom and top GDP quartiles?
4. Does the pattern remain visible within WHO regions and after influential countries are examined?
5. Where does Bulgaria sit in this descriptive comparison?

## Scope

The reference year is 2019, selected before examining the main relationship to avoid mixing years and pandemic-period mortality patterns. The project is cross-sectional and descriptive. Its statistical reference tests do not establish that higher GDP causes longer life.

## Sources

- [World Bank GDP per capita, PPP, constant 2021 international dollars](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD), indicator `NY.GDP.PCAP.PP.KD`.
- [WHO life expectancy at birth](https://data.who.int/indicators/i/90E2E48), indicator `WHOSIS_000001`, both sexes, country observations.

Both sources are supplied as frozen raw JSON snapshots. See `docs/data_sources.md` for definitions, retrieval details, attribution and licensing links. The World Bank country directory is supplementary metadata, not a third independent outcome source.

## Reproduce the analysis

Use Python 3.12 or later and run these commands from this repository's directory:

```bash
python -m pip install -r requirements.txt
python scripts/run_analysis.py
python scripts/execute_notebook.py
python scripts/validate_project.py
```

Open `analysis.ipynb` in Jupyter and run all cells from a fresh kernel. `analysis.html` is a convenient read-only preview. The scripts use the included raw snapshots and do not require live data requests. They recreate the processed tables, statistical summaries and seven analytical figures. `requirements-tested.txt` records the versions used for the successful local execution.

## Project layout

```text
analysis.ipynb           Main English report with executed Python, mathematics and figures
analysis.html            Read-only HTML preview of the executed notebook
data/raw/               Original API responses and a checksum manifest
data/processed/         Joined country table and data-quality audit
src/                    Reusable preparation, analysis and plotting code
scripts/                Reproduce, execute, validate and optionally refresh source data
results/                Statistical tables, numerical results and seven static figures
docs/                   Scope, data definitions, methods and review checklist
```

## Interpretation

Countries receive equal weight. WHO estimates and GDP estimates have measurement uncertainty; missing countries can create selection bias. The results describe included countries in 2019 and should not be read as individual-level relationships, current country rankings, or causal policy effects.

## Reading the report

Use [the reading guide](docs/reading_guide.md) for definitions, questions to work through and a numerical result to reproduce. [The validation guide](docs/validation.md) explains the automated checks and their limits.

## Git and submission

See `docs/commit_plan.md` for the ten substantive components recorded in Git and `docs/review_checklist.md` for the remaining review and submission actions. The Git author reuses the identity from the previous mathematics project, as requested by the student. No GitHub publication is performed by the analysis scripts. The downloadable archive includes `project_history.bundle`, a portable copy of the local commits; extracting a ZIP alone does not create Git history. To restore the repository in a new directory, run `git clone project_history.bundle restored-project`. The deadline in the supplied course guidelines is before 16:00 on 15 December 2026.

## Development assistance

OpenAI Codex assisted with the initial code and prose drafts. The notebook acknowledges this assistance and cites data providers and statistical-method documentation. All reported numerical results are computed from the source snapshots.

