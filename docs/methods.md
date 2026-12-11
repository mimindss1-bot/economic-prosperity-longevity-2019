# Methods and interpretation

## Unit of analysis and target

The observational unit is an included country in 2019. The analysis is unweighted: a small country and a large country each contribute one row. The World Bank directory is an audit universe; it is not the target population of 217 WHO-eligible countries. The practical target is the 185 country-level, both-sex WHO estimates returned by the snapshot, of which 179 have usable GDP.

There is no randomized assignment and no probability sampling design for the final country set. Statistical tests and intervals below are reference calculations under model assumptions. They do not measure the probability that a causal explanation is true, quantify all measurement error, or supply design-based uncertainty for the entire world.

## Rank association

Spearman rho is the Pearson correlation of average ranks, so ties in life expectancy are handled with average ranks. It describes monotonic association and is less dependent on the monetary scale or a few extreme GDP values than Pearson correlation on raw GDP.

A two-sided pairing permutation test permutes the life-expectancy ranks relative to GDP ranks. It uses 9,999 permutations, a fixed seed, and the Monte Carlo p-value `(extreme + 1) / (B + 1)`. It avoids relying on the small-sample approximation of the default Spearman p-value. Zero exceedances do not give a p-value of zero: the estimate is 0.0001 at the chosen resolution. Valid reference interpretation requires exchangeability; regional dependence can violate it.

The primary numerical result is the coefficient, not a significance threshold. The Welch comparison is a secondary exploratory contrast. No confirmatory family of many independent claims is asserted, and no search over years or thresholds is used to minimize p-values.

## Descriptive regression

Fit two ordinary least-squares lines with intercepts: life expectancy against raw GDP, and life expectancy against natural log GDP. Compare in-sample R-squared on the same countries and outcome. This is a functional-form comparison, not a test of predictive performance. The log form permits a larger change per monetary dollar at low GDP and a smaller change at high GDP.

In `life = alpha + beta * log(GDP) + residual`, a GDP doubling corresponds to `beta * log(2)` fitted years. This is a between-country fitted difference, not the expected effect of increasing one country's GDP. Residuals are inspected and extreme observations are retained. The analysis does not assume normal homoscedastic residuals for causal or forecast inference.

## Bootstrap stability

Resample 179 complete country pairs with replacement 2,000 times and recompute rho and the log-model doubling contrast. The percentile interval uses the 2.5th and 97.5th percentiles. Pairing is preserved; resampling the two variables independently would destroy their observed association.

These intervals describe empirical resampling stability under an independent-country reference model. They do not account for geographical dependence, omitted countries, revised GDP, WHO estimation error, or changing the year. They are distinct from the WHO bounds supplied for an individual country's health estimate.

## GDP quartiles and Welch comparison

Create GDP quartiles once from the included countries using `pandas.qcut`. Compare the first and fourth quartile without pooling variances. The null reference hypothesis is equal group mean life expectancy; the alternative is a difference. The effect size is the observed high-minus-low mean gap in years, with a Welch-Satterthwaite 95% reference interval. Sample thresholds and group counts are shown. A small p-value does not remove confounding or establish causation.

The reference t-statistic is `(mean_high - mean_low) / sqrt(s_high**2/n_high + s_low**2/n_low)`. The middle two quartiles remain in the descriptive plot and main association; they are excluded only from this predefined extreme-quartile contrast.

## Regional and influential-observation checks

- Compute rho separately for each WHO region and report each region's country count. Small regional groups are not treated as equally precise estimates.
- Demean log GDP and life expectancy within WHO region, then fit the common within-region slope. This removes region mean differences, not all regional or national confounding. It is descriptive region adjustment, not a causal model.
- Recompute rho after leaving out each country, and after excluding GDP values outside the 1st/99th percentiles as a labeled sensitivity check. The full data remain the primary result.
- Separately omit the unusually low Central African Republic WHO estimate. Its original value and reported bounds remain in the primary table; no alternative number is substituted.
- Select Bulgaria's five peers using the smallest absolute log-GDP distances, independent of life expectancy. This is an illustrative, reproducible comparison, not matching for confounders or a health-system performance ranking.

## References

- [SciPy Spearman correlation documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html).
- [SciPy independent-sample and Welch t-test documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html).
- [World Bank indicator metadata](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NY.GDP.PCAP.PP.KD).
- [WHO life-expectancy methodology](https://www.who.int/data/gho/data/indicators/indicator-details/GHO/life-expectancy).
