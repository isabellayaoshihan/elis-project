# Data dictionary

The accompanying [CSV dictionary](docs/data_dictionary.csv) documents all 22 columns of [`results/analysis_dataset.csv`](results/analysis_dataset.csv), in file order. The CSV also records reference periods, analytical roles, expected ranges, missing-value rules, and observed missing counts for the committed snapshot. The dataset has one row per screened county or county equivalent (3,080 rows in the committed snapshot). Identifiers are strings, not numbers. Rates and shares are expressed on a 0–100 scale, except `inmigrant_cv`, which is a ratio. A nonpositive denominator produces a missing rate. Missing or zero in-migrant estimates are not classified as reliable. Missing values are represented by empty CSV fields, not zeros.

ACS estimates pool 2020–2024 responses. Mobility refers to residence one year before the survey, not cumulative five-year migration. Nonmovers lived in the same house one year earlier; birthplace is a state-level proxy, not proof of long-term county residence. Work from home is measured contemporaneously with migration. See [analysis code](scripts/analyze.py) for formulas.

## Analysis variables (all 22 columns)

| Variable | Type | Unit | Definition and derivation | Missing in snapshot |
|---|---|---|---|---:|
| `county_fips` | string | 5-digit FIPS | County or county-equivalent identifier; preserve leading zeros; `county_fips padded to 5 digits` | 0 |
| `county_name` | string | text | County and state name; `NAME` | 0 |
| `state_fips` | string | 2-digit FIPS | State identifier; preserve leading zeros; `state padded to 2 digits` | 0 |
| `population` | integer | persons | Total population; regression weight; `B01003_001E` | 0 |
| `unemployment_rate_2015_2019` | number | percent | Mean annual unemployment rate, requiring all five years; `mean of annual unemployment rates, 2015–2019` | 0 |
| `real_gdp_cagr_2015_2019` | number | percent per year | Compound annual growth in real GDP, using positive endpoints in thousands of chained 2017 dollars; `100*((GDP2019/GDP2015)^(1/4)-1)` | 0 |
| `population_1plus` | integer | persons | Population aged one year or older; `B07001_001E` | 0 |
| `interstate_inmigrants` | integer | persons | Residents aged 1+ who lived in another state one year earlier; `B07001_065E` | 0 |
| `interstate_inmigration_rate` | number | percent | Share of population aged 1+ who moved from another state in the preceding year; `100*B07001_065E/B07001_001E` | 0 |
| `inmigrant_cv` | number | ratio | Coefficient of variation of interstate in-migrant estimate; undefined for zero estimate; `(B07001_065M/1.645)/B07001_065E` | 37 |
| `inmigrant_reliable` | boolean | true/false | True when CV is at most 0.40; missing CV is false; `inmigrant_cv <= 0.40` | 0 |
| `wfh_share` | number | percent | Share of workers aged 16+ who worked from home; `100*B08301_021E/B08301_001E` | 0 |
| `ba_plus_share_nonmovers` | number | percent | Nonmovers aged 25+ with bachelor’s degree or higher; `100*(B07009_011E+B07009_012E)/B07009_007E` | 0 |
| `ba_plus_share_interstate` | number | percent | Interstate in-migrants aged 25+ with bachelor’s degree or higher; `100*(B07009_029E+B07009_030E)/B07009_025E` | 48 |
| `age20_34_share_nonmovers` | number | percent | Nonmovers aged 1+ who are aged 20–34; `100*(B07001_021E+B07001_022E+B07001_023E)/B07001_017E` | 0 |
| `age20_34_share_interstate` | number | percent | Interstate in-migrants aged 1+ who are aged 20–34; `100*(B07001_069E+B07001_070E+B07001_071E)/B07001_065E` | 37 |
| `born_other_state_share` | number | percent | Residents born in another U.S. state as share of all residents; `100*(B06001_025E)/B06001_001E` | 0 |
| `ba_plus_share_born_in_state` | number | percent | Residents aged 25+ born in state of residence with bachelor’s or higher; `100*(B06009_011E+B06009_012E)/B06009_007E` | 0 |
| `ba_plus_share_born_other_state` | number | percent | Residents aged 25+ born in another U.S. state with bachelor’s or higher; `100*(B06009_017E+B06009_018E)/B06009_013E` | 0 |
| `age18_34_share_born_in_state` | number | percent | Residents born in state of residence who are aged 18–34; `100*(B06001_016E+B06001_017E)/B06001_013E` | 0 |
| `age18_34_share_born_other_state` | number | percent | Residents born in another U.S. state who are aged 18–34; `100*(B06001_028E+B06001_029E)/B06001_025E` | 0 |
| `gdp_growth_extreme` | boolean | true/false | True outside inclusive 1st–99th percentile of screened county GDP growth; `not between empirical 0.01 and 0.99 quantiles` | 0 |

## Integrated input: `data/integrated/county_screened.csv` and `county_join_audit.csv`

The complete [integrated column dictionary](docs/integrated_data_dictionary.csv) lists every column in file order, including all 488 ACS estimate and MOE fields. The first 492 columns also match the raw and cleaned ACS files. The [additional tables dictionary](docs/additional_tables_dictionary.csv) covers the cleaned economic tables, crosswalk, exclusions and five analytical result tables.

The integrated files retain the 492 ACS columns (four identifiers and 244 estimate/MOE pairs), plus the following 12 integration fields. The audit table has 3,144 county records; the screened table retains 3,080. The exclusions file lists the 64 excluded records and their reasons.

| Field | Type | Meaning |
|---|---|---|
| county_fips | string | Five-digit county FIPS |
| NAME | string | ACS county name |
| state | string | Two-digit state FIPS |
| county | string | Three-digit county code |
| bls_years_2015_2019 | number | Count of nonmissing annual unemployment rates in 2015–2019 |
| unemployment_rate_mean_2015_2019_pct | number | Mean of five annual rates; missing if fewer than five |
| real_gdp_2015_k_2017usd | number | 2015 real GDP, thousands of chained 2017 dollars |
| real_gdp_2019_k_2017usd | number | 2019 real GDP, same units |
| bea_footnoted | boolean | BEA geography footnote flag |
| real_gdp_cagr_2015_2019_pct | number | 100 × ((2019 GDP / 2015 GDP)^(1/4) − 1), positive endpoints only |
| match_type | string | BEA crosswalk match category (e.g., direct or combined_unit) |
| bea_fips | string | BEA geographic identifier; preserve leading zeros |
| acs_period | string | Pooled ACS window and mobility reference period |
| exclusion_reasons | string | Semicolon-separated screening reasons; blank when eligible |
| geography_review | string | Geography review decision or not_flagged |
| screened_sample_eligible | boolean | True when no exclusion reason applies |

### ACS source variables

Each `TABLE_NNNE` is a population or worker count estimate; its paired `TABLE_NNNM` is the published 90% margin of error in the same units. Controlled MOE codes are blank after cleaning; they are not zero. Exact official labels and category definitions for **every** ACS column are available in the Census variable catalogs below. These catalogs apply to the raw, cleaned and integrated files.

| Table | Variable index range | Universe / topic | Official variable catalog |
|---|---|---|---|
| B01003 | 001 | Total population | [Census](https://api.census.gov/data/2024/acs/acs5/groups/B01003.html) |
| B07001 | 001–096 | Population 1+, geographical mobility by age | [Census](https://api.census.gov/data/2024/acs/acs5/groups/B07001.html) |
| B07009 | 001–036 | Population 25+, geographical mobility by educational attainment | [Census](https://api.census.gov/data/2024/acs/acs5/groups/B07009.html) |
| B08301 | 001–021 | Workers 16+, means of transportation to work | [Census](https://api.census.gov/data/2024/acs/acs5/groups/B08301.html) |
| B06001 | 001–060 | Place of birth by age | [Census](https://api.census.gov/data/2024/acs/acs5/groups/B06001.html) |
| B06009 | 001–030 | Population 25+, place of birth by educational attainment | [Census](https://api.census.gov/data/2024/acs/acs5/groups/B06009.html) |

For source cleaning and screening details see [ACS documentation](quality_assessment/acs_README.md), [BEA report](quality_assessment/bea_cleaning_report.txt), [BLS report](quality_assessment/bls_cleaning_report.txt), and [integration report](quality_assessment/integration_recheck.md). The [integration manifest](quality_assessment/integration_manifest.json) records input checksums and source commit.

## Snapshot checks

See [metadata validation](docs/metadata_validation.md) for the reviewed commit, header checks and actual missing counts.

## File-level keys and grain

| File | Record grain / key |
|---|---|
| [Clean ACS](data/processed/acs_2024_county_clean.csv) | County; `county_fips` |
| [Clean LAUS](data/processed/bls_laus_clean.csv) | County-year; `fips`, `year` |
| [Clean BEA](data/processed/bea_cagdp1_clean.csv) | BEA geography-year; `bea_fips`, `year` |
| [BEA crosswalk](data/processed/bea_fips_crosswalk.csv) | BEA-to-ACS mapping; combined units have multiple member counties |
| [County join audit](data/integrated/county_join_audit.csv) | County; `county_fips` |
| [County screened](data/integrated/county_screened.csv) | County; `county_fips` |
| [Analysis dataset](results/analysis_dataset.csv) | County; `county_fips` |

Read FIPS columns as strings. The full CSV companions define each cleaned, integrated and analysis field, not just the variables used in regressions.
