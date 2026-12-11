# Data sources and provenance

## Independent measurement sources

The two substantive sources measure different constructs using different production processes. World Bank national accounts and purchasing-power comparisons supply economic output. WHO mortality estimates and life tables supply longevity. The country directory is supplementary World Bank metadata and is not counted as another independent dataset.

### World Bank

- Indicator: `NY.GDP.PCAP.PP.KD`.
- Definition: GDP per capita, purchasing power parity, constant 2021 international dollars. PPP adjusts for price-level differences; constant prices adjust the monetary reference basis. GDP per capita is not household income and does not describe its distribution.
- Reference year: 2019. The 2021 unit base does not mean that observations refer to 2021.
- [Indicator](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD).
- [Full WDI metadata](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NY.GDP.PCAP.PP.KD).
- [World Bank dataset terms](https://data.worldbank.org/summary-terms-of-use): default CC BY 4.0 with additional terms, subject to indicator-specific notices.
- API `lastupdated` in the saved response: 2026-11-11.

Attribution: Source: World Bank, World Development Indicators, GDP per capita, PPP (constant 2021 international dollars), 2019 observations, retrieved 11 December 2026. Project transformations: aggregate exclusion, code/year join, complete-case selection and natural-log transformation.

### World Health Organization

- Indicator: `WHOSIS_000001`, life expectancy at birth in years.
- Selected records: `SpatialDimType = COUNTRY`, `Dim1 = SEX_BTSX`, `TimeDim = 2019`.
- This is period life expectancy: longevity implied by the mortality pattern of the reference period, not the observed eventual lifespan of a 2019 birth cohort.
- The saved response contains point estimates and provider-reported `Low`/`High` bounds. Bounds are retained without assigning a confidence level that is not specified in the raw response.
- [WHO indicator](https://data.who.int/indicators/i/90E2E48).
- [Indicator methodology](https://www.who.int/data/gho/data/indicators/indicator-details/GHO/life-expectancy).
- [GHO OData API](https://www.who.int/data/gho/info/gho-odata-api).
- [WHO dataset terms](https://data.who.int/about/data/terms-and-conditions): default CC BY 4.0 with additional terms unless otherwise indicated.

Attribution: World Health Organization, Global Health Observatory, life expectancy at birth (both sexes), 2019 observations, retrieved 11 December 2026 through the WHO GHO API. Project transformations: country/sex/year filtering and ISO3/year join. The analysis is independent and is not endorsed by WHO.

The methodological web page describes an earlier release's coverage; the frozen API snapshot is the authority for row counts in this project. It contains 185 both-sex country observations for 2019. All point estimates are retained as supplied. The unusually low Central African Republic estimate is flagged for discussion and a sensitivity analysis, not silently replaced with a value from a different release or provider.

## Snapshot integrity and exclusions

`data/raw/manifest.json` records exact request URLs, retrieval date, byte sizes and SHA-256 checksums. Reproduction uses these frozen responses; live downloads can produce revised estimates and constitute a new data version.

The country directory contains 217 nonaggregate country/economy entities, some of which are territories or small economies outside the available WHO estimate set. This directory is an audit universe, not a claim that every entity is a separate sovereign state or eligible for WHO estimates.

For 2019, 179 of 185 WHO country estimates match nonmissing GDP. The six WHO countries without matching GDP are Cuba, Eritrea, the Democratic People's Republic of Korea, South Sudan, Venezuela, and Yemen. They remain visible in the coverage audit. Exclusion is not assumed to be random; conclusions are limited to included countries.

## Scope of redistribution

Original snapshots are attributed to their providers. Project code and derived tables do not replace or expand the providers' data terms. Neither provider's logo is used. The repository documents links to the applicable terms so that recipients can check them.

