# Economic Prosperity and Longevity in 2019

The English notebook has been executed successfully and the project is published in [the GitHub repository](https://github.com/mimindss1-bot/economic-prosperity-longevity-2019). The history includes the initial substantive components and ten further improvements. Complete student review and submit the repository link using `docs/review_checklist.md`.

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
python scripts/validate_notebook.py
python -m unittest discover -s tests -v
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

See `docs/commit_plan.md` for the ten substantive components recorded in Git and `docs/review_checklist.md` for the remaining review and submission actions. The Git author reuses the identity from the previous mathematics project, as requested by the student. The public repository is [https://github.com/mimindss1-bot/economic-prosperity-longevity-2019](https://github.com/mimindss1-bot/economic-prosperity-longevity-2019). The analysis scripts do not upload changes automatically. The archive instructions below explain how to preserve the Git history when moving the project. The deadline in the supplied course guidelines is before 16:00 on 15 December 2026.

## Portable project archive

Run `python scripts/package_project.py` from a clean Git checkout to create
`project_bundle.zip`. The script includes tracked project files, a portable Git
bundle and a checksum manifest. It excludes local runtime folders, credentials
and internal Git configuration. Verify a downloaded archive with
`python scripts/package_project.py --verify project_bundle.zip`.

For the simplest setup on another computer, clone the public repository:

```bash
git clone https://github.com/mimindss1-bot/economic-prosperity-longevity-2019.git
cd economic-prosperity-longevity-2019
```

A ZIP extraction contains the files but does not restore `.git`. To retain the
commit history offline, extract the archive and run
`git clone project_history.bundle restored-project` from its extracted folder.

## Development assistance

OpenAI Codex assisted with the initial code and prose drafts. The notebook acknowledges this assistance and cites data providers and statistical-method documentation. All reported numerical results are computed from the source snapshots.

