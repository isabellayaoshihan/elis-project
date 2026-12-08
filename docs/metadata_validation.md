
# Metadata Validation

## Repository Snapshot

Reviewed repository snapshot: [`af4db889fff6e7a878bb07075e6211d60241c1b3`](https://github.com/isabellayaoshihan/elis-project/commit/af4db889fff6e7a878bb07075e6211d60241c1b3).

Validation completed: December 7, 2026.

The [metadata.json](../metadata.json) file provides machine-readable descriptive metadata using the W3C DCAT 3 standard in JSON-LD format. It describes the committed datasets, supporting tables, analytical results, and associated documentation.

Repository file URLs are pinned to a fixed Git commit to preserve stable references and support data provenance and reproducibility.

## Dataset and Data Dictionary Checks

The following dataset and documentation checks were performed during the project:

- The analysis dataset contains 3,080 records and 22 columns, with consistent row widths and 3,080 distinct county FIPS codes.
- The analysis data dictionary follows the actual analysis CSV header order.
- The integrated data dictionary follows both integrated tables' 504-column headers. Their initial 492 fields correspond to the ACS raw and cleaned data headers.
- The supporting data dictionaries follow the headers of their respective tables, with unique field names within each table.
- The analysis dataset contains 2,309 reliable in-migrant estimates and 62 GDP-growth outlier flags.
- The [Markdown data dictionary](../data_dictionary.md) documents all 22 analysis variables and links to the supporting CSV dictionaries.

Supporting documentation:

- [Analysis data dictionary](data_dictionary.csv)
- [Integrated data dictionary](integrated_data_dictionary.csv)
- [Additional tables dictionary](additional_tables_dictionary.csv)
- [Data licensing documentation](data_licensing.md)

Git comparisons confirmed that the committed datasets and analytical results remained unchanged since the earlier dataset checks. Therefore, the recorded validation findings remain applicable to the reviewed repository snapshot.

## Missing Values in the Analysis Dataset

| Field | Blank Cells |
|---|---:|
| `inmigrant_cv` | 37 |
| `ba_plus_share_interstate` | 48 |
| `age20_34_share_interstate` | 37 |
| Other 19 columns | 0 each |

Blank values are distinct from zero. Rates may be undefined when their denominators are nonpositive, and the coefficient of variation cannot be calculated for a zero estimate or an unavailable margin of error. Undefined coefficients of variation receive a false reliability flag.

## Metadata Validation Checks

The metadata was checked for JSON syntax, JSON-LD structure, required descriptive metadata elements, distribution information, licensing statements, and repository file references.

JSON syntax was validated using Python. JSON-LD parsing and RDF element checks were performed using RDFLib 7.5.0. Repository file references and dataset version consistency were verified using Git.

| Validation Check | Result |
|---|---|
| Valid JSON syntax | Pass |
| Valid JSON-LD structure | Pass |
| Main resource has type `dcat:Dataset` | Pass |
| All seven required descriptive metadata elements are present | Pass |
| All 13 distributions contain access URLs and download URLs | Pass |
| All 13 distributions contain media types and license statements | Pass |
| Licensing statements are consistent with the declared data license | Pass |
| Repository file references are pinned to the reviewed commit | Pass |
| All unique referenced repository file paths exist | Pass (17 of 17) |
| Committed datasets and analytical results remain consistent with the dataset validation findings | Pass |

The [data licensing documentation](data_licensing.md) explains that the CC BY 4.0 license applies to contributor-held rights, while the underlying U.S. government statistics remain in the public domain.

## Required Metadata Elements

The following table maps the seven required descriptive metadata elements to their corresponding JSON-LD fields and DCAT or Dublin Core terms.

| Required Element | JSON-LD Field | RDF Predicate or Type |
|---|---|---|
| `@type` | `@type` | `dcat:Dataset` |
| `contactPoint` | `contactPoint` | `dcat:contactPoint` |
| `description` | `description` | `dct:description` |
| `identifier` | `identifier` | `dct:identifier` |
| `keyword` | `keyword` | `dcat:keyword` |
| `license` | `license` | `dct:license` |
| `title` | `title` | `dct:title` |

Metadata standard: [W3C Data Catalog Vocabulary (DCAT) Version 3](https://www.w3.org/TR/vocab-dcat-3/).

The public GitHub issue tracker serves as the project contact point.

## Data Provenance and Reproducibility

The [Snakemake workflow](../Snakefile) was successfully tested on December 7, 2026, using Python 3.12.11 and Snakemake 9.13.7.

- The archived-data workflow completed all 12 scheduled jobs.
- The full workflow, including API data acquisition, completed all 15 scheduled jobs in a separate repository clone.
- Integration verification passed, with 3,144 counties in the audit dataset, 3,080 counties retained for analysis, and 64 counties excluded with documented reasons.

Additional provenance and verification records are available in the following files:

- [Integration manifest](../quality_assessment/integration_manifest.json)
- [Integration verification report](../quality_assessment/integration_verification.json)
- [Workflow definition](../Snakefile)
- [Software dependencies](../requirements.txt)
- [Installed package versions](../requirements-freeze.txt)

The metadata describes the committed datasets and reported analytical results. Newly acquired API data may differ from these archived datasets because government agencies revise previously published estimates. The outputs from the API workflow test were kept separate from the committed analytical results.

## Scope and Limitations

The validation confirms the metadata structure, required descriptive elements, distribution information, referenced repository file paths, and consistency with the committed datasets.

All 17 unique repository file paths referenced in the metadata were verified against the pinned Git commit. This confirms that the referenced files exist in the specified repository snapshot, but it does not independently verify remote HTTP accessibility.

Dataset validation findings were carried forward after Git comparisons confirmed that the committed data and analytical results had not changed. These checks do not constitute certification by an external metadata validator.

API data revisions and numerical precision differences across computing environments may affect regenerated outputs. See the [README](../README.md#reproducing) for reproduction instructions and data versioning limitations.
