# Data and software licensing

## Original project contributions

The final-report licensing policy identifies two licenses:

- **Code:** Team-authored Python scripts and the Snakefile are covered by the [MIT License](../LICENSE). The software license does not relicense third-party packages or government data.
- **Derived data and results:** The project-authored material in `data/processed/`, `data/integrated/`, `quality_assessment/`, and `results/` is covered by [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) ([legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en)). This applies only to copyright or other rights held by the contributors. It does not impose new restrictions on the underlying public-domain federal statistics. Credit the project, link to the license, and indicate changes when reusing licensed material.

## Source data and API conditions

Published federal statistical data used here are in the public domain under U.S. law, subject to any separately identified third-party rights (see [17 U.S.C. § 105](https://www.law.cornell.edu/uscode/text/17/105)). The original data in `data/raw/` retain their existing status. Data rights and API access conditions are different: users must still comply with provider registration and usage requirements.

| Source | Data and citation | Official policies |
|---|---|---|
| Census Bureau | [ACS 2024 five-year estimates](https://api.census.gov/data/2024/acs/acs5); B01003, B07001, B07009, B08301, B06001, B06009 | [API terms](https://www.census.gov/data/developers/about/terms-of-service.html); [citation guidance](https://www.census.gov/about/policies/citation.html) |
| BLS | [LAUS](https://www.bls.gov/lau/), county annual observations, 2015–2024 | [Copyright](https://www.bls.gov/opub/copyright-information.htm); [API terms](https://www.bls.gov/developers/termsOfService.htm) |
| BEA | [CAGDP1](https://apps.bea.gov/regional/), real and current-dollar GDP, 2015–2024 | [Public-domain policy](https://www.bea.gov/help/faq/147); [API terms](https://apps.bea.gov/api/_pdf/bea_api_tos.pdf) |

This product uses the Census Bureau Data API but is not endorsed or certified by the Census Bureau.

This product uses the Bureau of Economic Analysis (BEA) Data API but is not endorsed or certified by BEA.

The project is not endorsed by BLS. No agency logos or third-party copyrighted content are licensed by the project. The data are published county-level aggregates, not individual records; no personal identifiers or confidential microdata are included. API keys are local and must not be committed; respect provider rate limits and registration requirements.

## Attribution and provenance

Yao, I., Shi, E., Tran, S., & Li, L. (2026). *County Economic Conditions and Interstate Migration* [Data set and software]. IS 477, University of Illinois Urbana-Champaign. https://github.com/isabellayaoshihan/elis-project. Cite the originating agencies as well as the project; distinguish transformed values and model results from official agency estimates.

The [integration manifest](../quality_assessment/integration_manifest.json) records SHA-256 hashes of input files. The metadata describes the [reviewed Git snapshot](https://github.com/isabellayaoshihan/elis-project/commit/da12766531d4f60563a423ed08ccc39a35b7f02d); subsequent API downloads may revise the source estimates. The [README](../README.md) provides the project references and reproduction instructions.
