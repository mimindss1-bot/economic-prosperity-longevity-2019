# Data dictionary

The main table is `data/processed/countries_2019.csv`, with one row per included country in 2019. The source of every column is explicit.

| Column | Meaning | Source or transformation |
|---|---|---|
| iso3 | Country code used for joining | Provider code, matched exactly |
| country | Country/economy display name | World Bank country directory |
| year | Reference year, fixed at 2019 | Both providers |
| gdp_ppp_per_capita | GDP per capita, constant 2021 PPP international dollars | World Bank WDI |
| life_expectancy | Period life expectancy at birth, both sexes, years | WHO GHO |
| who_lower, who_upper | WHO-reported bounds, retained as provided | WHO GHO |
| who_region | WHO geographic region associated with the returned observation | WHO GHO |
| wb_region | World Bank region in the retrieved directory | World Bank metadata; descriptive only |
| log_gdp | Natural logarithm of positive GDP per capita | Project transformation |
| gdp_quartile | Four within-sample GDP quartiles | Project transformation; not official income groups |

The audit table additionally records source-record flags, complete-case inclusion and a mutually exclusive `coverage_status`: `included`, `missing_gdp`, `missing_who`, or `missing_both`.

Current World Bank income classifications are deliberately not used to classify 2019 countries. No missing economic or health outcome is imputed. Regional aggregates and separately reported male/female observations are excluded before the join.

## Regional source coverage

`data/processed/who_coverage_by_region.csv` uses only the 185 available WHO
country estimates as its denominator. `who_countries` counts these estimates;
`included_countries` counts countries with matching GDP; `missing_gdp_countries`
is their difference; and `included_percent` is 100 times included divided by
available WHO countries. The regional median is descriptive of all available
WHO outcomes, including countries with missing GDP. Directory territories with
no WHO outcome do not enter these denominators.
