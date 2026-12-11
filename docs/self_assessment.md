# Evidence mapped to the assessment rubric

This document maps the supplied course rubric to concrete project evidence. It does not award a grade or replace any separate self-assessment form required by the course platform.

| Criterion | Maximum points in supplied guidelines | Project evidence |
|---|---:|---|
| Problem formulation and significance | 15 | Notebook sections 1 and 8; scope and explicit country-level research questions |
| Writing layout and explanation | 20 | English notebook with ordered sections, interpretation after figures and tables, readable units and source captions |
| Mathematical understanding and research | 15 | PPP definition, rank correlation, logarithmic model, doubling contrast, Welch statistic, bootstrap and permutation formulas and assumptions |
| Code quality | 15 | Separate data, analysis and plotting modules; documented functions; explicit errors for invalid merge keys and incomplete snapshots |
| Methods and data handling | 20 | Two independent outcome sources; exact code/year merge; full coverage audit; no imputation; reference tests; regional and influence checks |
| Communication and conclusions | 15 | Effect sizes and intervals, coherent story, Bulgaria comparison, noncausal interpretation and explicit limits |

## Reproducibility evidence

- Raw source bytes are preserved and checked against SHA-256 values.
- The pipeline validates uniqueness and source dimensions before the join.
- Processed GDP and WHO values are compared independently against raw records.
- Rank correlation and the Welch interval are independently recalculated in the validation script.
- Resampling uses fixed, documented seeds; a plus-one correction prevents zero Monte Carlo p-values.
- The notebook was executed in a fresh kernel, with error outputs prohibited.

## Remaining student and submission actions

Read and understand the analysis; confirm the selected topic and attribution; complete any course-specific form; and submit the link before the deadline. The project and its Git history are published in the public repository https://github.com/mimindss1-bot/economic-prosperity-longevity-2019. The remaining student-review and course-submission actions above have not been completed.
