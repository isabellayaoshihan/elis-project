# Metadata validation

Reviewed repository snapshot: [`da12766531d4f60563a423ed08ccc39a35b7f02d`](https://github.com/isabellayaoshihan/elis-project/commit/da12766531d4f60563a423ed08ccc39a35b7f02d).

## Checks performed

- The full analysis CSV was parsed: 3,080 data rows, 22 columns, no malformed-width rows and 3,080 unique county FIPS values.
- The analysis dictionary column sequence matches the observed analysis header.
- The integrated dictionary sequence matches both 504-column integrated headers. Its first 492 columns match both raw and cleaned ACS headers.
- The additional table headers were read from the repository. The dictionaries describe fields in the observed order.
- The committed analysis file contains 2,309 reliable in-migrant estimates and 62 GDP-growth outlier flags.
- JSON-LD was parsed into RDF with RDFLib 7.5.0; the main node is a dcat:Dataset and all seven rubric elements are present. All 13 distributions have a download URL and the dataset license. Dictionary field names are unique within each table. The root Markdown codebook contains the 22 analysis variables and links to the CSV companions.

## Missing values in the committed analysis table

| Field | Blank cells |
|---|---:|
| `inmigrant_cv` | 37 |
| `ba_plus_share_interstate` | 48 |
| `age20_34_share_interstate` | 37 |
| All other 19 columns | 0 each |

These are blank fields, not zero values. Rates are missing when denominators are nonpositive; CV is undefined when the estimated count is zero or the margin of error is unavailable. The reliability flag is false when CV is undefined.

## Scope and limitations

This review checks the committed dataset and its documentation, not a fresh API acquisition or a full recomputation of the regression models. Row counts for integrated files (3,144 audit; 3,080 screened; 64 excluded) are from the committed [integration manifest](../quality_assessment/integration_manifest.json). The 504-column and 492-column checks compare actual CSV headers, not every integrated data cell. ACS field descriptions are concise paraphrases of the Census table structures; the official variable catalogs are linked per field. The canonical metadata uses W3C DCAT 3, matching the current README, not Schema.org. This is a local RDF parse and required-field check, not certification by an external validator. The license scope follows the current README policy. The source and result blob identifiers were unchanged from the earlier reviewed snapshot; later workflow files and release state are not certified by this review.

## Rubric metadata mapping

| Required element | JSON-LD field | RDF predicate / type |
|---|---|---|
| @type | @type | dcat:Dataset |
| contactPoint | contactPoint | dcat:contactPoint (vCard) |
| description | description | dct:description |
| identifier | identifier | dct:identifier |
| keyword | keyword | dcat:keyword |
| license | license | dct:license |
| title | title | dct:title |

Standard: [W3C DCAT 3](https://www.w3.org/TR/vocab-dcat-3/). Contact is the public project issue tracker (no personal email assumed).
