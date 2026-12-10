# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib>=3.8", "numpy>=1.26", "openpyxl>=3.1", "pandas>=2.2", "scipy>=1.12"]
# ///
"""Generate reproducible standalone figures for Appendix A and Figure 7 (2020 CDP grades).

1. results/figures/generated/master_dimension_distributions.{pdf,png}:
   Five-panel annual proportion heatmap (scores 0-4, 2010-2020) overlaid with
   annual means and the seven selected repeat-respondent trajectories.
2. results/figures/generated/official_grade_violin_2020.{pdf,png}:
   Distribution of 2020 master-rubric total scores across official CDP Climate
   Change grade categories (F, D, C, B, A) for matched firms with valid letter grades.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import kendalltau


ROOT = Path(__file__).resolve().parents[1]
YEARS = list(range(2010, 2021))
DIMS = [
    ("Strategic_Integration", "1. Strategic Integration & Influence"),
    ("Scenario_Analysis", "2. Scenario Analysis & Forward-Looking Planning"),
    ("Governance_Policy", "3. Governance, Policy & Oversight"),
    ("Targets_Metrics_Price", "4. Targets, Metrics & Internal Pricing"),
    ("Disclosure_Quality", "5. Disclosure Quality & Transparency"),
]
COMPANIES = [
    ("Tessy Plastics", "#1f77b4", "o"),
    ("AptarGroup", "#ff7f0e", "s"),
    ("Porton", "#2ca02c", "^"),
    ("DANFOSS", "#d62728", "D"),
    ("DOMINGUES PAES EMPRESA DE SEGURANCA", "#9467bd", "v"),
    ("ABM INDUSTRIES INC", "#8c564b", "P"),
    ("Bloomberg", "#e377c2", "*"),
]
VALID_LETTER_GRADES = ["F", "D-", "D", "C-", "C", "B-", "B", "A-", "A"]
GRADE_MAP = {"F": "F", "D-": "D", "D": "D", "C-": "C", "C": "C", "B-": "B", "B": "B", "A-": "A", "A": "A"}
GRADE_ORDER = ["F", "D", "C", "B", "A"]


def plot_dimension_distributions(root: Path, output_base: Path) -> None:
    scores_by_year = {
        year: pd.read_csv(root / "data" / "scored" / f"company_scores_master_rubric_{year}.csv")
        for year in YEARS
    }

    with matplotlib.rc_context({"font.size": 9.5, "pdf.fonttype": 42, "ps.fonttype": 42}):
        fig, axes = plt.subplots(5, 1, figsize=(11.5, 12.5), sharex=True)
        fig.subplots_adjust(left=0.08, right=0.80, top=0.94, bottom=0.06, hspace=0.35)

        im = None
        for ax, (col, title) in zip(axes, DIMS):
            grid = np.zeros((5, len(YEARS)), dtype=float)
            means = []
            for j, year in enumerate(YEARS):
                vals = pd.to_numeric(scores_by_year[year][col], errors="raise")
                means.append(float(vals.mean()))
                for score in range(5):
                    grid[score, j] = float((vals == score).mean())

            im = ax.imshow(
                grid,
                aspect="auto",
                origin="lower",
                cmap="YlGnBu",
                vmin=0.0,
                vmax=1.0,
                extent=[-0.5, len(YEARS) - 0.5, -0.5, 4.5],
            )
            ax.plot(
                range(len(YEARS)),
                means,
                color="black",
                linewidth=2.0,
                linestyle="--",
                label="Cohort mean",
                zorder=5,
            )

            for idx, (company, color, marker) in enumerate(COMPANIES):
                ys = []
                for year in YEARS:
                    df = scores_by_year[year]
                    hit = df.loc[df["Company_Name"].eq(company), col]
                    ys.append(float(hit.iloc[0]) if len(hit) else np.nan)
                # Slight deterministic vertical offset so overlapping integer lines stay readable
                jitter = (idx - 3) * 0.045
                ax.plot(
                    range(len(YEARS)),
                    np.array(ys, dtype=float) + jitter,
                    color=color,
                    marker=marker,
                    markersize=4.2,
                    linewidth=1.15,
                    alpha=0.9,
                    label=company,
                    zorder=6,
                )

            ax.set_yticks(range(5))
            ax.set_ylabel("Score")
            ax.set_title(title, loc="left", fontweight="bold", pad=4)

        axes[-1].set_xticks(range(len(YEARS)))
        axes[-1].set_xticklabels([str(y) for y in YEARS])
        axes[-1].set_xlabel("Reporting year (missing company-years left unfilled; recorded zeros retained)")

        cbar_ax = fig.add_axes([0.82, 0.55, 0.018, 0.35])
        cbar = fig.colorbar(im, cax=cbar_ax)
        cbar.set_label("Within-year proportion")

        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            loc="center left",
            bbox_to_anchor=(0.815, 0.28),
            frameon=False,
            fontsize=8.2,
            title="Trajectories",
            title_fontsize=9,
        )
        fig.suptitle(
            "Annual master-rubric dimension distributions and selected-company trajectories (2010–2020)",
            fontweight="bold",
            y=0.975,
        )
        fig.savefig(output_base.with_suffix(".pdf"), facecolor="white")
        fig.savefig(output_base.with_suffix(".png"), dpi=300, facecolor="white")
        plt.close(fig)


def plot_official_grade_violin_2020(root: Path, output_base: Path) -> None:
    official = pd.read_excel(
        root / "data" / "official_grades" / "cdp_company_year_score_2020_climate_all.xlsx"
    )
    master = pd.read_csv(root / "data" / "scored" / "company_scores_master_rubric_2020.csv")
    merged = official.merge(master, left_on="company_name", right_on="Company_Name", how="inner")
    legacy_n = len(merged[merged["score"] != "Not Available"].dropna())
    valid = merged.dropna().copy()
    valid["clean_grade"] = valid["score"].astype(str).str.replace(r"\d+", "", regex=True).str.strip()
    valid = valid[valid["clean_grade"].isin(VALID_LETTER_GRADES)].copy()
    valid["grade_group"] = valid["clean_grade"].map(GRADE_MAP)
    grade_codes = valid["grade_group"].map({g: i for i, g in enumerate(GRADE_ORDER)})
    tau_b, _ = kendalltau(grade_codes, valid["Total_Score"])

    groups = [
        valid.loc[valid["grade_group"].eq(g), "Total_Score"].to_numpy(dtype=float)
        for g in GRADE_ORDER
    ]
    rng = np.random.default_rng(42)

    with matplotlib.rc_context({"font.size": 10, "pdf.fonttype": 42, "ps.fonttype": 42}):
        fig, ax = plt.subplots(figsize=(8.2, 5.2), layout="constrained")
        parts = ax.violinplot(groups, positions=range(len(GRADE_ORDER)), showmeans=False, showmedians=False)
        for body in parts["bodies"]:
            body.set_facecolor("#cbd5e1")
            body.set_edgecolor("#475569")
            body.set_alpha(0.75)
        for key in ("cbars", "cmins", "cmaxes"):
            parts[key].set_color("#64748b")
            parts[key].set_linewidth(1.0)

        for pos, values in enumerate(groups):
            jitter = rng.uniform(-0.14, 0.14, size=len(values))
            ax.scatter(
                pos + jitter,
                values,
                s=11,
                alpha=0.45,
                color="#2563eb",
                edgecolors="none",
                zorder=3,
            )
            ax.hlines(
                np.median(values),
                pos - 0.22,
                pos + 0.22,
                color="#b91c1c",
                lw=2.0,
                label="Median" if pos == 0 else None,
                zorder=5,
            )
            ax.scatter(
                [pos],
                [np.mean(values)],
                color="#111827",
                s=34,
                label="Mean" if pos == 0 else None,
                zorder=6,
            )

        ax.set_xticks(range(len(GRADE_ORDER)))
        ax.set_xticklabels([f"{g}\n(n={len(vals)})" for g, vals in zip(GRADE_ORDER, groups)])
        ax.set_xlabel("Official CDP Climate Change grade category (2020)")
        ax.set_ylabel("Master-rubric total score (0–20)")
        ax.set_ylim(0, 21)
        ax.legend(frameon=False, loc="upper left", fontsize=9)
        ax.grid(axis="y", color="#e2e8f0", lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_title(
            f"2020 Master-rubric score by official CDP grade (valid letter n={len(valid)}; "
            f"pre-letter filter n={legacy_n}; τ_b={tau_b:.4f})",
            loc="left",
            fontsize=10,
            fontweight="bold",
        )
        fig.savefig(output_base.with_suffix(".pdf"), facecolor="white")
        fig.savefig(output_base.with_suffix(".png"), dpi=300, facecolor="white")
        plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures-dir", type=Path, default=ROOT / "results" / "figures" / "generated")
    args = parser.parse_args()
    args.figures_dir.mkdir(parents=True, exist_ok=True)
    plot_dimension_distributions(ROOT, args.figures_dir / "master_dimension_distributions")
    plot_official_grade_violin_2020(ROOT, args.figures_dir / "official_grade_violin_2020")
    print(f"Saved dimension and 2020 official-grade figures to {args.figures_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
