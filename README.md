# County Economic Conditions and Interstate Migration

IS 477 course project, Fall 2026, University of Illinois Urbana-Champaign

## Contributors

- **Isabella Yao** ([@isabellayaoshihan](https://github.com/isabellayaoshihan)): data collection and acquisition for ACS and BLS (Module 4), storage and organization (Module 2), BLS quality assessment and cleaning (Modules 10 to 12), Snakemake workflow, software dependencies, and environment setup instructions (Modules 13 and 14), workflow testing, repository documentation reorganization, and file path consistency verification.
- **Eric Shi** ([@HongyouEric](https://github.com/HongyouEric)): ACS quality assessment and cleaning (Modules 10 to 12), county geography review, data integration, and integration verification (Modules 7 and 8), machine-readable descriptive metadata, data dictionaries, metadata validation, and data licensing documentation (Modules 3 and 15).
- **Susu Tran** ([@susutran](https://github.com/susutran)): BEA acquisition, quality assessment, cleaning, and BEA to county crosswalk (Modules 4 and 10 to 12), data lifecycle mapping and ethics review (Modules 1 and 3), ACS place of birth extension, nalysis, visualization, and analysis findings handoff documentation.
- **Lyric Li** ([@ZehuiLi123](https://github.com/ZehuiLi123)): project plan revision based on Milestone 2 feedback, interim status report, comparison of excluded and retained counties after integration (Module 10), metadata, data dictionary, and licensing (Modules 3 and 15), and this final report

## Summary

This project studies whether the economic condition of a U.S. county before the COVID-19 pandemic is related to how many people moved into that county from other states during the pandemic years. With the rise of remote work, many people had more freedom to choose where to live. We wanted to see whether people still moved toward stronger labor markets, and how movers differ from people who stayed.

We focused on three research questions:

- **RQ1:** Across U.S. counties, are a lower average unemployment rate and faster real GDP growth in 2015 to 2019 associated with a higher interstate in-migration rate in 2020 to 2024?
- **RQ2:** How do residents who moved in from another state differ from residents who did not move, in age and in the share holding a bachelor's degree or higher?
- **RQ3:** Does the relationship in RQ1 change when we account for the share of workers who work from home?

To answer these questions, we built a county-level dataset from three government sources. The American Community Survey (ACS) 2024 5-Year Estimates from the U.S. Census Bureau provide migration, age, education, place of birth, and work from home data for each county. The Local Area Unemployment Statistics (LAUS) from the U.S. Bureau of Labor Statistics (BLS) provide annual unemployment rates. The county GDP table CAGDP1 from the U.S. Bureau of Economic Analysis (BEA) provides annual real GDP. The three datasets were joined using five-digit county FIPS codes. The economic measures cover 2015 to 2019 and the migration measures cover 2020 to 2024, so the predictors are measured before the outcome.

Each dataset has its own acquisition script with a SHA-256 checksum, its own quality assessment script, and its own cleaning script. The main data quality challenge came from the national scale of the project, because the three agencies do not always define counties in the same way. BEA combines 51 Virginia counties and independent cities into 23 reporting units, reports Connecticut's new planning regions only from 2024, and combines Maui and Kalawao in Hawaii. We reviewed all 79 affected counties using official Census and BEA documentation, excluded 64 of them, and kept 15. The final analysis table contains 3,080 counties covering 97.8% of the population of the 50 states and DC. A separate verification script recalculates every predictor from the raw files and confirms that no source value was changed during integration. The full workflow is automated with Snakemake and can be reproduced from a fresh clone without API keys.

The main findings are:

- **RQ1:** Counties with lower unemployment and faster GDP growth before the pandemic had higher interstate in-migration afterward. In the population-weighted model, each additional percentage point of 2015 to 2019 unemployment is associated with a 0.22 point lower in-migration rate (p < 0.001), and each additional point of annual real GDP growth is associated with a 0.07 point higher rate (p = 0.001). Both results remain after the robustness checks, although the two predictors explain only about 6% of the variation across counties.
- **RQ2:** Recent interstate movers are more educated and younger than residents who did not move. Among movers, 49.7% hold a bachelor's degree or higher, compared with 35.0% of nonmovers, and 39.0% are aged 20 to 34, compared with 17.9% of nonmovers.
- **RQ3:** Counties with a higher share of remote workers have higher in-migration. Adding the work from home share reduces the unemployment coefficient by about a quarter and cuts the GDP growth coefficient in half, so it is no longer statistically significant.

These results describe associations across counties and should not be interpreted as causal effects.

## Data Profile

All three datasets are published by U.S. federal agencies and cover every county in the 50 states and the District of Columbia. The table below summarizes their main characteristics.

| | ACS 2024 5-Year | BLS LAUS | BEA CAGDP1 |
|---|---|---|---|
| Publisher | U.S. Census Bureau | U.S. Bureau of Labor Statistics | U.S. Bureau of Economic Analysis |
| Acquisition script | [`acquire_acs.py`](scripts/acquire_acs.py) | [`acquire_bls.py`](scripts/acquire_bls.py) | [`acquire_bea.py`](scripts/acquire_bea.py) |
| Raw file | [`acs_2024_county_full.csv`](data/raw/acs_2024_county_full.csv) | [`bls_laus_2015_2024_annual.json`](data/raw/bls_laus_2015_2024_annual.json) | [`bea_cagdp1_county.csv`](data/raw/bea_cagdp1_county.csv) |
| Checksum | [`.sha256`](data/raw/acs_2024_county_full.sha256) | [`.sha256`](data/raw/bls_laus_2015_2024_annual.sha256) | [`.sha256`](data/raw/bea_cagdp1_county.sha256) |
| Format | JSON from the API, stored as CSV | JSON | JSON from the API, stored as CSV |
| Time coverage | 2020 to 2024, pooled into one estimate | 2015 to 2024, annual averages | 2015 to 2024, annual |
| Geographic unit | County | County | County or combined county unit |
| Raw size | 3,222 rows, 492 columns | 12,884 series, 128,800 observations | 62,540 rows, 3,127 geographies |
| Join key | `county_fips` | FIPS code inside the series ID | `GeoFips` |

### American Community Survey (ACS) 2024 5-Year Estimates

The ACS is an ongoing survey conducted by the U.S. Census Bureau. The 5-Year Estimates combine survey responses collected from 2020 to 2024, which makes estimates available for every county, including small counties. The acquisition script [`acquire_acs.py`](scripts/acquire_acs.py) retrieves six detailed tables from the Census Data API (`https://api.census.gov/data/2024/acs/acs5`):

| Table | Content | Universe | Use in this project |
|---|---|---|---|
| B01003 | Total population | All persons | Weight in the main models |
| B07001 | Geographical mobility in the past year by age | Population aged 1 and over | RQ1 outcome and RQ2 age comparison |
| B07009 | Geographical mobility in the past year by educational attainment | Population aged 25 and over | RQ2 education comparison |
| B08301 | Means of transportation to work, including worked from home | Workers aged 16 and over | RQ3 |
| B06001 | Place of birth by age | All persons | RQ2 lifetime comparison |
| B06009 | Place of birth by educational attainment | Population aged 25 and over | RQ2 lifetime comparison |

The raw file contains 244 variables, and each variable has an estimate column (`E`) and a margin of error column (`M`) at the 90% confidence level. The 3,222 rows include 3,144 counties in the 50 states and the District of Columbia and 78 municipios in Puerto Rico. The main variable for RQ1 is `B07001_065E`, the number of residents who lived in a different state one year earlier. Because the survey responses are pooled, the in-migration rate represents an average one-year rate for 2020 to 2024 rather than the total number of moves over five years.

### BLS Local Area Unemployment Statistics (LAUS)

LAUS provides monthly and annual labor force estimates for U.S. counties. The acquisition script [`acquire_bls.py`](scripts/acquire_bls.py) uses the county list in the raw ACS file to build a series ID for each county and each of four measures: unemployment rate, number unemployed, number employed, and labor force. It then requests annual averages for 2015 to 2024 from the BLS Public Data API v2. Because the API accepts at most 50 series per request, the 12,884 series are downloaded in 258 batches and saved together in one JSON file. Each series ID contains the county FIPS code and a measure code. The raw file covers 3,221 FIPS codes, including 78 in Puerto Rico. We use the 2015 to 2019 unemployment rate as the labor market predictor for RQ1.

### BEA County GDP (CAGDP1)

CAGDP1 is the BEA table that reports GDP for counties and metropolitan areas. The acquisition script [`acquire_bea.py`](scripts/acquire_bea.py) retrieves two measures from the [BEA API](https://apps.bea.gov/API/) (`https://apps.bea.gov/api/data`, Regional dataset) for every county and year from 2015 to 2024: real GDP in thousands of chained 2017 dollars (LineCode 1) and current-dollar GDP in thousands of dollars (LineCode 3). We use real GDP so that price changes are not counted as economic growth, and we calculate the compound annual growth rate from 2015 to 2019 as the second predictor for RQ1. Most of the 3,127 geographies are single counties. BEA also reports 24 combined units, 23 in Virginia and one in Hawaii, and reports both the eight old Connecticut counties and the nine new planning regions.

### Integrated Dataset

The integration step produces three files in [`data/integrated/`](data/integrated/). The analysis table [`county_screened.csv`](data/integrated/county_screened.csv) contains the 3,080 counties used in the analysis. The audit table [`county_join_audit.csv`](data/integrated/county_join_audit.csv) contains all 3,144 counties with an eligibility flag and the reasons for any exclusion. The file [`integration_exclusions.csv`](data/integrated/integration_exclusions.csv) lists the 64 excluded counties. All columns are defined in the [data dictionary](data_dictionary.md).

### Relationship to the Research Questions

The ACS provides the outcome variable (the interstate in-migration rate), the comparison groups for RQ2, and the work from home share for RQ3. LAUS and BEA provide the two economic predictors measured before the pandemic. The ACS does not include county GDP, and the BLS and BEA data do not include migration, so all three datasets are needed to answer the research questions.

### Ethical and Legal Constraints

All three datasets are works of the U.S. federal government and are in the public domain, so the raw files can be shared in this repository. The Census Bureau's API terms require the statement "This product uses the Census Bureau Data API but is not endorsed or certified by the Census Bureau," which is included in the [Licenses and Metadata](#licenses-and-metadata) section. BLS and BEA ask users to cite the data source and not to imply endorsement. The data are county-level aggregates and do not contain any individual records, so the privacy risk is low. In addition, the Census Bureau applies disclosure avoidance methods to the ACS before publication. Each API requires a free personal key. The keys are stored in a local `api_keys.txt` file, which is excluded through [`.gitignore`](.gitignore) and is never committed to the repository. No Kaggle datasets were used.

## Data Quality

Each dataset was assessed before integration with its own script, and the joined table was assessed again after integration. The pre-integration reports are [`acs_quality_report.txt`](quality_assessment/acs_quality_report.txt) (with [`acs_column_quality.csv`](quality_assessment/acs_column_quality.csv)), [`bls_quality_report.txt`](quality_assessment/bls_quality_report.txt), and [`bea_quality_report.txt`](quality_assessment/bea_quality_report.txt). They are produced by [`acs_quality_assessment.py`](scripts/acs_quality_assessment.py), [`bls_quality_assessment.py`](scripts/bls_quality_assessment.py), and [`bea_quality_assessment.py`](scripts/bea_quality_assessment.py). After integration, [`check_integration.py`](scripts/check_integration.py) and [`compare_excluded_counties.py`](scripts/compare_excluded_counties.py) produce [`integration_verification.json`](quality_assessment/integration_verification.json) and [`excluded_vs_retained.md`](quality_assessment/excluded_vs_retained.md).

### Accuracy

Every raw file matched its stored SHA-256 checksum. The quality checks found no invalid FIPS codes, no duplicate keys, no unexpected nonnumeric or negative values in the ACS or BEA data, and no BLS unemployment rate outside the range of 0 to 100. We cannot verify the agencies' estimates directly, but we checked whether the values are internally consistent. For BLS, all 31,420 eligible county-year observations passed the labor force identity and unemployment rate arithmetic checks using the documented screening tolerances. The analysis script also confirms that the components of the selected ACS tables add up to their corresponding totals.

Two accuracy problems required action. First, BEA stores 268 suppressed values (0.43% of cells, marked as `(NA)`) as zero, which would produce incorrect growth rates. Second, the ACS publishes some margins of error as the code -555555555, which could be read as a large negative number. In addition, BEA reports 77 county-years with changes in real GDP larger than 50% in either direction, mostly in small Texas energy counties. These are published values rather than errors, so we kept them and tested whether they affect the results.

### Completeness

Within the 50 states and the District of Columbia, the ACS has no missing estimates. All 34,632 blank cells in the raw ACS file are in the 78 Puerto Rico rows. BLS has 15,705 of the 15,715 expected unemployment rates for 2015 to 2019 (99.94%). The 10 missing values belong to two Alaska areas that were created in 2019, and Kalawao County, Hawaii has no BLS series. BEA has no real GDP for 2015 or 2019 for 14 geographies, which are Connecticut planning regions and Alaska areas. A further completeness issue is the reliability of the ACS estimates. The estimated number of interstate in-migrants has a coefficient of variation above 40%, a common threshold for unreliable estimates, in 771 of the 3,080 analysis counties, and 37 counties report zero in-migrants.

### Timeliness

The three datasets were released between 2025 and early 2026 and are the most recent versions available. The ACS combines responses from 2020 to 2024, while LAUS and BEA report single years. We measure both predictors over 2015 to 2019 so that they come before the outcome period. The work from home share comes from the same 2020 to 2024 survey as the outcome, so RQ3 treats it as a characteristic measured at the same time. The agencies also revise past estimates. When the data were downloaded again on December 7, 2026, some BEA GDP values had changed. The main findings did not change, but the p-value for GDP growth in the unweighted robustness model changed from 0.034 to 0.055. The raw files and checksums committed to the repository preserve the version of the data used for the reported results.

### Consistency

All three datasets use five-digit FIPS codes, but the same code does not always refer to the same area. Of the 3,144 counties, 3,091 match directly across the three sources. The others are affected by BEA's 24 combined units covering 53 counties, Connecticut's change from 8 counties to 9 planning regions, and boundary changes in Alaska. Units are consistent within each dataset, and BEA reports all GDP values in thousands of dollars. The reliability of the estimates is not consistent across counties, because ACS sampling error is much larger in small counties. For this reason, the main model weights counties by population.

### After Integration

The integrated dataset was evaluated across four quality dimensions:

- **Accuracy:** All 492 ACS columns were checked against the raw data, and the unemployment averages and GDP growth rates were independently recalculated from their original sources.
- **Completeness:** The audit table retains all 3,144 in-scope ACS counties. The final analysis includes 3,080 counties, covering 97.8% of the study population, with documented reasons for all 64 exclusions.
- **Timeliness:** The integrated dataset preserves the intended temporal relationship between the 2015–2019 economic predictors and the 2020–2024 ACS migration outcomes.
- **Consistency:** Five-digit county FIPS codes, geographic definitions, crosswalk membership, unique county identifiers, and the consistency between the audit and screened datasets were verified.
  

| Group | Counties | Share of population | In-migration rate (population weighted) | Bachelor's or higher | Work from home |
|---|---|---|---|---|---|
| Retained | 3,080 | 97.8% | 2.27% | 35.5% | 15.1% |
| Excluded | 64 | 2.2% | 2.84% | 43.8% | 17.5% |

The excluded counties represent a small share of the population, but they have higher education levels and higher in-migration rates. This is mainly because they include counties in Northern Virginia and Connecticut. As a result, our findings may understate in-migration in highly educated, high-income areas. Overall, we consider the integration largely successful because it covers 97.8% of the population, no source value was changed, and every exclusion is documented with an official source.

## Data Cleaning

Each dataset has a cleaning script that is separate from its assessment script, and each cleaning step addresses an issue found during the quality assessment. The raw files are never modified. The cleaning reports are available for [ACS](quality_assessment/acs_cleaning_report.txt), [BLS](quality_assessment/bls_cleaning_report.txt), and [BEA](quality_assessment/bea_cleaning_report.txt).

### ACS ([`acs_clean.py`](scripts/acs_clean.py), output [`acs_2024_county_clean.csv`](data/processed/acs_2024_county_clean.csv))

| Issue found | Cleaning step | Result |
|---|---|---|
| The 78 Puerto Rico rows are outside the project scope and contain all 34,632 blank cells | Removed Puerto Rico | 3,144 counties with no missing estimates |
| Some margins of error are published as the code -555555555 | Exported these values as blank; their locations can still be found in the raw file | 6,740 cells set to blank instead of zero |
| FIPS codes lose leading zeros when read as numbers | Kept `county_fips`, `state`, and `county` as text and checked their format and uniqueness | All 3,144 keys are valid and unique |

After cleaning, the script reloads the output file and compares every cell with the expected value. No values were imputed and no outliers were removed.

### BLS LAUS ([`bls_clean.py`](scripts/bls_clean.py), output [`bls_laus_clean.csv`](data/processed/bls_laus_clean.csv))

| Issue found | Cleaning step | Result |
|---|---|---|
| The FIPS code and measure are stored inside the series ID in a nested JSON file | Split each series ID into a FIPS code and a measure code, then reshaped the data to one row per county and year with one column per measure | 31,430 county-year rows |
| Puerto Rico is outside the project scope, and its 2020 values are marked with `-` | Removed 3,120 Puerto Rico observations | 3,143 counties |
| Two Alaska areas have no records for 2015 to 2019 | Added 10 empty rows so that the missing years remain visible | No values were created |
| Numeric values are stored as text | Converted them to numbers and checked that rates are between 0 and 100 and counts are not negative | All checks passed |

### BEA CAGDP1 ([`bea_clean.py`](scripts/bea_clean.py), outputs [`bea_cagdp1_clean.csv`](data/processed/bea_cagdp1_clean.csv) and [`bea_fips_crosswalk.csv`](data/processed/bea_fips_crosswalk.csv))

| Issue found | Cleaning step | Result |
|---|---|---|
| 268 suppressed values are stored as zero | Recoded them as missing and added a `real_gdp_missing` flag | 134 geography-years missing for each GDP measure |
| Real GDP and current-dollar GDP are stored in separate rows | Reshaped the data to one row per geography and year | 31,270 rows |
| 24 combined units do not match individual ACS counties | Created a crosswalk from each BEA unit to its ACS member counties without dividing the GDP values | 3,091 direct matches, 53 counties in combined units, 12 BEA units without an ACS match |
| Boundary changes are marked with a footnote (`*`) | Stored as a `bea_footnoted` flag for the geography review | 62 footnoted geographies |

## Data Integration

The integration script [`integrate_cleaned.py`](scripts/integrate_cleaned.py) joins the three cleaned datasets in four steps:

1. It checks the raw file checksums and runs the three cleaning scripts again in a temporary folder to confirm that each cleaned file can be reproduced exactly.
2. It calculates each county's average unemployment rate for 2015 to 2019, using only counties with all five years, and each county's real GDP growth rate for 2015 to 2019, `100 × ((GDP2019 / GDP2015)^(1/4) − 1)`, using only direct matches.
3. It applies the [county geography review](quality_assessment/county_geography_review.csv), which records a decision, a reason, and an official source for each of the 79 flagged counties.
4. It joins both economic measures to the ACS data on `county_fips` with a one-to-one check, so the result has exactly one row for each ACS county.

```
ACS (3,144 counties) ───────────┐
BLS summary (3,143 counties) ───┼── county_fips ──► county_join_audit.csv (3,144) ──► county_screened.csv (3,080)
BEA summary via the crosswalk ──┘                                                └─► integration_exclusions.csv (64)
```

| Excluded group | Counties | Reason |
|---|---|---|
| Virginia combined units | 51 | BEA reports one GDP value for several counties and independent cities |
| Connecticut planning regions | 9 | No BEA GDP for 2015 or 2019 |
| Maui and Kalawao, Hawaii | 2 | Combined BEA unit, and Kalawao has no BLS data |
| Chugach and Copper River, Alaska | 2 | Created in 2019, so there are no BLS or BEA data for 2015 to 2019 |

We excluded these counties instead of splitting or combining the data. Combining the ACS and BLS data into BEA's units would change the unit of analysis for part of the sample, and assigning one combined growth rate to several counties would give different places the same value. The 15 reviewed counties that we kept, in Alaska, Colorado, South Dakota, and Virginia, had boundary or code changes before 2015 that do not affect our study period. The full integration log is in [`integration_recheck.md`](quality_assessment/integration_recheck.md), and the checksums of all input files are in [`integration_manifest.json`](quality_assessment/integration_manifest.json).

## Findings

The analysis script [`analyze.py`](scripts/analyze.py) uses weighted least squares regression with county population as the weight and robust (HC1) standard errors. All results are available in [`analysis_summary.md`](results/analysis_summary.md) and [`rq1_rq3_models.csv`](results/rq1_rq3_models.csv), and the figures are produced by [`visualize.py`](scripts/visualize.py).

### RQ1: Pre-Pandemic Labor Markets and In-Migration

The population-weighted interstate in-migration rate is 2.27% per year, and the median county rate is 1.68%. Both lower unemployment and faster GDP growth are associated with higher in-migration:

| Model | Counties | Unemployment (per point) | GDP growth (per point per year) |
|---|---|---|---|
| Main model (population weighted) | 3,080 | −0.223 (p < 0.001) | +0.066 (p = 0.001) |
| Unweighted | 3,080 | −0.108 (p < 0.001) | +0.016 (p = 0.034) |
| Reliable in-migrant estimates only | 2,309 | −0.220 (p < 0.001) | +0.068 (p = 0.004) |
| Extreme GDP growth removed | 3,018 | −0.220 (p < 0.001) | +0.075 (p = 0.001) |
| State fixed effects | 3,080 | −0.155 (p < 0.001) | +0.060 (p < 0.001) |

The robustness checks are based on issues found in the quality assessment. Removing the 771 counties with unreliable estimates and the 62 counties with extreme GDP growth changes the results very little, and the state fixed effects model shows that the relationship also holds within states. The unweighted estimates are about half the size of the weighted estimates, which suggests that the relationship is stronger in larger counties. The main model explains only 6.4% of the variation in in-migration, so most of the differences between counties are related to factors not included in our data. The population-weighted correlations show the same pattern: r = −0.23 for unemployment, +0.16 for GDP growth, and +0.24 for the work from home share.

![Figure 1: Interstate in-migration rate against 2015 to 2019 unemployment and GDP growth](results/figures/fig1_rq1_scatter.png)

![Figure 2: Coefficients and 95% confidence intervals across models](results/figures/fig2_rq1_rq3_coefficients.png)

### RQ2: Characteristics of Interstate Movers

Recent interstate movers are more educated than nonmovers (49.7% with a bachelor's degree or higher, compared with 35.0%) and much younger (39.0% aged 20 to 34, compared with 17.9%). Residents born in another state are also more educated than residents born in their state of residence (43.3% compared with 30.8%), but they are not younger (22.0% compared with 23.7% aged 18 to 34). This suggests that higher education is related to moving over a lifetime, while younger age is related to moving recently. In county-level comparisons, recent movers are younger than nonmovers in 90% of counties and more educated in 75% of counties (Wilcoxon p < 0.001).

![Figure 3: Education and age of recent interstate movers and nonmovers](results/figures/fig3_rq2_composition.png)

### RQ3: Working from Home

Each additional percentage point of work from home share is associated with a 0.035 point higher in-migration rate (p = 0.012). After this variable is added, the unemployment coefficient changes from −0.223 to −0.171, and the GDP growth coefficient changes from +0.066 to +0.033 and is no longer significant. The interaction terms are not significant (p = 0.79 and 0.41), which means that remote work explains part of the economic relationship but does not change its strength. Because the work from home share is measured during the same years as the outcome, this result cannot show which came first.

## Future Work

### Lessons Learned

One important lesson from this project was the value of documenting every data decision. When we first joined the three datasets, 53 counties did not match and 11 more counties had no GDP growth rate. Instead of removing them without explanation, we recorded a reason and an official source for each of the 79 flagged counties. This took more time, but it allowed us to explain every exclusion and later measure how the exclusions affect the sample. We also learned that missing values are not always stored as blanks. BEA's zero values and the ACS margin of error codes looked like normal numbers, and we found them only because the assessment scripts checked for them directly. In addition, some quality issues cannot be fully solved through cleaning. The 771 counties with unreliable in-migrant estimates remain in the data, so we kept a reliability flag and tested the results with and without these counties.

Reproducibility also affected how we organized the project. Keeping each step in a separate script made it possible to rerun one part of the workflow without rerunning everything, and it helped us identify dependencies between steps. For example, the BLS acquisition script uses the county list from the ACS file, and this dependency is now stated in the Snakefile. Recording checksums was also important when BEA revised its estimates in December, because the committed raw files show which data version was used for the reported results. We also found that the same text file can produce different checksums on Windows and macOS because of line endings, so we added a [`.gitattributes`](.gitattributes) file to keep text files in LF format.

As a team of four, we divided the quality assessment and cleaning by dataset so that members could work at the same time, and we handled integration together because those decisions had to be consistent across all three sources.

### Future Work

Several extensions could improve this project:

1. The excluded counties could be included in a separate analysis. Combining ACS counts and BLS labor force counts into BEA's 23 Virginia units would add these areas back as 23 observations, and Connecticut could be studied at the planning region level once BEA publishes a longer series. This is useful because the excluded areas have higher education levels and in-migration rates than the rest of the sample.
2. Origin and destination data could be added. The ACS tables used in this project show where movers live now but not where they came from. The Census Bureau's county-to-county migration flows would make it possible to test whether people leave counties with weak labor markets as well as move to counties with strong ones.
3. The pandemic period could be studied separately. The 5-Year ACS combines 2020 to 2024. Comparing it with the 2015 to 2019 release, or using 1-Year estimates for large counties, would show whether the relationship changed during the pandemic.
4. Cost of living could be added as another factor. Housing costs may explain why some people leave high-wage areas. BEA regional price parities or ACS median rents could be used to test this.
5. The reliability of small-county estimates could be modeled more directly. Instead of using a fixed 40% threshold, future models could use the ACS margins of error as measurement error.
6. A workflow step could check for data revisions automatically. Comparing new downloads with the committed checksums and reporting which values changed would make agency revisions easier to track.

## Challenges

### Different County Definitions Across Agencies

The most difficult challenge was that the three agencies do not always define counties in the same way, which was also the issue raised in our Milestone 2 feedback. Because of BEA's combined Virginia units, Connecticut's planning regions, the combined Maui and Kalawao unit in Hawaii, and boundary changes in Alaska, 64 counties could not be given reliable economic predictors. Each case had to be checked against Census and BEA documentation before we decided whether to keep it. We recorded every decision and its source in the geography review and compared the excluded counties with the retained counties.

### Missing Values Stored as Numbers

BEA stores suppressed values as zero, and the ACS stores some margins of error as -555555555. These values are easy to miss because they look like valid numbers. If they were not corrected, a zero GDP value in 2015 would make the growth rate undefined, and a negative margin of error would affect the reliability calculation. We recoded both types of values during cleaning, and the integration check confirms that no missing value was converted into a number.

### Unreliable Estimates in Small Counties

About a quarter of the counties have large sampling error in the in-migrant estimate. Removing all of them would exclude many rural counties. We kept these counties, weighted the main model by population, and confirmed the results in a model without them.

### API Limits and Data Revisions

The BLS API accepts only 50 series per request, so the acquisition requires 258 requests with short pauses between them. Each API also requires a personal key. When the data were downloaded again on December 7, BEA had revised some GDP values, which changed one robustness p-value. To address this, we committed the raw data and checksums so that the reported results can be reproduced without downloading the data again.

### Changes to the Input Data Late in the Project

At first, RQ2 compared only recent movers with nonmovers. In December, we added two ACS place of birth tables (B06001 and B06009) to compare lifetime movers as well. This required regenerating the raw ACS file, its checksum, both ACS reports, the cleaned file, and all integrated outputs. Because every step was scripted, this took only a few minutes, and we confirmed that the original 312 ACS columns were unchanged and that the same 64 counties were excluded.

### Keeping the Repository Reproducible as a Team

Early in the project, one version of the joined table was uploaded manually without a script, a cleaned file was duplicated, and text files could have different checksums on Windows and macOS because of line endings. We replaced the manual table with the output of the integration script, removed the duplicate file, added `.gitattributes`, and tested the final Snakemake workflow on a fresh clone of the repository.

During workflow testing, we also encountered an architecture incompatibility between the Python environment and the system Git executable on an Apple Silicon Mac. Although Git worked directly in the terminal, the integration script could not invoke it from Python to record the source commit hash. We resolved the issue by prioritizing the compatible Git executable in the Conda environment and added environment verification and troubleshooting instructions to the reproducibility section.

## Reproducing

### Repository Structure

```text
data/raw/                 Raw datasets and SHA-256 checksums
data/processed/           Cleaned datasets and BEA FIPS crosswalk
data/integrated/          Integrated county datasets and exclusions
quality_assessment/       Quality, cleaning, and integration reports
results/                  Analysis datasets, results, and figures
scripts/                  Individual workflow scripts
docs/                     Supporting CSV dictionaries, data licensing,
                          metadata validation, and analysis handoff
Snakefile                 Automated end-to-end workflow
requirements.txt          Required Python packages
requirements-freeze.txt   Exact installed package versions
data_dictionary.md        Main Markdown data dictionary
metadata.json             Machine-readable descriptive metadata
LICENSE                   Software license
README.md                 Final project report
```

Scripts are named by data source and step (for example, `acquire_acs.py`, `acs_quality_assessment.py`, and `acs_clean.py`), so each output can be traced to the script that created it. All paths are relative to the repository root.


### Workflow

The [`Snakefile`](Snakefile) runs 14 scripts in the following order:

| Step | Script | Main output |
|---|---|---|
| Acquire | [`acquire_acs.py`](scripts/acquire_acs.py), [`acquire_bls.py`](scripts/acquire_bls.py), [`acquire_bea.py`](scripts/acquire_bea.py) | `data/raw/` |
| Assess | [`acs_quality_assessment.py`](scripts/acs_quality_assessment.py), [`bls_quality_assessment.py`](scripts/bls_quality_assessment.py), [`bea_quality_assessment.py`](scripts/bea_quality_assessment.py) | `quality_assessment/*_quality_report.txt` |
| Clean | [`acs_clean.py`](scripts/acs_clean.py), [`bls_clean.py`](scripts/bls_clean.py), [`bea_clean.py`](scripts/bea_clean.py) | `data/processed/` |
| Integrate | [`integrate_cleaned.py`](scripts/integrate_cleaned.py) | `data/integrated/` |
| Verify | [`check_integration.py`](scripts/check_integration.py), [`compare_excluded_counties.py`](scripts/compare_excluded_counties.py) | `quality_assessment/` |
| Analyze | [`analyze.py`](scripts/analyze.py) | `results/` |
| Visualize | [`visualize.py`](scripts/visualize.py) | `results/figures/` |

### Software Requirements and Environment Setup

The workflow requires Python 3.12, Git, and the Python packages specified in [requirements.txt](requirements.txt). Git is required by the integration script to record the source commit hash for data provenance. The exact Python package versions from our Python 3.12.11 test environment are recorded in [requirements-freeze.txt](requirements-freeze.txt).

First, clone the repository and check out the final release:

```bash
git clone https://github.com/isabellayaoshihan/elis-project.git
cd elis-project
git checkout final-project
```

We recommend creating a dedicated Conda environment:

```bash
conda create -n is477-workflow python=3.12 pip git -y
conda activate is477-workflow
python -m pip install -r requirements.txt
```

For macOS and Linux users, ensure that the Conda environment's executables are prioritized:

```bash
export PATH="$CONDA_PREFIX/bin:$PATH"
```

Verify the environment before executing the workflow:

```bash
python --version
git --version
snakemake --version
python -m pip check
python -c "import subprocess; print(subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip())"
```

The final command should return the current Git commit hash, confirming that Git can be invoked successfully from the active Python environment.

During workflow testing, an architecture incompatibility between an Intel-based Python environment and the system Git executable on an Apple Silicon Mac caused the integration step to fail. The issue was resolved by prioritizing the compatible Git executable in the Conda environment. Users encountering a similar issue should verify that Python and Git are compatible and that the Conda environment's executable directory is prioritized in PATH.

The workflow was successfully tested using Python 3.12.11 and Snakemake 9.13.7 on December 7, 2026.

### Option A: Reproduce the results from the committed data (no API keys needed)

The raw datasets and their SHA-256 checksums are committed to the repository (the largest file is 30 MB, so Box is not needed). To regenerate the outputs using the committed raw datasets, run the following command from the repository root:

```bash
snakemake --cores 1 --forceall
```

Do not create `api_keys.txt` for this option. Snakemake uses the committed raw files without re-acquiring data from the APIs and regenerates the quality assessment reports, cleaned datasets, integrated tables, analytical results, and visualizations.

In an earlier fresh-clone test on December 7, 2026, the regenerated tables matched the committed tables to within 10⁻¹⁴, and the only differences were report dates and recorded commit hashes.

The updated workflow was subsequently tested using Python 3.12.11 on December 7, 2026. All 12 scheduled jobs completed successfully, including integration verification, the excluded-versus-retained county comparison, statistical analysis, and visualization.

### Option B: Re-acquire the data from the APIs

#### API Key Configuration

The data acquisition scripts require API credentials from three government data providers:

- [U.S. Census Bureau API](https://api.census.gov/data/key_signup.html)
- [Bureau of Labor Statistics API](https://data.bls.gov/registrationEngine/)
- [Bureau of Economic Analysis API](https://apps.bea.gov/API/signup/)

Obtain and activate the required API keys before running the workflow. Create a file named `api_keys.txt` in the root directory of the project repository using the following format:

```txt
CENSUS_API_KEY = "YOUR_CENSUS_API_KEY"
BLS_API_KEY = "YOUR_BLS_API_KEY"
BEA_API_KEY = "YOUR_BEA_API_KEY"
```

Replace the placeholders with your own API keys. The file is excluded from version control through [.gitignore](.gitignore) to prevent the disclosure of private credentials. Never commit or share this file.

Before executing the full workflow, ensure that `api_keys.txt` exists in the repository root and contains valid API credentials. No modifications to the Python scripts are required.

First, perform a dry run that explicitly includes all three data acquisition rules:

```bash
snakemake --cores 1 --dry-run --forceall all acquire_acs acquire_bls acquire_bea
```

Confirm that `acquire_acs`, `acquire_bls`, and `acquire_bea` appear in the scheduled jobs. Then execute the full workflow:

```bash
snakemake --cores 1 --forceall all acquire_acs acquire_bls acquire_bea
```

We recommend performing this option in a separate clone of the repository because re-acquiring the data may overwrite the committed raw datasets and regenerate the downstream outputs.

#### Reproducibility and Data Versioning

When using Option B, the workflow retrieves data directly from government APIs. Because data providers may revise previously published estimates, subsequent downloads may produce differences in raw datasets, SHA-256 checksums, and analytical results.

On December 7, 2026, the complete workflow was successfully tested in a separate clone of the updated repository using Python 3.12.11 and Snakemake 9.13.7. All 15 scheduled jobs completed successfully, including all three API acquisition steps, data quality assessment, cleaning, integration, integration verification, statistical analysis, and visualization. The integration verification passed, and the final sample remained unchanged at 3,080 counties.

Compared with the results generated from the committed raw datasets, the main analytical findings remained consistent. However, revisions to BEA GDP estimates changed the p-value for GDP growth in the unweighted robustness model from 0.0344 to 0.0548, affecting its statistical significance at the 5% level.

The committed raw datasets, corresponding checksums, and analytical outputs preserve the data versions used in the reported findings. Therefore, Option A is recommended for reproducing the reported results, while Option B is intended for re-acquiring the source data and regenerating the analysis.


### Expected Outputs

After successfully running either option, the following files should be present:

- Quality assessment and cleaning reports in [`quality_assessment/`](quality_assessment/)
- Cleaned datasets in [`data/processed/`](data/processed/)
- Three integrated tables in [`data/integrated/`](data/integrated/)
- [`integration_verification.json`](quality_assessment/integration_verification.json) with `"result": "passed"`
- [`excluded_vs_retained.csv`](quality_assessment/excluded_vs_retained.csv) and [`excluded_vs_retained.md`](quality_assessment/excluded_vs_retained.md)
- Statistical result tables and [`analysis_summary.md`](results/analysis_summary.md) in [`results/`](results/)
- Four visualization figures in [`results/figures/`](results/figures/)



## Licenses and Metadata

- **Code:** The scripts and the Snakefile are released under the [MIT License](LICENSE).
- **Derived data and results:** The files in `data/processed/`, `data/integrated/`, `quality_assessment/`, and `results/` are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Source data:** The ACS, LAUS, and CAGDP1 data are U.S. government works in the public domain. This product uses the Census Bureau Data API but is not endorsed or certified by the Census Bureau. This project is not endorsed by BLS or BEA.
- **Data licensing:** Detailed licensing and attribution information is provided in [`data_licensing.md`](docs/data_licensing.md).
- **Metadata:** [`metadata.json`](metadata.json) describes the project in DCAT (JSON-LD) format, including the title, description, identifier, keywords, license, and contact point.
- **Data dictionary:** [`data_dictionary.md`](data_dictionary.md) defines every column in the cleaned, integrated, and analysis files. Supporting machine-readable CSV dictionaries are available in the [`docs/`](docs/) directory.
- **Metadata validation:** The validation procedures and results are documented in [`metadata_validation.md`](docs/metadata_validation.md).


## AI Use Disclosure

We used Claude (Anthropic) as a checking assistant for this milestone. It was used to revise README,  project plan, and the interim status report, and to check the numbers in these documents against the files in the repository. We reviewed and edited all of this content, and the team is responsible for all decisions and results in this project.

## References

### Data

- U.S. Census Bureau. (2026). *American Community Survey 5-Year Estimates, 2020 to 2024, Detailed Tables B01003, B06001, B06009, B07001, B07009, B08301* [Data set]. Census Data API. https://api.census.gov/data/2024/acs/acs5
- U.S. Bureau of Labor Statistics. (2026). *Local Area Unemployment Statistics: County annual averages, 2015 to 2024* [Data set]. BLS Public Data API v2. https://www.bls.gov/lau/
- U.S. Bureau of Economic Analysis. (2026). *CAGDP1: County and MSA gross domestic product (GDP) summary, 2015 to 2024* [Data set]. BEA Data API. https://apps.bea.gov/regional/
- U.S. Census Bureau. *Substantial changes to counties and county equivalent entities*. https://www.census.gov/programs-surveys/geography/technical-documentation/county-changes.html
- U.S. Census Bureau. *Understanding and using American Community Survey data: What all data users need to know*. https://www.census.gov/programs-surveys/acs/library/handbooks/general.html

### Software

- Köster, J., & Rahmann, S. (2012). Snakemake: A scalable bioinformatics workflow engine. *Bioinformatics, 28*(19), 2520–2522. https://doi.org/10.1093/bioinformatics/bts480
- The pandas development team. *pandas* (Version 2.2.3) [Computer software]. https://doi.org/10.5281/zenodo.3509134
- Harris, C. R., et al. (2020). Array programming with NumPy. *Nature, 585*, 357–362. https://doi.org/10.1038/s41586-020-2649-2
- Virtanen, P., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*, 261–272. https://doi.org/10.1038/s41592-019-0686-2
- Seabold, S., & Perktold, J. (2010). statsmodels: Econometric and statistical modeling with Python. *Proceedings of the 9th Python in Science Conference*, 92–96.
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55
- Reitz, K. *Requests: HTTP for Humans* (Version 2.32.5) [Computer software]. https://requests.readthedocs.io/

