# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy>=1.26", "pandas>=2.2", "openpyxl>=3.1"]
# ///
"""Rebuild core paper audit tables from saved score and metadata files.

Runs completely offline with no LLM API calls or model weight loading.
Produces annual firm counts (both participating summary counts and scored
business-strategy counts), five-dimension summaries and distributions,
selected-company trajectories, yearly-vs-master Kendall tau-b (Table 5),
and official CDP grade agreement (Table 6).
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
YEARS = range(2010, 2021)
DIMS = [
    "Strategic_Integration",
    "Scenario_Analysis",
    "Governance_Policy",
    "Targets_Metrics_Price",
    "Disclosure_Quality",
]
PAPER_TAU = [
    0.6604, 0.6814, 0.5424, 0.7712, 0.6125, 0.5326,
    0.5239, 0.6013, 0.8498, 0.7003, 0.8327,
]
PAPER_GRADE_TAU = [0.3594, 0.2434, 0.2573, 0.3586, 0.4014, 0.3581, 0.4416, 0.4640]
PAPER_GRADE_GAMMA = [0.8567, 0.6103, 0.4121, 0.5324, 0.5898, 0.4844, 0.5821, 0.5754]
RESPONSE_LETTER_SUMMARY_FIRMS = {
    2010: 375, 2011: 659, 2012: 958, 2013: 1625, 2014: 1879, 2015: 2209,
    2016: 2523, 2017: 2882, 2018: 1578, 2019: 2719, 2020: 3302,
}
COMPANIES = [
    "Tessy Plastics",
    "AptarGroup",
    "Porton",
    "DANFOSS",
    "DOMINGUES PAES EMPRESA DE SEGURANCA",
    "ABM INDUSTRIES INC",
    "Bloomberg",
]
VALID_LETTER_GRADES = ["F", "D-", "D", "C-", "C", "B-", "B", "A-", "A"]
GRADE_MAP = {"F": 0, "D": 1, "C": 2, "B": 3, "A": 4}


def ordinal(x, y) -> dict[str, int | float | None]:
    """Compute tied-rank Kendall tau-b and Goodman-Kruskal gamma via pair counting."""
    pairs = Counter(zip(x, y))
    xs = Counter(x)
    ys = Counter(y)
    items = list(pairs.items())
    concordant = 0
    discordant = 0
    for i, ((a, b), weight) in enumerate(items):
        for (aa, bb), other in items[i + 1 :]:
            prod = (a - aa) * (b - bb)
            if prod > 0:
                concordant += weight * other
            elif prod < 0:
                discordant += weight * other

    n = len(x)
    n0 = n * (n - 1) // 2
    tx = sum(k * (k - 1) // 2 for k in xs.values())
    ty = sum(k * (k - 1) // 2 for k in ys.values())
    denom = math.sqrt((n0 - tx) * (n0 - ty))
    return {
        "n": n,
        "concordant_pairs": concordant,
        "discordant_pairs": discordant,
        "tau_b": (concordant - discordant) / denom if denom else None,
        "gamma": (concordant - discordant) / (concordant + discordant)
        if (concordant + discordant)
        else None,
    }


def write_csv(rows: list[dict], path: Path) -> None:
    pd.DataFrame(rows).to_csv(path, index=False, float_format="%.10g")


def rebuild(output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    data_dir = ROOT / "data"

    annual = []
    dimension = []
    counts = []
    trajectories = []
    taus = []
    grades = []
    problems = []

    for year in YEARS:
        meta = pd.read_excel(
            data_dir / "metadata_summary" / f"Copy of Supply Chain CDP CC {year}_Public Data_summary.xlsx"
        )
        name_col = next(
            c for c in ("Organisation", "Company Name", "account_name", "Organization") if c in meta
        )
        summary_firms_n = int(meta[name_col].nunique())

        master = pd.read_csv(data_dir / "scored" / f"company_scores_master_rubric_{year}.csv")
        yearly = pd.read_csv(data_dir / "scored" / f"company_climate_scores_{year}.csv")
        for tag, df in (("master", master), ("yearly", yearly)):
            if df["Company_Name"].duplicated().any():
                raise ValueError(f"{year} {tag}: duplicate Company_Name keys")

        total = pd.to_numeric(master["Total_Score"], errors="raise")
        no_disc = total - pd.to_numeric(master["Disclosure_Quality"], errors="raise")
        mismatches = int((master[DIMS].sum(axis=1) != total).sum())

        annual.append(
            {
                "year": year,
                "summary_firms_n": summary_firms_n,
                "response_letter_firms_n": RESPONSE_LETTER_SUMMARY_FIRMS[year],
                "master_n": len(master),
                "yearly_n": len(yearly),
                "mean": float(total.mean()),
                "median": float(total.median()),
                "sd_sample": float(total.std(ddof=1)),
                "min": float(total.min()),
                "max": float(total.max()),
                "mean_no_disclosure": float(no_disc.mean()),
                "median_no_disclosure": float(no_disc.median()),
                "dimension_sum_mismatches": mismatches,
            }
        )

        for dim in DIMS:
            vals = pd.to_numeric(master[dim], errors="raise")
            if not vals.between(0, 4).all():
                raise ValueError(f"{year} {dim}: scores outside 0..4")
            zero_n = int((vals == 0).sum())
            dimension.append(
                {
                    "year": year,
                    "dimension": dim,
                    "n": len(vals),
                    "zero_n": zero_n,
                    "zero_share": float(zero_n / len(vals)),
                    "mean": float(vals.mean()),
                    "median": float(vals.median()),
                    "sd_sample": float(vals.std(ddof=1)),
                }
            )
            for score in range(5):
                counts.append(
                    {
                        "year": year,
                        "dimension": dim,
                        "score": score,
                        "n": int((vals == score).sum()),
                        "proportion": float((vals == score).mean()),
                    }
                )

        ranks_avg = total.rank(method="average", pct=True)
        ranks_max = total.rank(method="max", pct=True)
        for company in COMPANIES:
            mask = master["Company_Name"].eq(company)
            present = bool(mask.any())
            row = {
                "year": year,
                "Company_Name": company,
                "present": present,
                "percentile_average_ties": float(ranks_avg[mask].iloc[0]) if present else None,
                "percentile_max_ties": float(ranks_max[mask].iloc[0]) if present else None,
            }
            for col in DIMS + ["Total_Score"]:
                row[col] = float(master.loc[mask, col].iloc[0]) if present else None
            trajectories.append(row)

        # Yearly vs master Kendall tau-b (both legacy positional pairing and exact company join)
        size = min(len(master), len(yearly))
        pos = ordinal(yearly.iloc[:size, -1].tolist(), total.iloc[:size].tolist())
        joined = (
            yearly[["Company_Name", yearly.columns[-1]]]
            .rename(columns={yearly.columns[-1]: "Yearly_Total"})
            .merge(master[["Company_Name", "Total_Score"]], on="Company_Name", validate="one_to_one")
        )
        matched = ordinal(joined["Yearly_Total"].tolist(), joined["Total_Score"].tolist())
        paper_tau = PAPER_TAU[year - 2010]
        taus.append(
            {
                "year": year,
                "paper_tau": paper_tau,
                "legacy_positional_n": size,
                "legacy_positional_tau": pos["tau_b"],
                "matched_company_n": len(joined),
                "matched_company_tau": matched["tau_b"],
                "paper_delta_positional": (pos["tau_b"] - paper_tau) if pos["tau_b"] is not None else None,
            }
        )

        # Official CDP Climate Change grade agreement
        official = pd.read_excel(
            data_dir / "official_grades" / f"cdp_company_year_score_{year}_climate_all.xlsx"
        )
        merged = official.merge(master, left_on="company_name", right_on="Company_Name", how="inner")
        legacy_reported_n = len(merged[merged["score"] != "Not Available"].dropna())
        valid = merged.dropna().copy()
        valid["clean_grade"] = (
            valid["score"].astype(str).str.replace(r"\d+", "", regex=True).str.strip()
        )
        valid = valid[valid["clean_grade"].isin(VALID_LETTER_GRADES)].copy()
        codes = valid["clean_grade"].str.replace("-", "", regex=False).map(GRADE_MAP)
        res = ordinal(codes.tolist(), valid["Total_Score"].tolist())

        # Five equal-width bins [0..20] sensitivity check (since manuscript prose mentions 5 ordered categories)
        if len(valid):
            binned_eq = pd.cut(
                valid["Total_Score"], bins=[-0.1, 4, 8, 12, 16, 20], labels=[0, 1, 2, 3, 4]
            ).astype(int)
            res_eq = ordinal(codes.tolist(), binned_eq.tolist())
            binned_q = pd.qcut(valid["Total_Score"], q=5, labels=False, duplicates="drop")
            res_q = ordinal(codes.tolist(), binned_q.tolist())
        else:
            res_eq = {"tau_b": None, "gamma": None}
            res_q = {"tau_b": None, "gamma": None}

        grades.append(
            {
                "year": year,
                "merged_prefilter_n": len(merged),
                "legacy_reported_n": legacy_reported_n,
                "valid_letter_n": len(valid),
                "tau_b_continuous_total": res["tau_b"],
                "gamma_continuous_total": res["gamma"],
                "paper_tau": PAPER_GRADE_TAU[year - 2013] if year >= 2013 else None,
                "paper_gamma": PAPER_GRADE_GAMMA[year - 2013] if year >= 2013 else None,
                "tau_b_equal_width_5bin": res_eq["tau_b"],
                "gamma_equal_width_5bin": res_eq["gamma"],
                "tau_b_quantile_5bin": res_q["tau_b"],
                "gamma_quantile_5bin": res_q["gamma"],
            }
        )

        if mismatches:
            problems.append(
                {"year": year, "issue": "dimension sum differs from recorded Total_Score", "n": mismatches}
            )

    for rows, name in (
        (annual, "annual_score_summary"),
        (dimension, "dimension_summary"),
        (counts, "dimension_distribution"),
        (trajectories, "selected_company_trajectories"),
        (taus, "kendall_yearly_vs_master"),
        (grades, "official_grade_agreement"),
    ):
        write_csv(rows, output / f"{name}.csv")

    info = {
        "scope": "Independent offline recalculation from saved CSV/XLSX inputs; no new model inference",
        "total_summary_firm_years": int(sum(r["summary_firms_n"] for r in annual)),
        "total_scored_firm_years": int(sum(r["master_n"] for r in annual)),
        "percentile_conventions": {
            "percentile_average_ties": "pandas rank(method='average', pct=True)",
            "percentile_max_ties": "pandas rank(method='max', pct=True), equivalent to bisect_right / n in historical notebooks",
        },
        "matching": "Exact Company_Name join; no speculative entity resolution",
        "official_grades": "Reproduces historical continuous-total comparison and adds 5-bin sensitivity columns",
        "missing_selected_company_years": sum(not r["present"] for r in trajectories),
        "data_quality_issues": problems,
    }
    (output / "audit_summary.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    summary = {
        "output": str(output),
        "annual_rows": len(annual),
        "total_summary_firm_years": info["total_summary_firm_years"],
        "total_scored_firm_years": info["total_scored_firm_years"],
        "dimension_distribution_rows": len(counts),
        "missing_selected_company_years": info["missing_selected_company_years"],
        "data_quality_issues": problems,
    }
    print(json.dumps(summary, indent=2))
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "tables")
    args = parser.parse_args()
    rebuild(args.output)


if __name__ == "__main__":
    main()
