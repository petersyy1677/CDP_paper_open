# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib>=3.8", "numpy>=1.26", "openpyxl>=3.1", "pandas>=2.2", "scipy>=1.12", "statsmodels>=0.14"]
# ///
"""Response-length, excluding-Disclosure-Quality, small-sample, and language sensitivity checks.

Directly addresses Reviewer 2 and Reviewer 3 concerns:
1. Quantifies how much total-score variance is associated with character length
   (pooled and within-year R^2, linear and log1p).
2. Re-evaluates annual, sector, and country trends after (a) removing Criterion 5
   (Disclosure_Quality, leaving the 4 substantive dimensions 0-16) and
   (b) controlling for log1p(response character length).
3. Compares official CDP Climate Change grade agreement (2013-2020 Kendall tau-b
   and Goodman-Kruskal gamma) across full Total_Score, 4-dimension Score_No_Disclosure,
   length-residualized Total_Score, and raw character length alone.
4. Audits exact country-year and sector-year sample sizes with min-n >= 5 and
   min-n >= 10 flags (explicitly identifying Russia 2012 n=1).
5. Evaluates 2017 and 2018 Japanese-response cohorts with and without
   Disclosure_Quality and after controlling for log1p(character length) via
   HC3-robust OLS.
6. Compares adjacent-year mean changes with the changes for repeat respondents.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm


ROOT = Path(__file__).resolve().parents[1]
YEARS = range(2010, 2021)
SUBSTANTIVE_DIMS = [
    "Strategic_Integration",
    "Scenario_Analysis",
    "Governance_Policy",
    "Targets_Metrics_Price",
]
ALL_DIMS = SUBSTANTIVE_DIMS + ["Disclosure_Quality"]
VALID_LETTER_GRADES = ["F", "D-", "D", "C-", "C", "B-", "B", "A-", "A"]
GRADE_MAP = {"F": 0, "D": 1, "C": 2, "B": 3, "A": 4}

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


def ordinal(x, y) -> dict[str, float | None]:
    pairs = Counter(zip(x, y))
    xs = Counter(x)
    ys = Counter(y)
    items = list(pairs.items())
    concordant = discordant = 0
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
        "tau_b": (concordant - discordant) / denom if denom else None,
        "gamma": (concordant - discordant) / (concordant + discordant)
        if (concordant + discordant)
        else None,
    }


def r_squared(x: pd.Series, y: pd.Series) -> float:
    if x.nunique() <= 1 or y.nunique() <= 1:
        return float("nan")
    corr = x.corr(y)
    return float(corr * corr) if pd.notna(corr) else float("nan")


def residualize(y: pd.Series, x: pd.Series) -> pd.Series:
    if x.nunique() <= 1 or y.nunique() <= 1:
        return pd.Series(0.0, index=y.index)
    design = sm.add_constant(x.astype(float))
    fit = sm.OLS(y.astype(float), design).fit()
    return pd.Series(fit.resid, index=y.index)


def load_panel(root: Path, *, include_text: bool = False) -> pd.DataFrame:
    frames = []
    for year in YEARS:
        ans = pd.read_csv(root / "data" / "answers" / f"company_answers_{year}.csv")
        scores = pd.read_csv(root / "data" / "scored" / f"company_scores_master_rubric_{year}.csv")
        qcols = [c for c in ans.columns if c != "Company_Name"]
        text = ans[qcols].fillna("").astype(str).agg(" ".join, axis=1).str.strip()
        df_y = pd.DataFrame(
            {
                "year": year,
                "Company_Name": ans["Company_Name"].astype(str),
                "char_len": text.str.len().astype(int),
                "n_question_cols": len(qcols),
            }
        )
        if include_text:
            df_y["response_text"] = text
        df_y = df_y.merge(scores, on="Company_Name", how="inner", validate="one_to_one")
        df_y["log1p_char_len"] = np.log1p(df_y["char_len"])
        df_y["Score_No_Disclosure"] = df_y["Total_Score"] - df_y["Disclosure_Quality"]
        df_y["pct_total"] = df_y["Total_Score"].rank(method="max", pct=True) * 100.0
        df_y["pct_no_disclosure"] = df_y["Score_No_Disclosure"].rank(method="max", pct=True) * 100.0
        df_y["resid_total_within_year_loglen"] = residualize(
            df_y["Total_Score"], df_y["log1p_char_len"]
        )
        df_y["resid_nodisc_within_year_loglen"] = residualize(
            df_y["Score_No_Disclosure"], df_y["log1p_char_len"]
        )
        frames.append(df_y)

    panel = pd.concat(frames, ignore_index=True)
    # Pooled length-adjusted scores (residual + overall sample mean for interpretable scale)
    panel["adj_total_pooled_loglen"] = (
        residualize(panel["Total_Score"], panel["log1p_char_len"]) + panel["Total_Score"].mean()
    )
    panel["adj_nodisc_pooled_loglen"] = (
        residualize(panel["Score_No_Disclosure"], panel["log1p_char_len"])
        + panel["Score_No_Disclosure"].mean()
    )
    return panel


def analyze_annual(panel: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    overall = {
        "n_firm_years": int(len(panel)),
        "pooled_r2_total_vs_char_len": r_squared(panel["char_len"], panel["Total_Score"]),
        "pooled_r2_total_vs_log1p_char_len": r_squared(panel["log1p_char_len"], panel["Total_Score"]),
        "pooled_r2_disclosure_vs_char_len": r_squared(panel["char_len"], panel["Disclosure_Quality"]),
        "pooled_r2_disclosure_vs_log1p_char_len": r_squared(
            panel["log1p_char_len"], panel["Disclosure_Quality"]
        ),
        "pooled_r2_no_disclosure_vs_char_len": r_squared(
            panel["char_len"], panel["Score_No_Disclosure"]
        ),
        "pooled_r2_no_disclosure_vs_log1p_char_len": r_squared(
            panel["log1p_char_len"], panel["Score_No_Disclosure"]
        ),
    }

    rows = []
    for year, g in panel.groupby("year"):
        rows.append(
            {
                "year": int(year),
                "n": int(len(g)),
                "n_question_cols": int(g["n_question_cols"].iloc[0]),
                "mean_char_len": float(g["char_len"].mean()),
                "median_char_len": float(g["char_len"].median()),
                "mean_total": float(g["Total_Score"].mean()),
                "sd_total": float(g["Total_Score"].std(ddof=1)),
                "mean_no_disclosure": float(g["Score_No_Disclosure"].mean()),
                "sd_no_disclosure": float(g["Score_No_Disclosure"].std(ddof=1)),
                "mean_disclosure": float(g["Disclosure_Quality"].mean()),
                "mean_adj_total_pooled_loglen": float(g["adj_total_pooled_loglen"].mean()),
                "mean_adj_nodisc_pooled_loglen": float(g["adj_nodisc_pooled_loglen"].mean()),
                "within_year_r2_total_char_len": r_squared(g["char_len"], g["Total_Score"]),
                "within_year_r2_total_log1p_len": r_squared(g["log1p_char_len"], g["Total_Score"]),
                "within_year_r2_nodisc_char_len": r_squared(g["char_len"], g["Score_No_Disclosure"]),
                "within_year_r2_nodisc_log1p_len": r_squared(
                    g["log1p_char_len"], g["Score_No_Disclosure"]
                ),
                "within_year_r2_disc_log1p_len": r_squared(
                    g["log1p_char_len"], g["Disclosure_Quality"]
                ),
            }
        )
    return overall, pd.DataFrame(rows)


def analyze_repeat_respondents(panel: pd.DataFrame) -> pd.DataFrame:
    outcomes = ["Total_Score", "Score_No_Disclosure"]
    yearly = {year: group.set_index("Company_Name")[outcomes] for year, group in panel.groupby("year")}
    rows = []
    for year in YEARS[:-1]:
        before, after = yearly[year], yearly[year + 1]
        common = before.index.intersection(after.index)
        full_change = after.mean() - before.mean()
        matched_change = (after.loc[common] - before.loc[common]).mean()
        rows.append(
            {
                "year_from": year,
                "year_to": year + 1,
                "n_from": len(before),
                "n_to": len(after),
                "n_matched": len(common),
                "full_change_total": full_change["Total_Score"],
                "matched_change_total": matched_change["Total_Score"],
                "full_change_no_disclosure": full_change["Score_No_Disclosure"],
                "matched_change_no_disclosure": matched_change["Score_No_Disclosure"],
            }
        )
    return pd.DataFrame(rows)


def match_valid_official_grades(root: Path, panel: pd.DataFrame, year: int) -> pd.DataFrame:
    official = pd.read_excel(
        root / "data" / "official_grades" / f"cdp_company_year_score_{year}_climate_all.xlsx"
    )
    sub = panel.loc[panel["year"].eq(year)]
    merged = official.merge(sub, left_on="company_name", right_on="Company_Name", how="inner")
    valid = merged.dropna(subset=["score", "Total_Score", "char_len"]).copy()
    valid["clean_grade"] = (
        valid["score"].astype(str).str.replace(r"\d+", "", regex=True).str.strip()
    )
    return valid.loc[valid["clean_grade"].isin(VALID_LETTER_GRADES)].copy()


def analyze_official_grades(root: Path, panel: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for year in range(2013, 2021):
        valid = match_valid_official_grades(root, panel, year)
        codes = valid["clean_grade"].str.replace("-", "", regex=False).map(GRADE_MAP).tolist()

        res_total = ordinal(codes, valid["Total_Score"].tolist())
        res_nodisc = ordinal(codes, valid["Score_No_Disclosure"].tolist())
        res_resid = ordinal(codes, valid["resid_total_within_year_loglen"].tolist())
        res_len = ordinal(codes, valid["char_len"].tolist())

        rows.append(
            {
                "year": year,
                "valid_letter_n": int(len(valid)),
                "tau_b_total": res_total["tau_b"],
                "gamma_total": res_total["gamma"],
                "tau_b_no_disclosure": res_nodisc["tau_b"],
                "gamma_no_disclosure": res_nodisc["gamma"],
                "tau_b_total_resid_loglen": res_resid["tau_b"],
                "gamma_total_resid_loglen": res_resid["gamma"],
                "tau_b_char_len_only": res_len["tau_b"],
                "gamma_char_len_only": res_len["gamma"],
            }
        )
    return pd.DataFrame(rows)


def analyze_groups(root: Path, panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    country_rows = []
    sector_rows = []
    aliases = {"USA": "United States of America", "Russia": "Russian Federation"}

    for year in YEARS:
        meta = pd.read_excel(
            root
            / "data"
            / "metadata_summary"
            / f"Copy of Supply Chain CDP CC {year}_Public Data_summary.xlsx"
        )
        sub = panel.loc[panel["year"].eq(year)]
        name_col = next(
            c for c in ("Organisation", "Company Name", "account_name", "Organization") if c in meta
        )
        sector_col = next(
            c for c in ("Industry Group", "Sectors", "Industries", "GRI") if c in meta
        )
        country_col = "Country" if "Country" in meta else "incorporated_country"
        industries = meta[sector_col].fillna("").astype(str)

        for code, cname in COUNTRIES.items():
            lookup = aliases.get(cname, cname) if year >= 2018 else cname
            names = meta.loc[meta[country_col].eq(lookup), name_col]
            grp = sub.loc[sub["Company_Name"].isin(names)]
            n = len(grp)
            country_rows.append(
                {
                    "year": year,
                    "country_code": code,
                    "country_name": cname,
                    "n": int(n),
                    "meets_min_n_5": bool(n >= 5),
                    "meets_min_n_10": bool(n >= 10),
                    "mean_total": float(grp["Total_Score"].mean()) if n else np.nan,
                    "mean_no_disclosure": float(grp["Score_No_Disclosure"].mean()) if n else np.nan,
                    "mean_disclosure": float(grp["Disclosure_Quality"].mean()) if n else np.nan,
                    "mean_pct_total": float(grp["pct_total"].mean()) if n else np.nan,
                    "mean_pct_no_disclosure": float(grp["pct_no_disclosure"].mean()) if n else np.nan,
                    "mean_resid_total_loglen": float(grp["resid_total_within_year_loglen"].mean())
                    if n
                    else np.nan,
                    "median_char_len": float(grp["char_len"].median()) if n else np.nan,
                }
            )

        for label, pattern in SECTOR_PATTERNS.items():
            matches = industries.map(lambda value: re.search(pattern, str(value), re.I) is not None)
            names = meta.loc[matches, name_col]
            grp = sub.loc[sub["Company_Name"].isin(names)]
            n = len(grp)
            sector_rows.append(
                {
                    "year": year,
                    "sector": label,
                    "n": int(n),
                    "meets_min_n_5": bool(n >= 5),
                    "meets_min_n_10": bool(n >= 10),
                    "mean_total": float(grp["Total_Score"].mean()) if n else np.nan,
                    "mean_no_disclosure": float(grp["Score_No_Disclosure"].mean()) if n else np.nan,
                    "mean_disclosure": float(grp["Disclosure_Quality"].mean()) if n else np.nan,
                    "mean_pct_total": float(grp["pct_total"].mean()) if n else np.nan,
                    "mean_pct_no_disclosure": float(grp["pct_no_disclosure"].mean()) if n else np.nan,
                    "mean_resid_total_loglen": float(grp["resid_total_within_year_loglen"].mean())
                    if n
                    else np.nan,
                    "median_char_len": float(grp["char_len"].median()) if n else np.nan,
                }
            )

    return pd.DataFrame(country_rows), pd.DataFrame(sector_rows)


def analyze_language_length(root: Path, panel: pd.DataFrame) -> pd.DataFrame:
    """Evaluate 2017 & 2018 Japanese-cohort differences with & without length control."""
    cohorts = [
        (2017, root / "data" / "language" / "company_response_language_2017_japanese_rebuilt.csv"),
        (2018, root / "data" / "language" / "company_response_language_2018_japanese.csv"),
    ]
    rows = []
    for year, path in cohorts:
        cohort = pd.read_csv(path)
        sub = panel.loc[panel["year"].eq(year)]
        merged = cohort.merge(sub, on="Company_Name", how="inner", validate="one_to_one")
        merged["is_japanese_only"] = (merged["response_language"] == "Japanese only").astype(float)
        merged["is_mixed"] = (merged["response_language"] == "English + Japanese").astype(float)

        for outcome in ("Total_Score", "Score_No_Disclosure", "Disclosure_Quality"):
            # Unadjusted HC3 OLS (reference = English only)
            x_unadj = sm.add_constant(merged[["is_japanese_only", "is_mixed"]])
            fit_unadj = sm.OLS(merged[outcome].astype(float), x_unadj).fit(cov_type="HC3")

            # Length-controlled HC3 OLS adding log1p(char_len)
            x_adj = sm.add_constant(merged[["is_japanese_only", "is_mixed", "log1p_char_len"]])
            fit_adj = sm.OLS(merged[outcome].astype(float), x_adj).fit(cov_type="HC3")

            eng = merged.loc[merged["response_language"] == "English only"]
            jpn = merged.loc[merged["response_language"] == "Japanese only"]
            mix = merged.loc[merged["response_language"] == "English + Japanese"]

            rows.append(
                {
                    "year": year,
                    "n_total": int(len(merged)),
                    "n_english_only": int(len(eng)),
                    "n_japanese_only": int(len(jpn)),
                    "n_mixed": int(len(mix)),
                    "outcome": outcome,
                    "english_mean": float(eng[outcome].mean()),
                    "japanese_mean": float(jpn[outcome].mean()),
                    "mixed_mean": float(mix[outcome].mean()),
                    "english_median_chars": float(eng["char_len"].median()),
                    "japanese_median_chars": float(jpn["char_len"].median()),
                    "mixed_median_chars": float(mix["char_len"].median()),
                    "jpn_vs_eng_unadj_diff": float(fit_unadj.params["is_japanese_only"]),
                    "jpn_vs_eng_unadj_se": float(fit_unadj.bse["is_japanese_only"]),
                    "jpn_vs_eng_unadj_p": float(fit_unadj.pvalues["is_japanese_only"]),
                    "jpn_vs_eng_len_ctrl_diff": float(fit_adj.params["is_japanese_only"]),
                    "jpn_vs_eng_len_ctrl_se": float(fit_adj.bse["is_japanese_only"]),
                    "jpn_vs_eng_len_ctrl_p": float(fit_adj.pvalues["is_japanese_only"]),
                    "mixed_vs_eng_len_ctrl_diff": float(fit_adj.params["is_mixed"]),
                    "mixed_vs_eng_len_ctrl_p": float(fit_adj.pvalues["is_mixed"]),
                    "log1p_len_coef": float(fit_adj.params["log1p_char_len"]),
                    "log1p_len_p": float(fit_adj.pvalues["log1p_char_len"]),
                    "r2_unadj": float(fit_unadj.rsquared),
                    "r2_len_ctrl": float(fit_adj.rsquared),
                }
            )
    return pd.DataFrame(rows)


def plot_sensitivity(
    panel: pd.DataFrame,
    annual: pd.DataFrame,
    grades: pd.DataFrame,
    overall: dict,
    output_base: Path,
) -> None:
    with matplotlib.rc_context({"font.size": 9.5, "pdf.fonttype": 42, "ps.fonttype": 42}):
        fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2), layout="constrained")

        # Panel A: Total Score vs response character length (hexbin + binned means)
        ax = axes[0, 0]
        pos = panel.loc[panel["char_len"] > 0].copy()
        log_len = np.log10(pos["char_len"])
        hb = ax.hexbin(log_len, pos["Total_Score"], gridsize=32, cmap="Blues", mincnt=1, bins="log")
        bins = np.linspace(log_len.quantile(0.01), log_len.quantile(0.99), 14)
        binned = pos.groupby(pd.cut(log_len, bins=bins), observed=True).agg(
            x=("char_len", lambda s: np.log10(s).mean()),
            y=("Total_Score", "mean"),
            y_nd=("Score_No_Disclosure", "mean"),
        ).dropna()
        ax.plot(binned["x"], binned["y"], color="#b53329", lw=2.0, marker="o", ms=4, label="Total score (0–20)")
        ax.plot(
            binned["x"],
            binned["y_nd"],
            color="#2b6cb0",
            lw=2.0,
            ls="--",
            marker="s",
            ms=4,
            label="Excl. Disclosure Quality (0–16)",
        )
        ax.set_xlabel("Response length, log10(characters)")
        ax.set_ylabel("Master-rubric score")
        ax.set_title(
            f"A. Score vs. response length (R²={overall['pooled_r2_total_vs_char_len']:.3f} lin; "
            f"{overall['pooled_r2_total_vs_log1p_char_len']:.3f} log)",
            loc="left",
            fontweight="bold",
        )
        ax.legend(frameon=False, fontsize=8.5, loc="upper left")
        ax.spines[["top", "right"]].set_visible(False)
        fig.colorbar(hb, ax=ax, label="log10(firm-years)", pad=0.02)

        # Panel B: Annual mean trajectories (Total vs Excl. Disclosure vs Length-Adjusted)
        ax = axes[0, 1]
        ax.plot(
            annual["year"],
            annual["mean_total"],
            color="#1f4e79",
            lw=2.0,
            marker="o",
            label="Full Master Total (0–20)",
        )
        ax.plot(
            annual["year"],
            annual["mean_no_disclosure"],
            color="#c05621",
            lw=2.0,
            marker="s",
            label="Excl. Disclosure Quality (4 dims, 0–16)",
        )
        ax.plot(
            annual["year"],
            annual["mean_adj_total_pooled_loglen"],
            color="#2f855a",
            lw=1.8,
            ls="--",
            marker="^",
            label="Length-adjusted Total (pooled log-len OLS)",
        )
        ax.plot(
            annual["year"],
            annual["mean_disclosure"],
            color="#718096",
            lw=1.5,
            ls=":",
            marker="d",
            label="Disclosure Quality alone (0–4)",
        )
        ax.set_xticks(list(YEARS))
        ax.set_xlabel("Year")
        ax.set_ylabel("Mean score")
        ax.set_title("B. Annual trends with and without Disclosure Quality", loc="left", fontweight="bold")
        ax.legend(frameon=False, fontsize=8, loc="upper left")
        ax.grid(axis="y", color="#e2e8f0", lw=0.7)
        ax.spines[["top", "right"]].set_visible(False)

        # Panel C: Official CDP Grade agreement (Kendall tau-b)
        ax = axes[1, 0]
        ax.plot(grades["year"], grades["tau_b_total"], color="#1f4e79", lw=2.0, marker="o", label="Full Total_Score")
        ax.plot(
            grades["year"],
            grades["tau_b_no_disclosure"],
            color="#c05621",
            lw=2.0,
            marker="s",
            label="Excl. Disclosure Quality (4 dims)",
        )
        ax.plot(
            grades["year"],
            grades["tau_b_total_resid_loglen"],
            color="#2f855a",
            lw=1.8,
            ls="--",
            marker="^",
            label="Total_Score residualized on log(length)",
        )
        ax.plot(
            grades["year"],
            grades["tau_b_char_len_only"],
            color="#805ad5",
            lw=1.6,
            ls=":",
            marker="d",
            label="Raw character length only",
        )
        ax.axhline(0, color="#a0aec0", lw=0.8)
        ax.set_xticks(list(range(2013, 2021)))
        ax.set_ylim(-0.46, 0.82)
        ax.set_xlabel("Year")
        ax.set_ylabel("Kendall's τ_b with official CDP grade")
        ax.set_title("C. External CDP-grade alignment sensitivity", loc="left", fontweight="bold")
        ax.legend(frameon=False, fontsize=8, loc="upper left", ncol=2, columnspacing=1.0)
        ax.grid(axis="y", color="#e2e8f0", lw=0.7)
        ax.spines[["top", "right"]].set_visible(False)

        # Panel D: Within-year R^2 of log1p(char_len) with each score component
        ax = axes[1, 1]
        ax.plot(
            annual["year"],
            annual["within_year_r2_disc_log1p_len"],
            color="#718096",
            lw=1.8,
            ls=":",
            marker="d",
            label="Disclosure Quality ~ log(len)",
        )
        ax.plot(
            annual["year"],
            annual["within_year_r2_total_log1p_len"],
            color="#1f4e79",
            lw=2.0,
            marker="o",
            label="Total Score ~ log(len)",
        )
        ax.plot(
            annual["year"],
            annual["within_year_r2_nodisc_log1p_len"],
            color="#c05621",
            lw=2.0,
            marker="s",
            label="4 Substantive Dims ~ log(len)",
        )
        ax.set_xticks(list(YEARS))
        ax.set_ylim(-0.02, 1.02)
        ax.set_xlabel("Year")
        ax.set_ylabel("Within-year R²")
        ax.set_title("D. Within-year variance explained by log(length)", loc="left", fontweight="bold")
        ax.legend(frameon=False, fontsize=8, loc="center right")
        ax.grid(axis="y", color="#e2e8f0", lw=0.7)
        ax.spines[["top", "right"]].set_visible(False)

        fig.suptitle(
            "Response-length and Disclosure-Quality sensitivity analysis (2010–2020, N = 20,446)",
            fontweight="bold",
        )
        fig.savefig(output_base.with_suffix(".pdf"), facecolor="white")
        fig.savefig(output_base.with_suffix(".png"), dpi=300, facecolor="white")
        plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables-dir", type=Path, default=ROOT / "results" / "tables")
    parser.add_argument("--figures-dir", type=Path, default=ROOT / "results" / "figures" / "generated")
    args = parser.parse_args()
    args.tables_dir.mkdir(parents=True, exist_ok=True)
    args.figures_dir.mkdir(parents=True, exist_ok=True)

    panel = load_panel(ROOT)
    overall, annual = analyze_annual(panel)
    repeat_respondents = analyze_repeat_respondents(panel)
    grades = analyze_official_grades(ROOT, panel)
    country_df, sector_df = analyze_groups(ROOT, panel)
    lang_df = analyze_language_length(ROOT, panel)

    # Cross-country rank correlation (Total vs Excl. Disclosure, among countries with n >= 5)
    country_rank_checks = {}
    for year in range(2014, 2021):
        sub = country_df.loc[country_df["year"].eq(year) & country_df["meets_min_n_5"]]
        if len(sub) >= 4 and sub["mean_no_disclosure"].nunique() > 1:
            rho, pval = stats.spearmanr(sub["mean_total"], sub["mean_no_disclosure"])
            country_rank_checks[str(year)] = {
                "n_countries_min5": int(len(sub)),
                "spearman_rho_total_vs_nodisc": float(rho),
                "p_value": float(pval),
            }
    overall["country_rank_correlation_min5_2014_2020"] = country_rank_checks

    (args.tables_dir / "length_sensitivity_overall.json").write_text(
        json.dumps(overall, indent=2) + "\n", encoding="utf-8"
    )
    annual.to_csv(args.tables_dir / "length_sensitivity_annual.csv", index=False, float_format="%.10g")
    repeat_respondents.to_csv(
        args.tables_dir / "length_sensitivity_repeat_respondents.csv",
        index=False,
        float_format="%.10g",
        lineterminator="\n",
    )
    grades.to_csv(
        args.tables_dir / "length_sensitivity_official_grades.csv", index=False, float_format="%.10g"
    )
    country_df.to_csv(args.tables_dir / "country_year_sensitivity.csv", index=False, float_format="%.10g")
    sector_df.to_csv(args.tables_dir / "sector_year_sensitivity.csv", index=False, float_format="%.10g")
    lang_df.to_csv(args.tables_dir / "language_length_sensitivity.csv", index=False, float_format="%.10g")

    plot_sensitivity(
        panel,
        annual,
        grades,
        overall,
        args.figures_dir / "length_sensitivity_analysis",
    )
    print(json.dumps(overall, indent=2))
    print("\nSaved sensitivity CSVs and figure to results/.")


if __name__ == "__main__":
    main()
