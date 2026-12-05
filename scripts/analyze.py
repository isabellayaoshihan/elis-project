"""Analysis stage: answer RQ1-RQ3 from the screened, integrated county table.

Input
    data/integrated/county_screened.csv   (output of integrate_cleaned.py)

Outputs (all in results/)
    analysis_dataset.csv        one row per county with every derived analysis variable
    rq1_rq3_models.csv          coefficients for every regression model (main + robustness)
    rq1_correlations.csv        weighted Pearson and unweighted Spearman correlations
    rq2_education_age.csv       national composition of interstate in-migrants vs nonmovers
    rq2_birthplace_composition.csv  national composition of residents born in their state of
                                residence vs born in another U.S. state
    rq2_county_differences.csv  county-level paired comparisons for both RQ2 contrasts
    analysis_summary.md         plain-language summary of the numeric results

Research questions (see ProjectPlan.md)
    RQ1  Are lower 2015-2019 unemployment and higher 2015-2019 real GDP growth associated
         with higher 2020-2024 interstate in-migration rates?
    RQ2  Do interstate in-migrants differ from long-term residents in education (bachelor's+,
         ages 25+) and age distribution? The ACS only records residence one year earlier, so
         RQ2 uses two complementary contrasts:
           (a) recent movers: moved from another state in the past year vs nonmovers (B07001/B07009);
           (b) lifetime movers: born in another U.S. state vs born in the state of residence
               (B06001/B06009). "Born in state" is a state-level, not county-level, tie.
    RQ3  Does the share of workers working from home weaken or explain the RQ1 association?

ACS variable layout used here (verified against the data: the parts sum to the totals)
    B07001  mobility by age, population 1+.  _001 total, _017 same house (nonmovers),
            _065 moved from a different state; _002-_016 / _018-_032 / _066-_080 are the
            15 age groups for total / nonmovers / interstate movers.
    B07009  mobility by education, population 25+, in blocks of six (subtotal + 5 groups):
            _001 total, _007 nonmovers, _025 moved from a different state; the five groups
            follow each subtotal (less than HS, HS, some college, bachelor's, graduate), so
            nonmovers are _008-_012 and interstate movers _026-_030.
    B08301  means of transportation to work, workers 16+.  _001 total, _021 worked from home.
    B06001  place of birth by age, in blocks of twelve (subtotal + 11 age groups): _001 total,
            _013 born in state of residence, _025 born in another U.S. state, _037 native born
            abroad, _049 foreign born. Ages 18-24 and 25-34 are the 3rd and 4th group.
    B06009  place of birth by education, 25+, in blocks of six like B07009: _007 born in state
            of residence (_008-_012), _013 born in another U.S. state (_014-_018).

Main specification: weighted least squares, weights = county population (B01003_001E),
heteroskedasticity-robust (HC1) standard errors. Robustness checks, as committed in the
project plan: (a) unweighted OLS, (b) drop counties whose in-migrant estimate has a
coefficient of variation above 40% (or is zero), (c) drop counties with extreme GDP growth
(outside the 1st-99th percentile), (d) add state fixed effects.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
IN_PATH = ROOT / "data" / "integrated" / "county_screened.csv"
OUT_DIR = ROOT / "results"

CV_THRESHOLD = 0.40  # ACS guidance: CV above 40% = unreliable estimate
Z90 = 1.645          # ACS margins of error are published at 90% confidence

AGE_GROUPS = [
    "1-4", "5-17", "18-19", "20-24", "25-29", "30-34", "35-39", "40-44",
    "45-49", "50-54", "55-59", "60-64", "65-69", "70-74", "75+",
]
EDU_GROUPS = [
    "Less than high school", "High school graduate", "Some college or associate's",
    "Bachelor's degree", "Graduate or professional degree",
]
BIRTH_AGE_GROUPS = [
    "Under 5", "5-17", "18-24", "25-34", "35-44", "45-54", "55-59", "60-61", "62-64",
    "65-74", "75+",
]


def col(df: pd.DataFrame, table: str, i: int, kind: str = "E") -> pd.Series:
    return df[f"{table}_{i:03d}{kind}"]


def safe_rate(num: pd.Series, den: pd.Series) -> pd.Series:
    return (num / den.where(den > 0)) * 100


def build_dataset(raw: pd.DataFrame) -> pd.DataFrame:
    d = pd.DataFrame({
        "county_fips": raw["county_fips"].astype(str).str.zfill(5),
        "county_name": raw["NAME"],
        "state_fips": raw["state"].astype(str).str.zfill(2),
        "population": col(raw, "B01003", 1),
        "unemployment_rate_2015_2019": raw["unemployment_rate_mean_2015_2019_pct"],
        "real_gdp_cagr_2015_2019": raw["real_gdp_cagr_2015_2019_pct"],
    })

    # Outcome: interstate in-migrants as a share of the population aged 1+.
    pop1 = col(raw, "B07001", 1)
    inmig = col(raw, "B07001", 65)
    inmig_moe = col(raw, "B07001", 65, "M")
    d["population_1plus"] = pop1
    d["interstate_inmigrants"] = inmig
    d["interstate_inmigration_rate"] = safe_rate(inmig, pop1)
    d["inmigrant_cv"] = (inmig_moe / Z90) / inmig.where(inmig > 0)
    d["inmigrant_reliable"] = d["inmigrant_cv"].le(CV_THRESHOLD)  # zero/NaN -> unreliable

    # RQ3 moderator: share of workers who worked from home.
    d["wfh_share"] = safe_rate(col(raw, "B08301", 21), col(raw, "B08301", 1))

    # RQ2 education (25+): bachelor's-or-higher share among interstate movers vs nonmovers.
    nonmov_25 = col(raw, "B07009", 7)
    mover_25 = col(raw, "B07009", 25)
    d["ba_plus_share_nonmovers"] = safe_rate(col(raw, "B07009", 11) + col(raw, "B07009", 12), nonmov_25)
    d["ba_plus_share_interstate"] = safe_rate(col(raw, "B07009", 29) + col(raw, "B07009", 30), mover_25)

    # RQ2 age: share aged 20-34 among interstate movers vs nonmovers (population 1+).
    young = lambda start: sum(col(raw, "B07001", start + k) for k in (3, 4, 5))  # 20-24, 25-29, 30-34
    d["age20_34_share_nonmovers"] = safe_rate(young(18), col(raw, "B07001", 17))
    d["age20_34_share_interstate"] = safe_rate(young(66), inmig)

    # RQ2 lifetime contrast: born in another U.S. state vs born in the state of residence.
    d["born_other_state_share"] = safe_rate(col(raw, "B06001", 25), col(raw, "B06001", 1))
    d["ba_plus_share_born_in_state"] = safe_rate(
        col(raw, "B06009", 11) + col(raw, "B06009", 12), col(raw, "B06009", 7))
    d["ba_plus_share_born_other_state"] = safe_rate(
        col(raw, "B06009", 17) + col(raw, "B06009", 18), col(raw, "B06009", 13))
    d["age18_34_share_born_in_state"] = safe_rate(
        col(raw, "B06001", 16) + col(raw, "B06001", 17), col(raw, "B06001", 13))
    d["age18_34_share_born_other_state"] = safe_rate(
        col(raw, "B06001", 28) + col(raw, "B06001", 29), col(raw, "B06001", 25))

    # Flag extreme GDP growth for the influence check.
    lo, hi = d["real_gdp_cagr_2015_2019"].quantile([0.01, 0.99])
    d["gdp_growth_extreme"] = ~d["real_gdp_cagr_2015_2019"].between(lo, hi)
    return d


def fit(formula: str, data: pd.DataFrame, weighted: bool):
    if weighted:
        return smf.wls(formula, data=data, weights=data["population"]).fit(cov_type="HC1")
    return smf.ols(formula, data=data).fit(cov_type="HC1")


def tidy(model, name: str, question: str, sample: str, weighted: bool) -> pd.DataFrame:
    ci = model.conf_int()
    out = pd.DataFrame({
        "model": name,
        "question": question,
        "sample": sample,
        "weighted": weighted,
        "term": model.params.index,
        "coef": model.params.values,
        "std_err_hc1": model.bse.values,
        "p_value": model.pvalues.values,
        "ci_low": ci[0].values,
        "ci_high": ci[1].values,
        "n": int(model.nobs),
        "r_squared": model.rsquared,
    })
    return out[~out["term"].str.startswith("C(state_fips)")]


def weighted_corr(x: pd.Series, y: pd.Series, w: pd.Series) -> float:
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    cov = np.average((x - mx) * (y - my), weights=w)
    return cov / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w))


def run_models(d: pd.DataFrame) -> pd.DataFrame:
    y = "interstate_inmigration_rate"
    base = f"{y} ~ unemployment_rate_2015_2019 + real_gdp_cagr_2015_2019"
    wfh = base + " + wfh_share"
    inter = f"{y} ~ (unemployment_rate_2015_2019 + real_gdp_cagr_2015_2019) * wfh_share"

    full = d
    reliable = d[d["inmigrant_reliable"]]
    trimmed = d[~d["gdp_growth_extreme"]]

    specs = [
        ("RQ1 main", "RQ1", base, full, "all screened counties", True),
        ("RQ1 unweighted", "RQ1", base, full, "all screened counties", False),
        ("RQ1 reliable in-migrant estimates", "RQ1", base, reliable, f"in-migrant CV <= {CV_THRESHOLD:.0%}", True),
        ("RQ1 GDP outliers trimmed", "RQ1", base, trimmed, "GDP growth within 1st-99th pct", True),
        ("RQ1 state fixed effects", "RQ1", base + " + C(state_fips)", full, "all screened counties", True),
        ("RQ3 add WFH share", "RQ3", wfh, full, "all screened counties", True),
        ("RQ3 WFH interactions", "RQ3", inter, full, "all screened counties", True),
        ("RQ3 add WFH share, reliable", "RQ3", wfh, reliable, f"in-migrant CV <= {CV_THRESHOLD:.0%}", True),
    ]
    tables = [tidy(fit(f, data, w), name, q, s, w) for name, q, f, data, s, w in specs]
    return pd.concat(tables, ignore_index=True)


def correlations(d: pd.DataFrame) -> pd.DataFrame:
    y = d["interstate_inmigration_rate"]
    rows = []
    for x in ["unemployment_rate_2015_2019", "real_gdp_cagr_2015_2019", "wfh_share"]:
        rho, p = stats.spearmanr(d[x], y)
        rows.append({
            "predictor": x,
            "pearson_r_pop_weighted": weighted_corr(d[x], y, d["population"]),
            "spearman_rho_unweighted": rho,
            "spearman_p_value": p,
            "n": len(d),
        })
    return pd.DataFrame(rows)


def national_composition(raw: pd.DataFrame) -> pd.DataFrame:
    """Pooled counts over all screened counties: composition of nonmovers vs interstate movers."""
    rows = []
    for k, label in enumerate(EDU_GROUPS):
        rows.append(("education (25+)", label,
                     col(raw, "B07009", 8 + k).sum(), col(raw, "B07009", 26 + k).sum()))
    for k, label in enumerate(AGE_GROUPS):
        rows.append(("age (1+)", label,
                     col(raw, "B07001", 18 + k).sum(), col(raw, "B07001", 66 + k).sum()))
    out = pd.DataFrame(rows, columns=["dimension", "group", "nonmovers", "interstate_inmigrants"])
    for g in ("nonmovers", "interstate_inmigrants"):
        out[f"{g}_pct"] = out[g] / out.groupby("dimension")[g].transform("sum") * 100
    out["difference_pct_points"] = out["interstate_inmigrants_pct"] - out["nonmovers_pct"]
    return out


def birthplace_composition(raw: pd.DataFrame) -> pd.DataFrame:
    """Pooled counts over all screened counties: born in state of residence vs another state."""
    rows = []
    for k, label in enumerate(EDU_GROUPS):
        rows.append(("education (25+)", label,
                     col(raw, "B06009", 8 + k).sum(), col(raw, "B06009", 14 + k).sum()))
    for k, label in enumerate(BIRTH_AGE_GROUPS):
        rows.append(("age (all ages)", label,
                     col(raw, "B06001", 14 + k).sum(), col(raw, "B06001", 26 + k).sum()))
    out = pd.DataFrame(rows, columns=["dimension", "group", "born_in_state", "born_other_state"])
    for g in ("born_in_state", "born_other_state"):
        out[f"{g}_pct"] = out[g] / out.groupby("dimension")[g].transform("sum") * 100
    out["difference_pct_points"] = out["born_other_state_pct"] - out["born_in_state_pct"]
    return out


def county_differences(d: pd.DataFrame) -> pd.DataFrame:
    """Paired county-level comparisons (group minus reference) for both RQ2 contrasts.

    Recent movers are compared only where the in-migrant estimate is reliable. Birthplace
    groups are far larger, so every county with both groups present is used.
    """
    rel = d[d["inmigrant_reliable"]]
    specs = [
        ("recent: interstate in-migrants vs nonmovers", "ba_plus_share", rel,
         "ba_plus_share_interstate", "ba_plus_share_nonmovers", f"in-migrant CV <= {CV_THRESHOLD:.0%}"),
        ("recent: interstate in-migrants vs nonmovers", "age20_34_share", rel,
         "age20_34_share_interstate", "age20_34_share_nonmovers", f"in-migrant CV <= {CV_THRESHOLD:.0%}"),
        ("lifetime: born in other state vs born in state", "ba_plus_share", d,
         "ba_plus_share_born_other_state", "ba_plus_share_born_in_state", "all screened counties"),
        ("lifetime: born in other state vs born in state", "age18_34_share", d,
         "age18_34_share_born_other_state", "age18_34_share_born_in_state", "all screened counties"),
    ]
    rows = []
    for contrast, measure, data, group, reference, sample in specs:
        sub = data[[group, reference]].dropna()
        diff = sub[group] - sub[reference]
        rows.append({
            "contrast": contrast,
            "measure": measure,
            "sample": sample,
            "n_counties": len(sub),
            "median_group": sub[group].median(),
            "median_reference": sub[reference].median(),
            "median_difference_pct_points": diff.median(),
            "share_counties_group_higher": (diff > 0).mean() * 100,
            "wilcoxon_p_value": stats.wilcoxon(sub[group], sub[reference]).pvalue,
        })
    return pd.DataFrame(rows)


def coef(models: pd.DataFrame, model: str, term: str) -> pd.Series:
    return models[(models["model"] == model) & (models["term"] == term)].iloc[0]


def fmt(r: pd.Series) -> str:
    return f"{r['coef']:+.3f} (95% CI {r['ci_low']:+.3f} to {r['ci_high']:+.3f}, p = {r['p_value']:.3g})"


def write_summary(d, models, corrs, comp, birth, diffs) -> str:
    u, g, w = "unemployment_rate_2015_2019", "real_gdp_cagr_2015_2019", "wfh_share"
    n_rel = int(d["inmigrant_reliable"].sum())
    nat_rate = d["interstate_inmigrants"].sum() / d["population_1plus"].sum() * 100
    edu = comp[comp["dimension"] == "education (25+)"]
    ba = edu[edu["group"].isin(EDU_GROUPS[3:])][["nonmovers_pct", "interstate_inmigrants_pct"]].sum()
    age = comp[comp["dimension"] == "age (1+)"]
    y = age[age["group"].isin(["20-24", "25-29", "30-34"])][["nonmovers_pct", "interstate_inmigrants_pct"]].sum()
    pct = ["born_in_state_pct", "born_other_state_pct"]
    bedu = birth[birth["dimension"] == "education (25+)"]
    bba = bedu[bedu["group"].isin(EDU_GROUPS[3:])][pct].sum()
    bage = birth[birth["dimension"] == "age (all ages)"]
    by = bage[bage["group"].isin(["18-24", "25-34"])][pct].sum()
    birth_share = (birth.loc[birth["dimension"] == "age (all ages)", "born_other_state"].sum()
                   / d["population"].sum() * 100)

    lines = [
        "# Analysis summary",
        "",
        "Generated by `scripts/analyze.py` from `data/integrated/county_screened.csv`. "
        "Rates and shares are in percent; coefficients are percentage points of the "
        "interstate in-migration rate per one-unit change in the predictor.",
        "",
        "## Sample",
        "",
        f"- Counties analysed: {len(d):,} (screened sample).",
        f"- Counties with a reliable in-migrant estimate (CV <= {CV_THRESHOLD:.0%}): {n_rel:,}; "
        f"{len(d) - n_rel:,} are flagged unreliable, including {int((d['interstate_inmigrants'] == 0).sum())} with zero estimated in-migrants.",
        f"- Population-weighted interstate in-migration rate: {nat_rate:.2f}% per year; "
        f"county median {d['interstate_inmigration_rate'].median():.2f}%.",
        f"- {int(d['gdp_growth_extreme'].sum())} counties fall outside the 1st-99th percentile of 2015-2019 GDP growth.",
        "",
        "## RQ1: pre-2020 labour markets and 2020-2024 interstate in-migration",
        "",
        "Main model (population-weighted least squares, HC1 standard errors):",
        "",
        f"- Unemployment rate 2015-2019 (per percentage point): {fmt(coef(models, 'RQ1 main', u))}",
        f"- Real GDP growth 2015-2019 (per percentage point a year): {fmt(coef(models, 'RQ1 main', g))}",
        f"- R-squared: {coef(models, 'RQ1 main', u)['r_squared']:.3f}",
        "",
        "Robustness (same two coefficients):",
        "",
        "| Model | n | Unemployment | GDP growth |",
        "|---|---|---|---|",
    ]
    for m in ["RQ1 main", "RQ1 unweighted", "RQ1 reliable in-migrant estimates",
              "RQ1 GDP outliers trimmed", "RQ1 state fixed effects"]:
        cu, cg = coef(models, m, u), coef(models, m, g)
        lines.append(f"| {m} | {cu['n']:,} | {cu['coef']:+.3f} (p={cu['p_value']:.3g}) | {cg['coef']:+.3f} (p={cg['p_value']:.3g}) |")
    lines += ["", "Correlations with the in-migration rate:", "",
              "| Predictor | Pearson r (pop.-weighted) | Spearman rho |", "|---|---|---|"]
    for _, r in corrs.iterrows():
        lines.append(f"| {r['predictor']} | {r['pearson_r_pop_weighted']:+.3f} | {r['spearman_rho_unweighted']:+.3f} |")

    lines += [
        "",
        "## RQ2: who moves between states",
        "",
        "The ACS records residence only one year earlier, so long-term residence is approached "
        "two ways: recent movers vs nonmovers, and residents born in another state vs born in "
        "their state of residence.",
        "",
        "Recent movers (moved from another state in the past year) vs nonmovers (same house):",
        "",
        f"- Bachelor's degree or higher (ages 25+): {ba['interstate_inmigrants_pct']:.1f}% of interstate "
        f"in-migrants vs {ba['nonmovers_pct']:.1f}% of nonmovers (pooled over the screened counties).",
        f"- Aged 20-34: {y['interstate_inmigrants_pct']:.1f}% of interstate in-migrants vs "
        f"{y['nonmovers_pct']:.1f}% of nonmovers.",
        "",
        "Lifetime movers (born in another U.S. state) vs residents born in their state of residence:",
        "",
        f"- Share of residents born in another U.S. state: {birth_share:.1f}% overall; county median "
        f"{d['born_other_state_share'].median():.1f}%.",
        f"- Bachelor's degree or higher (ages 25+): {bba['born_other_state_pct']:.1f}% of those born in "
        f"another state vs {bba['born_in_state_pct']:.1f}% of those born in state.",
        f"- Aged 18-34: {by['born_other_state_pct']:.1f}% of those born in another state vs "
        f"{by['born_in_state_pct']:.1f}% of those born in state.",
        "",
        "County-level paired comparisons (group minus reference):",
        "",
        "| Contrast | Measure | Counties | Median group | Median reference | Median difference | % counties group higher | Wilcoxon p |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for _, r in diffs.iterrows():
        lines.append(f"| {r['contrast']} | {r['measure']} | {r['n_counties']:,} | {r['median_group']:.1f} | "
                     f"{r['median_reference']:.1f} | {r['median_difference_pct_points']:+.1f} | "
                     f"{r['share_counties_group_higher']:.1f} | {r['wilcoxon_p_value']:.3g} |")

    m1u, m3u = coef(models, "RQ1 main", u), coef(models, "RQ3 add WFH share", u)
    m1g, m3g = coef(models, "RQ1 main", g), coef(models, "RQ3 add WFH share", g)
    lines += [
        "",
        "## RQ3: does working from home change the RQ1 association?",
        "",
        f"- Work-from-home share (per percentage point): {fmt(coef(models, 'RQ3 add WFH share', w))}",
        f"- Unemployment coefficient: {m1u['coef']:+.3f} without WFH -> {m3u['coef']:+.3f} with WFH.",
        f"- GDP growth coefficient: {m1g['coef']:+.3f} without WFH -> {m3g['coef']:+.3f} with WFH.",
        f"- Interaction unemployment x WFH: {fmt(coef(models, 'RQ3 WFH interactions', u + ':' + w))}",
        f"- Interaction GDP growth x WFH: {fmt(coef(models, 'RQ3 WFH interactions', g + ':' + w))}",
        "",
        "## Caveats",
        "",
        "- Cross-sectional associations, not causal effects.",
        "- ACS 2020-2024 pools five survey years; the in-migration rate is an average annual rate.",
        "- The WFH share is measured over the same 2020-2024 period as the outcome, so it is a "
        "concurrent characteristic, not a pre-period predictor.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    raw = pd.read_csv(IN_PATH)
    raw = raw[raw["screened_sample_eligible"]].copy()

    d = build_dataset(raw)
    models = run_models(d)
    corrs = correlations(d)
    comp = national_composition(raw)
    birth = birthplace_composition(raw)
    diffs = county_differences(d)

    outputs = {
        "analysis_dataset.csv": d,
        "rq1_rq3_models.csv": models,
        "rq1_correlations.csv": corrs,
        "rq2_education_age.csv": comp,
        "rq2_birthplace_composition.csv": birth,
        "rq2_county_differences.csv": diffs,
    }
    for name, frame in outputs.items():
        frame.to_csv(OUT_DIR / name, index=False, lineterminator="\n")
    summary = write_summary(d, models, corrs, comp, birth, diffs)
    (OUT_DIR / "analysis_summary.md").write_text(summary, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
