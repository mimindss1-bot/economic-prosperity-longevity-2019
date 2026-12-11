# Reading and explaining the analysis

Start with the questions in notebook section 1. Follow the merge audit before
interpreting any relationship: the final table has 179 country rows from 2019.
Read each figure's units and caption, then connect it to the question it answers.
Section 8 gathers the conclusions and their limits.

## Essential terms

| Term | Meaning in this project |
|---|---|
| GDP per capita | Economic output divided by population; it does not describe income distribution |
| PPP | Purchasing-power adjustment intended to make output levels comparable across price systems |
| Constant 2021 international dollars | The price and PPP basis; the observations themselves are from 2019 |
| Period life expectancy | Lifespan implied by the reference period's mortality rates |
| Complete pair | A country with both a usable GDP observation and a selected WHO estimate |
| Logarithmic GDP | A scale where equal ratios, such as a doubling, have equal distance |
| Spearman rho | Correlation of ranks, summarizing a monotonic relationship |
| R-squared | The fraction of observed outcome variation accounted for by a fitted line in this sample |
| GDP quartile | One of four approximately equal-sized groups ordered by GDP in this dataset |
| Welch comparison | A difference in group means using separate variance estimates |
| Bootstrap | Repeated resampling of whole country pairs with replacement |
| Permutation | Shuffling the pairing between GDP and longevity under a reference null model |
| Residual | Observed life expectancy minus the value on the descriptive fitted line |
| Confounding | Other conditions associated with both prosperity and longevity |

## Questions to work through

1. **Why two sources?** Identify the economic and health measurements and their
   different producers. Explain why the World Bank directory is supporting
   metadata rather than another independent outcome source.
2. **Why 179 countries?** Follow the six WHO countries with missing GDP in the
   audit. Explain why omitted observations cannot be treated as zero outcomes.
3. **Why log GDP?** Compare a doubling from 2,000 to 4,000 with a doubling from
   20,000 to 40,000. Relate this to the two fitted curves and their R-squared.
4. **What does rho near 0.856 mean?** Explain the positive ordering between
   prosperity and longevity, then use an exception in the plot to show that
   the relationship is incomplete.
5. **What does the 16.57-year gap compare?** Locate the mean life expectancies
   for the highest and lowest GDP quartiles. The effect describes those groups
   and does not estimate the effect of an economic intervention.
6. **What do the intervals cover?** Distinguish WHO-reported bounds for one
   country's estimate from bootstrap stability of the cross-country pattern.
7. **What is special about Bulgaria?** Reproduce the GDP-based peer selection
   rule. Explain why a negative residual cannot by itself rate the health system.
8. **What remains unanswered?** Discuss regional dependence, education,
   institutions, inequality and the limits of a single-year cross-section.

## Reproduce a finding

Run the notebook from its first cell. In the quartile summary, subtract the
lowest group's mean life expectancy from the highest group's mean. Check that
the result agrees with the table of conclusions. Then inspect the source
records and missing-data audit to explain exactly which countries contributed.

Numerical results are tied to the included frozen source release. All data
providers and development assistance are credited in notebook section 10.
Review the course's academic-integrity requirements and make sure you can
explain the submitted work in your own words.
