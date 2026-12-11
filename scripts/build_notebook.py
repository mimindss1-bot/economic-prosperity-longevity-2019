"""Build the English analysis report; execute it separately in a fresh kernel."""

from pathlib import Path
import textwrap

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]


def build():
    cells = []

    def md(text):
        cells.append(nbf.v4.new_markdown_cell(textwrap.dedent(text).strip()))

    def code(text):
        cells.append(nbf.v4.new_code_cell(textwrap.dedent(text).strip()))

    md("""
    # Economic Prosperity and Longevity in 2019
    ## What GDP per capita tells us about one dimension of quality of life

    This project combines economic data from the **World Bank** with independently
    produced health estimates from the **World Health Organization (WHO)**.
    The central question is whether countries with higher economic output per
    person also have longer life expectancy, and what a simple economic
    comparison leaves unexplained.

    The report uses **179 complete country pairs** from a frozen December 2026
    retrieval of **2019 observations**. It is an observational, cross-sectional
    analysis. Material prosperity and longevity are two dimensions of quality of
    life; neither is a complete quality-of-life index.

    **Reading guide:** research design; source audit; distributions and functional
    form; association; group comparison; robustness; Bulgaria; conclusions and
    limitations. All figures and tables are generated from the included raw files.
    """)
    md("""
    ## 1. Research design

    **Questions**

    1. How strong is the cross-country GDP–longevity association?
    2. Does log GDP describe the pattern better than raw GDP?
    3. What is the life-expectancy gap between the lowest and highest GDP quartiles?
    4. How sensitive is the result to regions, extreme GDP observations and an
       unusually low WHO estimate?
    5. How does Bulgaria compare with countries at similar GDP levels?

    **Definitions and scope**

    - GDP per capita is measured in **constant 2021 PPP international dollars**.
      The observation year is 2019; 2021 is the price/PPP reference basis. GDP is
      economic output, not an individual's income or the distribution of income.
    - WHO period life expectancy at birth summarizes the mortality rates of the
      reference period. It is not a forecast of the actual lifespan of the 2019
      birth cohort.
    - The unit is a country, with equal country weights. The analysis does not
      describe the average person on Earth.
    - 2019 supplies a shared pre-pandemic comparison. The year, outcomes and
      extreme-quartile contrast were specified in `docs/project_scope.md` before
      the main numerical analysis. The study does not search for a year or
      threshold that yields the smallest p-value.
    """)
    code("""
    from pathlib import Path
    import os
    import sys
    import json

    ROOT = Path.cwd().resolve()
    if not (ROOT / 'data' / 'raw' / 'manifest.json').exists():
        raise FileNotFoundError('Open this notebook from the project directory.')
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    os.environ.setdefault('MPLBACKEND', 'Agg')
    os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.mplconfig'))

    import numpy as np
    import pandas as pd
    from scipy import stats
    from IPython.display import display, Markdown, Image
    from src.data import prepare_data, verify_snapshots, read_json, summarize_who_coverage
    from src.analysis import compute_analysis
    from src.plots import make_figures

    pd.set_option('display.max_columns', 12)
    pd.set_option('display.float_format', lambda value: f'{value:,.3f}')
    print('Project directory found; frozen source snapshots are available.')
    """)
    md("""
    ## 2. Two independent sources and an explicit merge audit

    | Measurement source | Indicator | Selected records | Unit |
    |---|---|---|---|
    | World Bank WDI | `NY.GDP.PCAP.PP.KD` | 2019, nonaggregate country/economy entities | Constant 2021 PPP international dollars per person |
    | WHO GHO | `WHOSIS_000001` | 2019, `COUNTRY`, `SEX_BTSX` | Years at birth, both sexes |

    The economic series draws on national accounts and purchasing-power
    comparisons; the health series uses mortality estimates and life tables.
    These are different measurement processes. The World Bank country directory
    is supporting metadata and is **not counted as another independent source**.
    Independent measurement sources do not imply statistically independent
    observations across countries.

    The raw responses are preserved with request URLs, retrieval date and SHA-256
    checksums. Reproduction is offline. Live APIs can revise historical values,
    which would constitute a different data snapshot.
    """)
    code("""
    manifest = verify_snapshots(ROOT)
    display(pd.DataFrame(manifest['files'])[
        ['publisher', 'file', 'bytes', 'sha256']
    ])
    print('Retrieved on:', manifest['retrieved_on'])

    who_raw = pd.DataFrame(read_json(ROOT / 'data/raw/who_life_expectancy_2019.json')['value'])
    who_selected = who_raw.loc[
        who_raw['SpatialDimType'].eq('COUNTRY')
        & who_raw['Dim1'].eq('SEX_BTSX')
        & who_raw['TimeDim'].eq(2019)
    ]
    print('WHO rows before country/sex filtering:', len(who_raw))
    print('WHO country, both-sex rows:', len(who_selected))
    display(who_selected[['SpatialDim', 'TimeDim', 'Dim1', 'NumericValue', 'Low', 'High']].head())
    """)
    md("""
    **Preparation decisions**

    1. Remove World Bank regional and income aggregates using the country
       directory's explicit aggregate marker. A three-letter code alone is not
       proof that a row is a country.
    2. Select WHO country observations for both sexes. Do not mix male, female
       and both-sex rows, or average male and female life expectancies ourselves.
    3. Require unique `(country code, year)` keys and join by code and year with
       `validate='one_to_one'`. Duplicate keys stop the pipeline for review.
    4. Audit all nonaggregate directory entities before retaining complete pairs.
       Do not fill missing GDP or health outcomes.
    5. Check numerical ranges, source bounds and source checksums. Retain the
       original point estimates, including extreme observations.

    The 217-entry directory includes territories and small economies outside the
    available WHO country set. It is an audit universe, not a population of 217
    countries all eligible for this WHO series.
    """)
    code("""
    countries, audit, quality = prepare_data(ROOT)
    display(audit.groupby('coverage_status', observed=True).agg(
        entities=('iso3', 'size'),
        available_gdp_values=('gdp_ppp_per_capita', 'count'),
        median_available_gdp=('gdp_ppp_per_capita', 'median')
    ))
    print('WHO countries with GDP missing:')
    display(audit.loc[audit['coverage_status'].eq('missing_gdp'),
                      ['iso3', 'country', 'life_expectancy']])
    print('Complete country pairs:', len(countries))
    print('Coverage among available WHO countries, by region:')
    display(summarize_who_coverage(audit).round(2))
    """)
    md("""
    The selected WHO source has 185 countries; six lack matching GDP, leaving
    **179 complete pairs**. The excluded WHO countries are Cuba, Eritrea, the
    Democratic People's Republic of Korea, South Sudan, Venezuela, and Yemen.
    These omissions may be related to data availability and national conditions.
    Complete-case results cannot automatically be generalized to them.

    Twenty additional directory entities have GDP but no available WHO estimate;
    twelve have neither outcome. These are retained in the audit rather than
    silently counted as zero-valued countries.

    Among the available WHO estimates, matching GDP coverage ranges from 90%
    in South-East Asia to 100% in Europe and the Western Pacific. These are
    coverage rates within the WHO snapshot, not percentages of every territory
    in the world. High coverage does not demonstrate that missingness is random.
    """)
    code("""
    # Fixed seeds make the resampling results reproducible.
    # The reusable implementations and explanations are in src/ and docs/methods.md.
    metrics, tables, modeled = compute_analysis(
        countries, root=ROOT, n_bootstrap=2000,
        n_permutations=9999, seed=20261211
    )
    figures = make_figures(modeled, audit, metrics, tables, ROOT)
    display(Image(filename=str(figures['01_coverage_audit'])))
    """)
    md("""
    ## 3. Scale, transformations and the shape of the relationship

    The main data table has one row per country. GDP is strongly right-skewed,
    so a few very high-output economies can dominate distances on a raw monetary
    axis. A logarithmic scale makes **ratios** comparable: doubling from 2,000 to
    4,000 occupies the same horizontal distance as doubling from 20,000 to 40,000.
    No outcome is removed simply because it is unusual.
    """)
    code("""
    display(countries[['gdp_ppp_per_capita', 'life_expectancy']].describe())
    display(countries.nsmallest(5, 'life_expectancy')[
        ['country', 'gdp_ppp_per_capita', 'life_expectancy', 'who_lower', 'who_upper']
    ])
    display(Image(filename=str(figures['02_raw_and_log_comparison'])))
    """)
    md(r"""
    Two descriptive models are fitted to the same countries:

    \[
    L_i = a + bG_i + e_i,
    \qquad
    L_i = \alpha + \beta\ln(G_i) + \varepsilon_i.
    \]

    Here, $G_i$ is GDP per capita and $L_i$ is life expectancy. The log form allows
    the fitted association per additional dollar to diminish as GDP increases.
    The comparison uses in-sample $R^2$, not out-of-sample forecast performance.
    It does not identify a causal response to increasing GDP.
    """)
    code("""
    display(pd.DataFrame({
        'functional_form': ['Raw GDP', 'Natural log GDP'],
        'Pearson r': [metrics['pearson_raw_gdp'], metrics['pearson_log_gdp']],
        'R_squared': [metrics['raw_linear_r_squared'], metrics['log_linear_r_squared']]
    }))
    display(Markdown(
        f"The log-GDP line has **R² = {metrics['log_linear_r_squared']:.3f}**, "
        f"compared with **{metrics['raw_linear_r_squared']:.3f}** for the raw-GDP line. "
        "It describes the observed cross-country pattern more closely, while leaving substantial variation unexplained."
    ))
    """)
    md(r"""
    ## 4. Main association: strong, but incomplete

    The primary descriptive measure is Spearman's rank correlation:

    \[
    \rho_s = \operatorname{corr}(\operatorname{rank}(G),\operatorname{rank}(L)).
    \]

    Average ranks handle tied life-expectancy values. Spearman correlation measures
    monotonic association without requiring a straight line in raw GDP. The
    annotated countries below are illustrative named cases, not a random sample
    selected to establish a new statistical claim.

    | Method | What it summarizes | Main trade-off here |
    |---|---|---|
    | Pearson correlation on raw GDP | Straight-line association in monetary units | High-GDP observations strongly influence the scale |
    | Pearson correlation on log GDP | Straight-line association after a ratio-preserving transformation | A functional-form choice, not a causal model |
    | Spearman correlation | Monotonic association between country ranks | Discards the magnitude of monetary and longevity differences |

    Comparing these measures checks how much the chosen scale matters. None
    controls confounding; none estimates an individual person's relationship.
    """)
    code("""
    display(Image(filename=str(figures['03_prosperity_and_longevity'])))
    rho_ci = metrics['spearman_bootstrap_ci95']
    display(Markdown(
        f"Spearman **ρ = {metrics['spearman_rho']:.3f}**. The country-pair bootstrap "
        f"95% percentile interval is **[{rho_ci[0]:.3f}, {rho_ci[1]:.3f}]**. "
        "This is an empirical stability interval under an independent-country reference model; "
        "it does not include geographical dependence, omitted countries or provider measurement uncertainty."
    ))
    """)
    md(r"""
    In the log model, a doubling of GDP corresponds to the fitted difference

    \[
    \widehat L(2G)-\widehat L(G)=\widehat\beta\ln(2).
    \]

    This describes differences **between countries in the fitted cross-section**.
    It is not an estimate of what would happen if a particular country's GDP
    doubled. Both the magnitude and residual diagnostics matter more than a
    small p-value alone.
    """)
    code("""
    doubling_ci = metrics['doubling_bootstrap_ci95']
    display(pd.DataFrame([{
        'fitted_years_per_GDP_doubling': metrics['years_per_gdp_doubling'],
        'bootstrap_lower': doubling_ci[0],
        'bootstrap_upper': doubling_ci[1]
    }]))
    display(Image(filename=str(figures['07_model_diagnostics'])))
    """)
    md("""
    The residual plot and distribution show remaining variation and an extreme
    low outcome. The Central African Republic point estimate is **42.2 years** in
    the saved WHO response, with reported bounds **39.3–45.4**. This unusually low
    observation is preserved and specifically tested in sensitivity analysis.
    Its presence is not a reason to silently replace it with a value from a
    different source or release. The diagnostics also discourage treating a
    simple log-GDP line as a complete model of national health.
    """)
    md(r"""
    ## 5. A secondary hypothesis comparison: extreme GDP quartiles

    The four quartiles are defined from GDP in the included-country sample. They
    are not official World Bank income groups. The predefined secondary contrast
    compares the lowest and highest quartiles; the other two remain in the plot
    and main association.

    Reference hypotheses are $H_0:\mu_{Q4}-\mu_{Q1}=0$ and
    $H_1:\mu_{Q4}-\mu_{Q1}\ne 0$, using a two-sided Welch t-test at a reference
    significance level of 0.05. Welch does not require equal group variances:

    \[
    t = \frac{\overline L_{Q4}-\overline L_{Q1}}
    {\sqrt{s_{Q4}^2/n_{Q4}+s_{Q1}^2/n_{Q1}}}.
    \]

    Independent-country reference inference is a strong assumption here: countries
    share regional histories, environments and institutions. The group mean gap
    remains a valid description of these included countries even when a wider
    inferential interpretation is not justified.
    """)
    code("""
    display(tables['quartile_summary'])
    display(Image(filename=str(figures['04_gdp_quartile_comparison'])))

    low = countries.loc[countries['gdp_quartile'].eq('Q1 lowest GDP'), 'life_expectancy']
    high = countries.loc[countries['gdp_quartile'].eq('Q4 highest GDP'), 'life_expectancy']
    welch = stats.ttest_ind(high, low, equal_var=False, alternative='two-sided')
    interval = welch.confidence_interval(confidence_level=0.95)
    display(pd.DataFrame([{
        'mean_gap_years': high.mean() - low.mean(),
        'Welch_t': welch.statistic,
        'degrees_of_freedom': welch.df,
        'reference_p_value': f'{welch.pvalue:.3e}',
        'reference_CI_lower': interval.low,
        'reference_CI_upper': interval.high
    }]))
    print(f'Welch reference p-value: {welch.pvalue:.3e}')
    """)
    code("""
    ci = metrics['welch_difference_ci95']
    display(Markdown(
        f"The highest GDP quartile averages **{metrics['quartile_high_mean']:.2f} years**, "
        f"versus **{metrics['quartile_low_mean']:.2f} years** in the lowest. "
        f"The observed mean gap is **{metrics['quartile_mean_difference_years']:.2f} years**, "
        f"with a Welch 95% reference interval of **[{ci[0]:.2f}, {ci[1]:.2f}] years**. "
        "The small reference p-value is not the probability that the null is true. "
        "It does not establish that GDP caused this gap or eliminate confounding."
    ))
    """)
    md(r"""
    ## 6. Resampling and sensitivity

    **Country-pair bootstrap:** draw $n$ country rows with replacement, keeping
    GDP and life expectancy paired; recompute rho and the doubling contrast;
    repeat 2,000 times and take the 2.5th and 97.5th percentiles. This checks
    empirical resampling stability, not all uncertainty in national estimates.

    **Pairing permutation reference test:** shuffle life-expectancy ranks relative
    to GDP ranks 9,999 times. Under exchangeable countries and no pairing
    association, estimate a two-sided p-value using

    \[
    p = \frac{1+\#\{|\rho^{*}|\ge |\rho_{observed}|\}}{B+1}.
    \]

    The plus-one correction prevents a zero Monte Carlo p-value. Regional
    dependence can violate exchangeability, so this is a reference calculation,
    not a randomized-design conclusion. SciPy's Spearman documentation recommends
    considering permutation inference for samples smaller than 500; the default
    asymptotic Spearman p-value is therefore not used as the main reference test.
    """)
    code("""
    display(tables['bootstrap_estimates'].quantile([0.025, 0.5, 0.975]))
    print('Seed:', metrics['seed'])
    print('Permutation resamples:', metrics['permutation_resamples'])
    print('As-or-more-extreme permutations:', metrics['permutation_exceedances'])
    print('Plus-one Monte Carlo p-value:', metrics['spearman_pairing_permutation_pvalue'])
    print('Monte Carlo p-value resolution:', metrics['permutation_pvalue_resolution'])
    """)
    md(r"""
    ### Regional structure

    A strong global association may partly reflect differences between regions.
    Separate regional correlations show whether one pooled number hides different
    patterns. Their unequal sample sizes must remain visible.

    A supplementary descriptive calculation removes each WHO region's mean from
    log GDP and life expectancy. With $x_i=\ln(G_i)$, define
    $\widetilde x_i=x_i-\overline x_{region(i)}$ and
    $\widetilde L_i=L_i-\overline L_{region(i)}$. The common within-region slope is
    $\sum_i\widetilde x_i\widetilde L_i/\sum_i\widetilde x_i^2$.
    This adjusts regional mean differences, not national confounding or all
    geographical dependence. It is not a causal fixed-effects identification.
    """)
    code("""
    display(tables['regional_summary'])
    display(Image(filename=str(figures['05_regional_associations'])))
    display(pd.DataFrame({
        'comparison': ['Global descriptive log-GDP fit', 'Within-region descriptive fit'],
        'fitted_years_per_doubling': [
            metrics['years_per_gdp_doubling'],
            metrics['within_region_years_per_doubling']
        ]
    }))
    """)
    md("""
    The association is positive in every reported region, but it is weaker in
    Africa and the Americas than in the global pooled comparison. The regional
    estimates are not equally precise; South-East Asia includes only nine
    countries. The within-region fitted doubling contrast is smaller than the
    global contrast, consistent with regional composition accounting for part of
    the pooled pattern. Other explanations remain unresolved.

    ### Influential observations

    The following checks are reported separately from the primary analysis:
    remove GDP observations outside the 1st/99th percentiles; omit the Central
    African Republic; and leave out each country in turn. None of these checks
    silently changes the main analysis population.
    """)
    code("""
    display(tables['sensitivity_checks'])
    display(Markdown(
        f"Across all {len(countries)} leave-one-country-out calculations, rho ranges "
        f"from **{metrics['leave_one_out_rho_min']:.3f} to {metrics['leave_one_out_rho_max']:.3f}**. "
        "No single omitted country reverses the positive rank association. "
        "This does not test the effect of missing countries or remove common regional confounders."
    ))
    """)
    md("""
    ## 7. Bulgaria: similar economic scale, different health outcomes

    To make the aggregate pattern concrete, select the five countries closest to
    Bulgaria by **absolute difference in log GDP per capita**, then show Bulgaria
    alongside them. The selection rule uses GDP alone, not life expectancy.
    Provider-reported WHO bounds are shown to distinguish measurement uncertainty
    from the bootstrap stability intervals used for the cross-country association.
    These bounds are not labeled with a confidence level absent from the raw
    response.
    """)
    code("""
    display(tables['bulgaria_and_gdp_peers'][[
        'country', 'gdp_ppp_per_capita', 'life_expectancy', 'who_lower', 'who_upper'
    ]])
    display(Image(filename=str(figures['06_bulgaria_and_gdp_peers'])))
    display(Markdown(
        f"Bulgaria's 2019 GDP is **{metrics['bulgaria_gdp_ppp_per_capita']:,.0f}** "
        f"constant-2021 PPP international dollars per person, and its WHO life-expectancy "
        f"estimate is **{metrics['bulgaria_life_expectancy']:.1f} years**. "
        f"It lies **{abs(metrics['bulgaria_residual_years']):.1f} years below** the global "
        "log-GDP fitted line. The selected peers differ in longevity despite relatively close GDP levels. "
        "The comparison is descriptive: a residual is not a health-system performance score, "
        "and the countries are not matched on demographics, institutions or other confounders."
    ))
    """)
    md("""
    ## 8. Conclusions

    The evidence supports a coherent but limited story: **material prosperity and
    longevity move together across the included countries, while national health
    outcomes cannot be reduced to economic output alone**. The rank association
    is strong; the log form describes the cross-country pattern better than a
    straight line in raw GDP; and the observed extreme-quartile gap is large.
    Regional variation, country residuals and the Bulgaria peer comparison show
    why the global average is not an explanation for every country.
    """)
    code("""
    display(pd.DataFrame([
        {'finding': 'Included country pairs', 'result': str(metrics['countries'])},
        {'finding': 'Spearman rank association', 'result': f"{metrics['spearman_rho']:.3f}"},
        {'finding': 'Raw / log GDP in-sample R²', 'result': f"{metrics['raw_linear_r_squared']:.3f} / {metrics['log_linear_r_squared']:.3f}"},
        {'finding': 'Top-minus-bottom quartile mean gap', 'result': f"{metrics['quartile_mean_difference_years']:.2f} years"},
        {'finding': 'Fitted doubling contrast: global / within-region', 'result': f"{metrics['years_per_gdp_doubling']:.2f} / {metrics['within_region_years_per_doubling']:.2f} years"},
        {'finding': 'Bulgaria life expectancy', 'result': f"{metrics['bulgaria_life_expectancy']:.1f} years"}
    ]))
    """)
    md("""
    ### Limits of the claims

    - **Association and confounding:** education, institutions, healthcare,
      inequality, historical conditions and other factors may relate to both
      variables. Higher GDP may also reflect better population health. The
      direction and mechanisms are not identified here.
    - **Country-level aggregation:** relationships between countries do not
      establish relationships between individuals. GDP per capita conceals
      within-country inequality; life expectancy conceals subgroup differences.
    - **Coverage:** six WHO countries have missing GDP. Directory territories and
      small economies also differ in WHO coverage. Missingness is not assumed
      random; the report does not rank or fill omitted countries.
    - **Uncertainty:** GDP PPP and WHO life expectancy are estimates, potentially
      revised. Country-pair bootstrap intervals do not capture all provider
      uncertainty or geographical dependence. The sample is not a random draw
      from a well-defined independent-country population.
    - **Reference inference:** the Welch and pairing-permutation p-values assume
      forms of independence or exchangeability. They are exploratory reference
      calculations. The emphasis is on effects, patterns, assumptions and
      robustness, not a binary declaration of significance.
    - **Time and scope:** this is a frozen 2019 cross-section retrieved in 2026,
      not a description of current quality of life. The two measured dimensions
      do not include happiness, freedom, safety, environment or all other parts
      of quality of life.

    **Next steps:** add independently sourced education, inequality or healthcare
    measures; use a justified longitudinal design; assess coverage and regional
    dependence explicitly. A forecasting or causal project would require a
    different validation or identification strategy.
    """)
    md("""
    ## 9. Reproducibility and saved outputs

    `data/raw/` holds the original responses and checksum manifest.
    `data/processed/` holds the merged table, the full inclusion audit and data-quality
    counts. `results/tables/` holds quartile and regional summaries, bootstrap
    draws, sensitivity checks, model residuals and the Bulgaria comparison.
    `results/figures/` holds the seven static figures.

    From the repository directory, `python scripts/run_analysis.py` reproduces
    the tables and figures without network access. `python scripts/validate_project.py`
    independently compares processed values against the raw source records.
    This notebook can be restarted and run from its first cell.

    `results/environment.json` records the software versions used by the
    reproduction scripts. `python scripts/validate_notebook.py` checks the saved
    execution, seven embedded figures and a fingerprint of report sources,
    analysis modules and the source manifest. A changed module requires a fresh
    execution. The automated test sequence is described in `docs/validation.md`.
    """)
    code("""
    import subprocess

    validation = subprocess.run(
        [sys.executable, str(ROOT / 'scripts/validate_project.py')],
        cwd=ROOT, capture_output=True, text=True
    )
    print(validation.stdout)
    if validation.returncode:
        print(validation.stderr)
    validation.check_returncode()
    print('Exported figure count:', len(figures))
    """)
    md("""
    ## 10. References and attribution

    1. World Bank. *World Development Indicators: GDP per capita, PPP (constant
       2021 international dollars), NY.GDP.PCAP.PP.KD*. 2019 observations,
       retrieved 11 December 2026. [Indicator](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD)
       and [methodology](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NY.GDP.PCAP.PP.KD).
    2. World Health Organization. *Global Health Observatory: life expectancy at
       birth, WHOSIS_000001, both sexes*. 2019 observations, retrieved 11 December
       2026. [Indicator](https://data.who.int/indicators/i/90E2E48),
       [methodology](https://www.who.int/data/gho/data/indicators/indicator-details/GHO/life-expectancy),
       and [API documentation](https://www.who.int/data/gho/info/gho-odata-api).
    3. SciPy documentation. [Spearman correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html)
       and [Welch independent-sample t-test](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html).
    4. Software University course materials: *Data Visualization and Exploratory
       Data Analysis* and *Hypothesis Testing*, supplied with the course.

    Data attribution and transformations are documented in `docs/data_sources.md`.
    World Bank and WHO retain their respective data terms; their names identify
    data provenance and do not imply endorsement. No provider logos are used.

    **Development assistance:** OpenAI Codex assisted with the initial code and
    prose drafts. Statistical results in this notebook are computed from the
    supplied source snapshots rather than invented examples.
    """)

    notebook = nbf.v4.new_notebook(cells=cells)
    notebook.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.14.6"},
    }
    destination = ROOT / "analysis.ipynb"
    nbf.write(notebook, destination)
    print(f"Built {destination} ({len(cells)} cells)")


if __name__ == "__main__":
    build()
