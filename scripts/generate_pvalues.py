# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib>=3.8", "numpy>=1.26", "openpyxl>=3.1", "pandas>=2.2", "scipy>=1.12"]
# ///
"""Reproduce Appendix B & C exploratory adjacent-year signed p-value figures.

Adapted from CDP-project/figures/gen_cdp_pvalues.py for this clean paper
repository. Uses unadjusted two-sided two-sample t-tests comparing each year
against the preceding year. In sector panel B, p-values come from total-score
tests while median within-year percentile change determines the sign.

Pass --min-n 5 (or another threshold) to mask small-sample comparisons
(e.g., Russia 2012 n=1) as a sensitivity check.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedFormatter, FixedLocator, NullLocator
import numpy as np
import pandas as pd
from scipy.stats import ttest_ind


ROOT = Path(__file__).resolve().parents[1]
YEARS = range(2010, 2021)
ALPHA = 0.1
PLOT_FLOOR = 1e-3

# Match each sector independently, as in the historical sector notebook.
SECTOR_PATTERNS = {
    "Manufacturing & Heavy Industry": (
        r"\b(automobile|vehicle|transportation equipment|powered machinery|"
        r"electrical(?:/electronic)? equipment|hardware|semiconductor|metal( |$)|"
        r"smelting|refining|forming|packaging|container|construction(?! materials)|"
        r"building products|light manufacturing|leisure & home manufacturing|"
        r"paper products(?!.*retail)|wood & rubber products|plastic product manufacturing|"
        r"metal products manufacturing|machinery|tires?)\b"
    ),
    "Chemicals, Pharmaceuticals & Materials": (
        r"\b(chemical|pharma|biotech|life sciences?|mining|oil & gas|oil and gas|"
        r"coal|cement|concrete|plastic[^s]|materials?|nuclear power|thermal power|"
        r"renewable power generation|energy utility networks?|metallic mineral)\b"
    ),
    "Food, Agriculture & Consumer Goods": (
        r"\b(food|beverage|agricultural|crop|fish|animal farming|meat|poultry|"
        r"consumer durables?|household|personal products|textiles?|apparel|"
        r"luxury goods|staples retailing|convenience retail|discretionary retail|"
        r"tobacco|bars?, hotels?|restaurants?|leisure & home manufacturing|"
        r"clothing|accessories|cosmetics?)\b"
    ),
    "Technology, Media & Communications": (
        r"\b(software|it\b|data center|telecommunication|media|web\b|marketing\b|"
        r"information services|internet|datacentre|data\s*centre)\b"
    ),
    "Transportation & Logistics": (
        r"\b(freight|logistics|transport(?!ation equipment)|intermodal|road transport|"
        r"rail|marine|water transport|air transport|airport services|trucking|"
        r"highways? &? railtracks?|ports? & services?)\b"
    ),
}
COUNTRIES = {
    "CHN": "China",
    "USA": "USA",
    "IND": "India",
    "BRA": "Brazil",
    "JPN": "Japan",
    "DEU": "Germany",
    "AUS": "Australia",
    "ZAF": "South Africa",
    "RUS": "Russia",
}
COLORS = (
    "#3b6ea8", "#b86519", "#47813d", "#b53329", "#8063a1",
    "#795548", "#a75689", "#68737b", "#828718",
)
MARKERS = ("o", "s", "^", "D", "v", "P", "h", "X", "p")
SOLID = "-"
DASHED = (0, (5, 2))
STYLES = {
    "sector": (SOLID, DASHED, (0, (2, 2)), (0, (4, 2, 1, 2)), (0, (8, 3))),
    "country": (SOLID, SOLID, DASHED, SOLID, DASHED, SOLID, DASHED, SOLID, SOLID),
}


def load_samples(root: Path) -> dict:
    groups = {"sector": SECTOR_PATTERNS, "country": COUNTRIES}
    samples = {scope: {group: {} for group in labels} for scope, labels in groups.items()}
    for year in YEARS:
        workbook = f"Copy of Supply Chain CDP CC {year}_Public Data_summary.xlsx"
        meta = pd.read_excel(root / "data" / "metadata_summary" / workbook)
        scores = pd.read_csv(root / "data" / "scored" / f"company_scores_master_rubric_{year}.csv")
        scores = scores.dropna(subset=["Total_Score"]).copy()
        # Equivalent to bisect_right(sorted_master, score) / n in the notebooks.
        scores["percentile"] = scores["Total_Score"].rank(method="max", pct=True) * 100

        name_col = next(
            c for c in ("Organisation", "Company Name", "account_name", "Organization") if c in meta
        )
        sector_col = next(
            c for c in ("Industry Group", "Sectors", "Industries", "GRI") if c in meta
        )
        country_col = "Country" if "Country" in meta else "incorporated_country"
        industries = meta[sector_col].fillna("").astype(str)
        for label, pattern in SECTOR_PATTERNS.items():
            matches = industries.map(lambda value: re.search(pattern, str(value), re.I) is not None)
            selected = scores.loc[scores["Company_Name"].isin(meta.loc[matches, name_col])]
            samples["sector"][label][year] = selected

        aliases = {"USA": "United States of America", "Russia": "Russian Federation"}
        for label, country in COUNTRIES.items():
            name = aliases.get(country, country) if year >= 2018 else country
            names = meta.loc[meta[country_col].eq(name), name_col]
            samples["country"][label][year] = scores.loc[scores["Company_Name"].isin(names)]
    return samples


def calculate_pvalues(samples: dict, min_n: int = 0) -> pd.DataFrame:
    rows = []
    for scope, groups in samples.items():
        for group, by_year in groups.items():
            for panel in ("A", "B"):
                test_metric = "percentile" if (scope, panel) == ("country", "B") else "Total_Score"
                direction_metric = "percentile" if panel == "B" else "Total_Score"
                summarize = "median" if (scope, panel) == ("sector", "B") else "mean"
                for year in range(YEARS.start + 1, YEARS.stop):
                    before, after = by_year[year - 1], by_year[year]
                    change = after[direction_metric].agg(summarize) - before[direction_metric].agg(summarize)
                    statistic = pvalue = np.nan
                    passes_min_n = len(before) >= min_n and len(after) >= min_n
                    if passes_min_n and len(before) and len(after) and len(before) + len(after) > 2:
                        statistic, pvalue = ttest_ind(
                            before[test_metric],
                            after[test_metric],
                            equal_var=True,
                            alternative="two-sided",
                        )
                    rows.append(
                        {
                            "scope": scope,
                            "panel": panel,
                            "group": group,
                            "previous_year": year - 1,
                            "year": year,
                            "n_previous": len(before),
                            "n_current": len(after),
                            "meets_min_n": bool(passes_min_n),
                            "test_metric": test_metric,
                            "direction_metric": direction_metric,
                            "direction_summary": summarize,
                            "summary_change": change,
                            "t_statistic": statistic,
                            "p_value": pvalue,
                        }
                    )
    table = pd.DataFrame(rows)
    direction = np.where(table["summary_change"].lt(0), -1, 1)
    table["signed_p_value"] = direction * table["p_value"]
    table["signed_p_value_plotted"] = direction * table["p_value"].clip(lower=PLOT_FLOOR)
    table["significant_at_0_10"] = table["p_value"].le(ALPHA).astype("boolean")
    table.loc[table["p_value"].isna(), "significant_at_0_10"] = pd.NA
    return table


def draw_figure(table: pd.DataFrame, scope: str, output: Path, min_n: int = 0) -> None:
    labels = SECTOR_PATTERNS if scope == "sector" else COUNTRIES
    titles = (
        ("Total score", "Direction by median percentile")
        if scope == "sector"
        else ("Total score", "Within-year percentile")
    )
    footer = (
        "Both panels use t-tests on total scores. Panel B uses the median percentile to show direction."
        if scope == "sector"
        else "Direction follows the change in each country's mean score or percentile."
    )
    if min_n > 0:
        footer += f" Filtered to comparisons with n >= {min_n} in both adjacent years."
    ticks = [-1, -ALPHA, -0.01, -PLOT_FLOOR, 0, PLOT_FLOOR, 0.01, ALPHA, 1]
    tick_labels = [f"{tick:g}".replace("-", "−") for tick in ticks]
    y_max = 1.18

    with matplotlib.rc_context({"font.size": 10, "pdf.fonttype": 42, "ps.fonttype": 42}):
        fig, axes = plt.subplots(2, 1, sharex=True, sharey=True, figsize=(10, 7.5))
        fig.subplots_adjust(left=0.11, right=0.97, top=0.94, bottom=0.28, hspace=0.28)
        handles = []
        has_zero = False
        for ax, panel, title in zip(axes, ("A", "B"), titles):
            ax.axhspan(-y_max, -ALPHA, facecolor="#e9ebed", edgecolor="none", zorder=0)
            ax.axhspan(ALPHA, y_max, facecolor="#e9ebed", edgecolor="none", zorder=0)
            ax.axhline(0, color="#a0a5aa", linewidth=0.8, zorder=1)
            for boundary in (-ALPHA, ALPHA):
                ax.axhline(boundary, color="#565d65", linestyle=(0, (4, 3)), linewidth=1)

            for label, color, marker, style in zip(labels, COLORS, MARKERS, STYLES[scope]):
                data = table.loc[table["panel"].eq(panel) & table["group"].eq(label)]
                year, p = data["year"], data["signed_p_value_plotted"]
                zeros = data["p_value"].eq(0)
                ax.plot(
                    year,
                    p.mask(zeros),
                    color=color,
                    linestyle=style,
                    linewidth=1.25,
                    marker=marker,
                    markersize=5.7,
                    markeredgewidth=0.4,
                    markeredgecolor="white",
                )
                if zeros.any():
                    has_zero = True
                    ax.plot(
                        year[zeros],
                        p[zeros],
                        linestyle="none",
                        marker="x",
                        color=color,
                        markeredgewidth=1.6,
                        markersize=7,
                        zorder=5,
                    )
                if panel == "A":
                    handles.append(
                        Line2D(
                            [],
                            [],
                            color=color,
                            marker=marker,
                            linestyle=style,
                            linewidth=1.35,
                            label=label,
                        )
                    )

            ax.set_yscale("symlog", linthresh=PLOT_FLOOR, linscale=0.48)
            ax.set(
                ylim=(-y_max, y_max),
                xlim=(YEARS.start - 0.15, YEARS.stop - 0.85),
                ylabel="Signed p-value",
            )
            ax.yaxis.set_major_locator(FixedLocator(ticks))
            ax.yaxis.set_major_formatter(FixedFormatter(tick_labels))
            ax.yaxis.set_minor_locator(NullLocator())
            ax.set_title(f"{panel}   {title}", loc="left", fontweight="bold", pad=7)
            ax.spines[["right", "top"]].set_visible(False)

        axes[-1].set(xticks=list(YEARS), xlabel="Year (compared with the previous year)")
        fig.legend(
            handles=handles,
            loc="lower center",
            bbox_to_anchor=(0.53, 0.104),
            frameon=False,
            ncol=2 if scope == "sector" else 5,
            columnspacing=1.8,
        )
        direction_key = (
            "Positive = increase or tie   ·   Negative = decrease   ·   "
            "Shaded: |p| > 0.1 (visual reference)"
        )
        if has_zero:
            direction_key += "   ·   × = zero pooled variance"
        fig.text(0.53, 0.075, direction_key, ha="center", fontsize=9)
        scale_key = "Symmetric log scale (unadjusted p-values). Values with |p| < 0.001 are shown at ±0.001."
        fig.text(0.53, 0.049, scale_key, ha="center", fontsize=9)
        fig.text(0.53, 0.023, footer, ha="center", fontsize=9)
        fig.savefig(output.with_suffix(".eps"), facecolor="white")
        fig.savefig(output.with_suffix(".pdf"), facecolor="white")
        fig.savefig(output.with_suffix(".png"), dpi=300, facecolor="white")
        plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables-dir", type=Path, default=ROOT / "results" / "tables")
    parser.add_argument("--figures-dir", type=Path, default=ROOT / "results" / "figures" / "generated")
    parser.add_argument("--min-n", type=int, default=0, help="Optional minimum firms per year filter.")
    args = parser.parse_args()
    args.tables_dir.mkdir(parents=True, exist_ok=True)
    args.figures_dir.mkdir(parents=True, exist_ok=True)

    pvalues = calculate_pvalues(load_samples(ROOT), min_n=args.min_n)
    suffix = f"_min_n{args.min_n}" if args.min_n > 0 else ""
    csv_path = args.tables_dir / f"cdp_pvalues_data{suffix}.csv"
    pvalues.to_csv(csv_path, index=False)
    for scope, table in pvalues.groupby("scope", sort=False):
        draw_figure(table, scope, args.figures_dir / f"cdp_{scope}_pvalues{suffix}", min_n=args.min_n)
    print(f"Saved {csv_path.relative_to(ROOT)} and sector/country figures to {args.figures_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
