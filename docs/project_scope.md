# Project scope and analysis plan

## Problem

Do countries with more economic output per person also have longer life expectancy, and how much does a simple economic comparison leave unexplained?

The project measures two dimensions of quality of life: material prosperity and population longevity. It does not construct an overall quality-of-life index or claim to measure happiness, inequality, freedom, environmental quality or subjective well-being.

## Decisions made before the main analysis

- Study 2019, a common pre-pandemic reference year.
- Use World Bank GDP per capita in constant 2021 PPP international dollars and WHO period life expectancy at birth, both sexes.
- Join on ISO3 country code and year. Never match country names approximately.
- Remove World Bank regional and income aggregates using the country directory. Filter WHO to `COUNTRY` and `SEX_BTSX`.
- Retain one observation per source, country and year; fail visibly on duplicate keys rather than silently average them.
- Audit an outer join before selecting complete, valid pairs. Do not impute missing GDP or life expectancy.
- Give each country equal weight. Use population weighting only if it becomes a separately justified extension.
- Use Spearman rank association as the main descriptive measure. Compare Pearson association for raw and log GDP and a descriptive log-linear fit.
- Compare the bottom and top GDP quartiles using an unpaired, two-sided Welch t-test, an effect in years, and its confidence interval. Quartiles are defined from GDP, not selected to maximize the outcome difference.
- Use country-pair bootstrap intervals, within-region comparisons and leave-one-country-out sensitivity as exploratory checks.

## Scope boundaries

No causal attribution, individual-level conclusions, overall country league table, clinical interpretation, or forecast. Cross-country observations are not a random independent sample: shared regional history, health systems, education and other factors limit the interpretation of reference-test p-values and bootstrap intervals.

## Practical review

The student should be able to explain PPP, a logarithmic axis, the unit of analysis, the merge audit, the difference between correlation and causation, Welch's unequal-variance comparison, and the difference between a country bootstrap interval and a WHO estimate interval.

