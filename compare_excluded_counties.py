"""Compare retained and excluded county equivalents after integration.

Input: data/integrated/county_join_audit.csv (one row per in-scope ACS county).
Outputs: quality_assessment/excluded_vs_retained.csv and .md.
Run: python scripts/compare_excluded_counties.py
Only the Python standard library is required.
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data/integrated/county_join_audit.csv"
OUT = ROOT / "quality_assessment"

# Count estimates from the 2024 ACS five-year detailed tables.
FIELDS = {
    "population": "B01003_001E",
    "population_1plus": "B07001_001E",
    "interstate_inmigrants": "B07001_065E",
    "population_25plus": "B07009_001E",
    "bachelors": "B07009_005E",
    "graduate_professional": "B07009_006E",
    "workers_16plus": "B08301_001E",
    "worked_from_home": "B08301_021E",
}
GROUPS = ("Retained", "Excluded")
OUTPUT_FIELDS = (
    "group", "counties", "population", "population_share_pct",
    "population_1plus", "interstate_inmigrants", "interstate_inmigration_rate_pct",
    "population_25plus", "bachelors_or_higher", "bachelors_or_higher_pct",
    "workers_16plus", "worked_from_home", "work_from_home_pct",
)


def collect(source):
    """Validate identifiers and estimates; sum counts by screening eligibility."""
    groups = {g: dict.fromkeys(("counties", *FIELDS), 0) for g in GROUPS}
    seen = set()
    with source.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"county_fips", "screened_sample_eligible", *FIELDS.values()}
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Required columns missing: {sorted(missing)}")
        for row in reader:
            fips = row["county_fips"]
            if len(fips) != 5 or not fips.isascii() or not fips.isdigit():
                raise ValueError(f"Invalid county FIPS: {fips!r}")
            if fips in seen:
                raise ValueError(f"Duplicate county FIPS: {fips}")
            seen.add(fips)
            flag = row["screened_sample_eligible"].strip().lower()
            if flag not in ("true", "false"):
                raise ValueError(f"Invalid eligibility flag for {fips}: {flag!r}")
            group = groups["Retained" if flag == "true" else "Excluded"]
            counts = {}
            for field, column in FIELDS.items():
                # The ACS count fields are nonnegative integer estimates.
                try:
                    value = int(row[column])
                except (TypeError, ValueError) as error:
                    raise ValueError(f"Missing or noninteger {column} for {fips}") from error
                if value < 0:
                    raise ValueError(f"Negative {column} for {fips}")
                counts[field] = value
            if (
                counts["interstate_inmigrants"] > counts["population_1plus"]
                or counts["bachelors"] + counts["graduate_professional"] > counts["population_25plus"]
                or counts["worked_from_home"] > counts["workers_16plus"]
            ):
                raise ValueError(f"Numerator exceeds its ACS universe for {fips}")
            group["counties"] += 1
            for field, value in counts.items():
                group[field] += value
    return groups


def pct(numerator, denominator):
    if denominator <= 0:
        raise ValueError("A pooled ACS denominator is zero or negative")
    return 100 * numerator / denominator


def summarize(groups):
    """Use pooled counts, not an unweighted average of county percentages."""
    total_population = sum(g["population"] for g in groups.values())
    rows = []
    for name in GROUPS:
        g = groups[name]
        if g["counties"] == 0:
            raise ValueError(f"No county records in the {name} group")
        ba_plus = g["bachelors"] + g["graduate_professional"]
        rows.append({
            "group": name,
            "counties": g["counties"],
            "population": g["population"],
            "population_share_pct": pct(g["population"], total_population),
            "population_1plus": g["population_1plus"],
            "interstate_inmigrants": g["interstate_inmigrants"],
            "interstate_inmigration_rate_pct": pct(g["interstate_inmigrants"], g["population_1plus"]),
            "population_25plus": g["population_25plus"],
            "bachelors_or_higher": ba_plus,
            "bachelors_or_higher_pct": pct(ba_plus, g["population_25plus"]),
            "workers_16plus": g["workers_16plus"],
            "worked_from_home": g["worked_from_home"],
            "work_from_home_pct": pct(g["worked_from_home"], g["workers_16plus"]),
        })
    return rows


def write_outputs(rows, out):
    out.mkdir(parents=True, exist_ok=True)
    with (out / "excluded_vs_retained.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()})

    lines = [
        "# Post-integration comparison: excluded and retained counties",
        "",
        "Generated by [`compare_excluded_counties.py`](../scripts/compare_excluded_counties.py) from "
        "[`county_join_audit.csv`](../data/integrated/county_join_audit.csv). "
        "The underlying counts and rates are in [`excluded_vs_retained.csv`](excluded_vs_retained.csv).",
        "",
        "## Method",
        "",
        "County equivalents are grouped by `screened_sample_eligible` in the join audit. "
        "All in-scope county records are included in this comparison, even when economic predictors "
        "are unavailable. The script checks that county FIPS codes are unique, eligibility flags "
        "are valid, and all required ACS counts are present and nonnegative. No missing values are imputed.",
        "",
        "The following group-level measures are calculated as ratios of summed counts, multiplied by 100:",
        "",
        "- Population share: group total population (`B01003_001E`) divided by the population of both groups combined.",
        "- Interstate in-migration: `B07001_065E` divided by `B07001_001E` (residents aged 1 or older). "
        "This is an age-eligible-population-weighted rate, not a five-year cumulative migration count.",
        "- Bachelor's degree or higher: (`B07009_005E` + `B07009_006E`) divided by `B07009_001E` (residents aged 25 or older).",
        "- Work from home: `B08301_021E` divided by `B08301_001E` (workers aged 16 or older).",
        "",
        "All ACS measures are from the 2024 five-year estimates (2020–2024). "
        "Mobility refers to residence one year before each respondent's survey. "
        "Each rate uses its own ACS universe as the weight; it is not an unweighted mean of county rates.",
        "",
        "## Results",
        "",
        "| Group | Counties | Population | Population share | Interstate in-migration | Bachelor's or higher | Work from home |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r['group']} | {r['counties']:,} | {r['population']:,} | "
            f"{r['population_share_pct']:.1f}% | {r['interstate_inmigration_rate_pct']:.2f}% | "
            f"{r['bachelors_or_higher_pct']:.1f}% | {r['work_from_home_pct']:.1f}% |"
        )
    retained, excluded = rows
    lines += [
        "",
        "## Interpretation and limitations",
        "",
        f"The screened sample retains {retained['counties']:,} of "
        f"{sum(r['counties'] for r in rows):,} county equivalents and "
        f"{retained['population_share_pct']:.1f}% of the in-scope ACS population. "
        f"Relative to retained counties, the excluded group has a pooled in-migration rate difference of "
        f"{excluded['interstate_inmigration_rate_pct'] - retained['interstate_inmigration_rate_pct']:+.2f} percentage points, "
        f"a bachelor's-or-higher share difference of "
        f"{excluded['bachelors_or_higher_pct'] - retained['bachelors_or_higher_pct']:+.2f} points, "
        f"and a work-from-home share difference of "
        f"{excluded['work_from_home_pct'] - retained['work_from_home_pct']:+.2f} points.",
        "",
        "The high population coverage supports the completeness of the screened sample, but the "
        "group differences show that excluded counties are not necessarily representative of the retained counties. "
        "See the [exclusion table](../data/integrated/integration_exclusions.csv) and "
        "[geography review](county_geography_review.csv) for individual decisions. The comparison is "
        "descriptive, uses ACS point estimates without propagating margins of error, and does not establish "
        "whether exclusion changes the regression coefficients or the direction of selection bias. "
        "The omitted counties are not restored or assigned imputed economic values.",
        "",
        "## Reproduction",
        "",
        "From the repository root, run:",
        "",
        "```bash",
        "python scripts/compare_excluded_counties.py",
        "```",
        "",
        "The script reads the existing join audit and does not require API keys or modify any input data.",
        "",
    ]
    (out / "excluded_vs_retained.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main():
    rows = summarize(collect(SOURCE))
    write_outputs(rows, OUT)
    print(f"Compared {sum(r['counties'] for r in rows):,} county equivalents; wrote CSV and Markdown.")


if __name__ == "__main__":
    main()
