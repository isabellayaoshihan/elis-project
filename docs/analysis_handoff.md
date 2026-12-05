# Analysis Findings Handoff

*December 5, 2026 · Susu Tran*

Every number here comes from [`results/analysis_summary.md`](../results/analysis_summary.md), which [`scripts/analyze.py`](../scripts/analyze.py) regenerates on each run.

## Headline findings

Counties with stronger labor markets before 2020 drew more interstate movers in 2020–2024, and those movers are more educated and much younger than people who stayed put. The associations are real but modest: the main model explains about 6% of the variation across 3,080 counties.

- **RQ1 (labor markets).** Each extra percentage point of 2015–2019 unemployment goes with an in-migration rate 0.22 points lower (p < 0.001). Each extra point of yearly real GDP growth goes with a rate 0.07 points higher (p = 0.001). Both hold in all four robustness checks.
- **RQ2 (who moves).** 49.7% of recent interstate in-migrants have a bachelor's degree or higher, vs 35.0% of nonmovers; 39.0% are aged 20–34, vs 17.9%. Residents born in another state are also more educated (43.3% vs 30.8%) but not younger (22.0% vs 23.7% aged 18–34).
- **RQ3 (work from home).** Counties with a higher work-from-home share attract more movers (+0.035 points per point of share, p = 0.012). Adding it shrinks the unemployment link from −0.22 to −0.17 and halves the GDP link to +0.03, which is no longer significant. It does not change how strong either link is (interactions not significant).

## Data and sample

The analysis runs on the 3,080 counties in [`data/integrated/county_screened.csv`](../data/integrated/county_screened.csv), the counties with complete data from all three sources after the 64 geography exclusions.

| Variable | Definition | Source |
|---|---|---|
| Interstate in-migration rate (outcome) | Moved from another state in the past year ÷ population aged 1+, in % | ACS B07001 (2020–2024) |
| Unemployment rate | Mean of the five annual rates, 2015–2019 | BLS LAUS |
| Real GDP growth | Compound annual growth of real GDP, 2015 to 2019 | BEA CAGDP1 |
| Work-from-home share | Workers who worked from home ÷ all workers, in % | ACS B08301 |
| Bachelor's-or-higher share | Ages 25+, for each comparison group | ACS B07009, B06009 |
| Young-adult share | Aged 20–34 (movers) or 18–34 (birthplace), for each group | ACS B07001, B06001 |
| Reliability flag | In-migrant estimate has a coefficient of variation above 40%, or is zero | ACS B07001 margins of error |

- 771 of the 3,080 counties have an unreliable in-migrant estimate, including 37 with zero estimated in-migrants. (The status report's 784 counts all 3,144 counties.)
- The population-weighted interstate in-migration rate is 2.27% per year; the county median is 1.68%.
- 62 counties fall outside the 1st–99th percentile of 2015–2019 GDP growth.
- Before using each ACS table, the script checks that its parts add up exactly to its subtotals.

## RQ1: pre-2020 labor markets and in-migration

Lower unemployment and faster GDP growth in 2015–2019 both predict higher interstate in-migration in 2020–2024, and the signs never flip across the robustness checks. The main model is weighted least squares with county population as the weight and heteroskedasticity-robust (HC1) standard errors.

| Model | Counties | Unemployment (per pp) | GDP growth (per pp a year) |
|---|---|---|---|
| Main (population-weighted) | 3,080 | −0.223 (p < 0.001) | +0.066 (p = 0.001) |
| Unweighted | 3,080 | −0.108 (p < 0.001) | +0.016 (p = 0.034) |
| Reliable in-migrant estimates only | 2,309 | −0.220 (p < 0.001) | +0.068 (p = 0.004) |
| GDP outliers trimmed (1st–99th pct) | 3,018 | −0.220 (p < 0.001) | +0.075 (p = 0.001) |
| State fixed effects | 3,080 | −0.155 (p < 0.001) | +0.060 (p < 0.001) |

Main-model 95% intervals: unemployment −0.323 to −0.123; GDP growth +0.026 to +0.107. R² = 0.064.

- **Weighting matters.** Unweighted, the effects are about half the size for unemployment and much smaller for GDP. The link is strongest in large counties; say so in the README.
- **Within-state comparison.** With state fixed effects, counties are compared only to others in the same state. Both effects survive, so state-level factors like taxes or climate do not explain them.
- **Simple correlations agree.** Population-weighted Pearson r: unemployment −0.23, GDP growth +0.16, work-from-home share +0.24.

![Figure 1: in-migration rate vs 2015–2019 unemployment and GDP growth](../results/figures/fig1_rq1_scatter.png)

![Figure 2: coefficient estimates and 95% intervals across all models](../results/figures/fig2_rq1_rq3_coefficients.png)

## RQ2: who moves between states

Interstate movers are more educated than people who stay, whether the move was recent or long ago; they are younger only when the move was recent. The ACS records residence only one year earlier, so "long-term residents" is measured two ways.

| Comparison | Bachelor's or higher (25+) | Young adults |
|---|---|---|
| Recent: moved from another state in the past year | 49.7% | 39.0% aged 20–34 |
| Recent: nonmovers (same house as a year ago) | 35.0% | 17.9% aged 20–34 |
| Lifetime: born in another U.S. state | 43.3% | 22.0% aged 18–34 |
| Lifetime: born in the state of residence | 30.8% | 23.7% aged 18–34 |

Shares are pooled over all screened counties. 26.8% of residents were born in another U.S. state (county median 24.2%).

County by county (Wilcoxon signed-rank test, all p < 0.001):

| Contrast | Measure | Counties | Median difference | Counties where movers are higher |
|---|---|---|---|---|
| Recent movers vs nonmovers | Bachelor's or higher | 2,309 | +8.6 pp | 74.9% |
| Recent movers vs nonmovers | Aged 20–34 | 2,309 | +16.1 pp | 90.1% |
| Born elsewhere vs born in state | Bachelor's or higher | 3,080 | +5.8 pp | 81.8% |
| Born elsewhere vs born in state | Aged 18–34 | 3,080 | −1.4 pp | 40.1% |

- The recent-mover comparison uses only the 2,309 counties with reliable in-migrant estimates. Birthplace groups are much larger, so it uses all 3,080.
- **Education goes with migration over a lifetime; youth goes with moving recently.** People who moved decades ago are now older, and the born-in-state group contains nearly all children.
- "Born in state" is a tie to the state, not the county: someone born in Chicago who lives in rural southern Illinois counts as born in state.

![Figure 3: education and age of recent interstate movers vs nonmovers](../results/figures/fig3_rq2_composition.png)

![Figure 4: education and age of residents born in another state vs in state](../results/figures/fig4_rq2_birthplace.png)

## RQ3: working from home

Working from home partly explains the RQ1 links: once it is in the model, the unemployment link shrinks by about a quarter and the GDP link halves and loses significance.

| Term | Without work-from-home | With work-from-home |
|---|---|---|
| Unemployment rate (per pp) | −0.223 | −0.171 (still significant) |
| Real GDP growth (per pp a year) | +0.066 | +0.033 (95% CI −0.01 to +0.08) |
| Work-from-home share (per pp) | — | +0.035 (95% CI +0.008 to +0.062, p = 0.012) |

- **No moderation.** Interaction terms test whether working from home makes the labor-market links stronger or weaker. Neither is significant: unemployment × work-from-home +0.004 (p = 0.79), GDP growth × work-from-home +0.002 (p = 0.41).
- The same pattern holds in the 2,309 counties with reliable in-migrant estimates.
- The work-from-home share comes from the same 2020–2024 survey as the outcome, so it describes counties at the same time, not before.

## How the analysis uses the quality assessment

Each robustness check answers a data quality issue found earlier, which is the curation chain the grading rewards. Name these links in the README's Data quality and Findings sections.

| Issue found earlier | Where it was found | How the analysis responds | Result |
|---|---|---|---|
| Large ACS sampling error in small counties (CV above 40%) | ACS assessment; Milestone 2 feedback on uneven quality | Population weights in the main model; rerun without the 771 unreliable counties | Estimates almost unchanged |
| Extreme year-to-year GDP changes (77 county-years beyond ±50%) | BEA quality report | Rerun without counties outside the 1st–99th percentile of growth | Estimates almost unchanged |
| BEA suppressed values stored as zero; ACS coded margins of error | BEA and ACS cleaning | Recoded as missing during cleaning, so they never enter growth rates or reliability flags | No distortion from fake zeros |
| Different county definitions across agencies | Geography review | 64 counties excluded before analysis | Comparison of excluded vs retained counties still open (Task 9) |
| State-level differences | Measurement consistency section of the plan | State fixed effects model | Both effects remain significant |

## Caveats for the README

These are associations across counties, not causal effects, and the report should say so plainly.

- **Modest fit.** R² = 0.064: most variation in in-migration comes from factors outside these three datasets.
- **Pooled survey years.** ACS 2020–2024 pools five years of responses; the outcome is an average annual rate, not a count of moves over five years.
- **Same-period moderator.** The work-from-home share is measured over the same years as the outcome, so RQ3 cannot show that working from home came first.
- **Long-term residence is approximated.** Nonmovers (same house a year ago) and people born in their state of residence stand in for long-term residents.
- **Large counties drive the weighted results.** Unweighted effects are smaller.
- **64 counties excluded.** All are in Virginia (51), Connecticut (9), Alaska (2) and Hawaii (2); until Task 9 compares them with retained counties, results may not generalize to those areas.

## Pipeline changes this week

Two ACS place-of-birth tables were added and every downstream ACS file was regenerated; the original data and all RQ1 and RQ3 results are unchanged.

- **New tables.** B06001 (place of birth by age) and B06009 (place of birth by education) are now in [`scripts/acquire_acs.py`](../scripts/acquire_acs.py) and [`scripts/acs_quality_assessment.py`](../scripts/acs_quality_assessment.py). The other cleaning and integration scripts pass all ACS columns through without changes.
- **Original columns verified.** After the new download, the original 312 columns were compared with the previous file and are byte-identical.
- **Regenerated files.** The ACS raw file and checksum, ACS quality and cleaning reports, cleaned ACS file, the three integrated tables, and the integration manifest, report and verification. The same 64 counties are excluded.
- **Windows fixes in the integration scripts.** Paths in the manifests use forward slashes, reports are written as UTF-8 (fixes the garbled "2015–2019"), and CSVs use LF line endings.
- **`.gitattributes`.** Text files now check out with LF line endings on every machine, so recorded SHA-256 hashes match on Windows and Mac.
- **Second full rerun** from assessment to figures produced byte-identical outputs.

| Count | Before | Now |
|---|---|---|
| ACS columns | 312 | 492 |
| ACS estimate variables | 154 | 244 |
| Blank cells (all in Puerto Rico rows) | 20,592 | 34,632 |
| Coded margin-of-error cells set to blank | 3,308 | 6,740 |
| BLS counties in the BEA quality report | 3,144 | 3,143 (Kalawao, Hawaii is not in BLS) |

`ProjectPlan.md` and `StatusReport.md` still show the old counts as records of earlier milestones; the final README should use the new ones.

## Files and how to rerun

Two new scripts turn the integrated table into every result and figure; both run from any folder and need pandas, numpy, statsmodels, scipy and matplotlib.

1. `python scripts/analyze.py` reads `data/integrated/county_screened.csv` and writes the tables and summary below.
2. `python scripts/visualize.py` reads those tables and writes the four figures.

| Output (in `results/`) | Contents |
|---|---|
| [`analysis_summary.md`](../results/analysis_summary.md) | Every number in this handoff, regenerated on each run |
| [`analysis_dataset.csv`](../results/analysis_dataset.csv) | One row per county with every derived variable |
| [`rq1_rq3_models.csv`](../results/rq1_rq3_models.csv) | Coefficients, HC1 standard errors and 95% intervals for all eight models |
| [`rq1_correlations.csv`](../results/rq1_correlations.csv) | Weighted Pearson and Spearman correlations |
| [`rq2_education_age.csv`](../results/rq2_education_age.csv) | Education and age of recent movers vs nonmovers |
| [`rq2_birthplace_composition.csv`](../results/rq2_birthplace_composition.csv) | Education and age of residents born elsewhere vs in state |
| [`rq2_county_differences.csv`](../results/rq2_county_differences.csv) | County-level paired comparisons and Wilcoxon tests |
| [`figures/`](../results/figures/) | The four figures above |

Versions used: pandas 2.2.3, numpy 2.1.3, statsmodels 0.14.4, scipy 1.15.3, matplotlib 3.10.0.

## Open items for the team

The analysis is complete; the items below turn it into the final submission due December 7.

| Owner | Task | Detail |
|---|---|---|
| Susu | Data dictionary | Columns of `results/analysis_dataset.csv` and the cleaned files; definitions are at the top of `scripts/analyze.py` |
| Lyric | Workflow file | Add `analyze.py` then `visualize.py` as the last two steps, after `check_integration.py` |
| Lyric | Task 9: excluded vs retained counties | Compare the 64 excluded counties with the 3,080 retained ones for the Data quality section |
| Lyric | requirements.txt | Add statsmodels, scipy and matplotlib alongside pandas and numpy |
| Eric | Review integration changes | The Windows fixes in `integrate_cleaned.py` and `check_integration.py`; regenerated integration files |
| All | README Findings section | About 500 words with at least one figure; build it from the Headline findings and Caveats above |
| All | API keys | Ask a TA whether graders are expected to supply their own Census, BLS and BEA keys |
| All | Before the final release | Fold what is useful into the README and delete this file, so the release has no working notes |
