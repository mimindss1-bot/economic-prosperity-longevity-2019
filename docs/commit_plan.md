# Ten substantive Git components

The course requires at least ten meaningful commits. The components below are real, reviewable changes to this project. They are not empty commits, fabricated dates or claims about a development schedule that did not happen.

| Component | Commit subject | Main content |
|---|---|---|
| 1 | Define research questions and reproducible project structure | README, scope, requirements and repository settings |
| 2 | Preserve World Bank GDP source snapshot | Original GDP response |
| 3 | Preserve WHO life-expectancy source snapshot | Original WHO response |
| 4 | Document independent sources and snapshot provenance | Country directory, checksums, attribution, data dictionary |
| 5 | Validate country keys and audit missing source coverage | Preparation code and processed tables |
| 6 | Add association, reference tests and sensitivity analyses | Analysis code, numerical results and statistical tables |
| 7 | Visualize functional form, regions and Bulgaria comparison | Plotting code and seven figures |
| 8 | Write and execute the English analytical report | Notebook and rendered HTML preview |
| 9 | Add repeatable execution and optional source refresh | Reproduction, notebook build/execution and downloader scripts |
| 10 | Independently validate outputs and document final review | Validation script, method notes and review evidence |

The ten components above have been recorded in local Git history. At the student’s request, the author name and GitHub noreply email were reused from the previous mathematics project. Identity is configured only for this repository. The name and email are attached to Git commits; a GitHub noreply address may be used. These are actual nonempty commits made at the current time, with no backdated development schedule.

`scripts/create_commit_history.py` records these components once an author name and email are supplied. It refuses to run on a repository with existing history or an existing staged change, sets identity only in this repository, and uses the actual current commit times. The course grading team decides whether the commits satisfy its meaning of substantive work.

After the history exists, future changes should be committed when each coherent unit of work is complete. A GitHub repository URL and its access settings still need to be chosen before publication.
