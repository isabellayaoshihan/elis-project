"""Visualization stage: draw the report figures from the outputs of analyze.py.

Inputs (results/)
    analysis_dataset.csv, rq1_rq3_models.csv, rq2_education_age.csv,
    rq2_birthplace_composition.csv

Outputs (results/figures/)
    fig1_rq1_scatter.png          in-migration rate vs 2015-2019 unemployment and GDP growth
    fig2_rq1_rq3_coefficients.png coefficient estimates (95% CI) across all models
    fig3_rq2_composition.png      education and age of interstate in-migrants vs nonmovers
    fig4_rq2_birthplace.png       education and age of residents born in another state vs in state
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed; makes the script run headless
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = RES / "figures"

BLUE, ORANGE = "#257de0", "#f47230"          # categorical slots 1 and 2
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
Y_CAP = 10.0  # in-migration rate axis cap (%); counties above it are drawn on the edge

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "figure.dpi": 150, "savefig.bbox": "tight",
})


def weighted_line(x, y, w):
    slope, intercept = np.polyfit(x, y, 1, w=np.sqrt(w))
    xs = np.linspace(x.min(), x.max(), 50)
    return xs, intercept + slope * xs


def fig1_scatter(d: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    size = 4 + 120 * np.sqrt(d["population"] / d["population"].max())
    y = d["interstate_inmigration_rate"].clip(upper=Y_CAP)
    n_capped = int((d["interstate_inmigration_rate"] > Y_CAP).sum())
    panels = [
        ("unemployment_rate_2015_2019", "Mean unemployment rate, 2015–2019 (%)", None),
        ("real_gdp_cagr_2015_2019", "Real GDP growth, 2015–2019 (% per year)", (-10, 15)),
    ]
    for ax, (x, label, xlim) in zip(axes, panels):
        ax.scatter(d[x], y, s=size, color=BLUE, alpha=0.28, edgecolor="white", linewidth=0.4)
        sub = d if xlim is None else d[d[x].between(*xlim)]
        xs, ys = weighted_line(sub[x], sub["interstate_inmigration_rate"], sub["population"])
        ax.plot(xs, ys, color=INK, linewidth=2, label="Population-weighted fit")
        ax.set_xlabel(label)
        if xlim:
            ax.set_xlim(*xlim)
    axes[0].set_ylabel("Interstate in-migration rate, 2020–2024 (%)")
    axes[0].set_ylim(0, Y_CAP + 0.3)
    axes[0].legend(frameon=False, loc="upper right")
    fig.suptitle("Counties with stronger pre-2020 labor markets drew more interstate movers",
                 x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.text(0.01, -0.03,
             f"Each dot is a county (n = {len(d):,}); dot area is proportional to population. "
             f"{n_capped} counties above {Y_CAP:.0f}% are drawn at the top edge; GDP panel shows "
             "growth between -10% and 15%.\nSources: ACS 2020–2024 5-year (B07001), BLS LAUS, BEA CAGDP1.",
             fontsize=8, color=INK2)
    fig.savefig(FIG / "fig1_rq1_scatter.png")
    plt.close(fig)


def fig2_coefficients(models: pd.DataFrame) -> None:
    order = ["RQ1 main", "RQ1 unweighted", "RQ1 reliable in-migrant estimates",
             "RQ1 GDP outliers trimmed", "RQ1 state fixed effects", "RQ3 add WFH share",
             "RQ3 add WFH share, reliable"]
    terms = [("unemployment_rate_2015_2019", "Unemployment rate, 2015–2019\n(per percentage point)"),
             ("real_gdp_cagr_2015_2019", "Real GDP growth, 2015–2019\n(per percentage point a year)")]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    ypos = np.arange(len(order))[::-1]
    for ax, (term, title) in zip(axes, terms):
        sub = models[models["term"] == term].set_index("model").loc[order]
        colors = [ORANGE if m.startswith("RQ3") else BLUE for m in order]
        ax.hlines(ypos, sub["ci_low"], sub["ci_high"], color=colors, linewidth=2)
        ax.scatter(sub["coef"], ypos, color=colors, s=40, zorder=3, edgecolor="white", linewidth=1.5)
        ax.axvline(0, color=INK2, linewidth=1)
        ax.set_title(title, fontsize=10, loc="left")
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(ypos, order)
    axes[0].set_xlabel("Change in in-migration rate (percentage points)")
    axes[1].set_xlabel("Change in in-migration rate (percentage points)")
    handles = [plt.Line2D([], [], color=BLUE, marker="o", label="RQ1 models"),
               plt.Line2D([], [], color=ORANGE, marker="o", label="RQ3 models (adds work-from-home share)")]
    fig.legend(handles=handles, frameon=False, loc="lower left", bbox_to_anchor=(0.0, -0.08), ncol=2)
    fig.suptitle("The association holds across every robustness check; adding work-from-home share shrinks it",
                 x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.subplots_adjust(top=0.82)
    fig.savefig(FIG / "fig2_rq1_rq3_coefficients.png")
    plt.close(fig)


EDU_LABELS = {"Less than high school": "< High\nschool", "High school graduate": "High\nschool",
              "Some college or associate's": "Some\ncollege", "Bachelor's degree": "Bachelor's\ndegree",
              "Graduate or professional degree": "Graduate\ndegree"}


def composition_figure(comp, age_dim, age_title, ref, grp, ref_label, grp_label, title, source, out):
    """Paired bars: education (left) and age (right) for a reference group vs a comparison group."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [1.3, 2]})
    for ax, dim, panel in [(axes[0], "education (25+)", "Educational attainment, ages 25+"),
                           (axes[1], age_dim, age_title)]:
        sub = comp[comp["dimension"] == dim].reset_index(drop=True)
        x = np.arange(len(sub))
        wbar = 0.4
        ax.bar(x - wbar / 2 - 0.01, sub[f"{ref}_pct"], wbar, color=BLUE, label=ref_label)
        ax.bar(x + wbar / 2 + 0.01, sub[f"{grp}_pct"], wbar, color=ORANGE, label=grp_label)
        ax.set_xticks(x, sub["group"].replace(EDU_LABELS), fontsize=8 if dim == age_dim else 9)
        ax.set_title(panel, fontsize=10, loc="left")
        ax.set_ylabel("Share of group (%)")
        ax.grid(axis="x", visible=False)
    axes[1].legend(frameon=False, loc="upper right")
    fig.suptitle(title, x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.text(0.01, -0.03, f"Pooled counts over the screened counties. Source: {source}.", fontsize=8, color=INK2)
    fig.savefig(FIG / out)
    plt.close(fig)


def fig3_composition(comp: pd.DataFrame) -> None:
    composition_figure(
        comp, "age (1+)", "Age, population 1+", "nonmovers", "interstate_inmigrants",
        "Nonmovers (same house)", "Interstate in-migrants (moved in past year)",
        "Interstate in-migrants are younger and more often college-educated than nonmovers",
        "ACS 2020–2024 5-year, tables B07009 and B07001", "fig3_rq2_composition.png")


def fig4_birthplace(birth: pd.DataFrame) -> None:
    composition_figure(
        birth, "age (all ages)", "Age, all residents", "born_in_state", "born_other_state",
        "Born in state of residence", "Born in another U.S. state",
        "Residents born in another state are more educated than those born in state, but not younger",
        "ACS 2020–2024 5-year, tables B06009 and B06001", "fig4_rq2_birthplace.png")


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    d = pd.read_csv(RES / "analysis_dataset.csv")
    models = pd.read_csv(RES / "rq1_rq3_models.csv")
    comp = pd.read_csv(RES / "rq2_education_age.csv")
    fig1_scatter(d)
    fig2_coefficients(models)
    fig3_composition(comp)
    fig4_birthplace(pd.read_csv(RES / "rq2_birthplace_composition.csv"))
    print("Figures written to", FIG.relative_to(ROOT))


if __name__ == "__main__":
    main()
