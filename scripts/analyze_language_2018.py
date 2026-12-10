# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib>=3.8", "openpyxl>=3.1", "pandas>=2.2", "scipy>=1.12", "statsmodels>=0.14"]
# ///
"""Compare all recorded 2018 CDP rubric scores by response language.

Adapted from CDP-project/analyze_cdp_2018_japanese_language.py with clean
repository paths and saved CSV outputs under results/tables/.
"""

from __future__ import annotations

from itertools import combinations
from pathlib import Path
import re
import unicodedata
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.oneway import anova_oneway


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TABLES_OUT = ROOT / "results" / "tables"
FIGURES_OUT = ROOT / "results" / "figures" / "generated"
ALIST_FILE = DATA / "official_grades" / "cdp_company_year_score_2018_climate_all.xlsx"
GROUPS = ("English only", "Japanese only", "English + Japanese")
ALIST_ALIASES = {"Nippon Yusen Kaisha Line": "Nippon Yusen Kaisha (NYK Line)"}
LETTER_GRADES = {"A", "A-", "B", "B-", "C", "C-", "D", "D-", "F"}
RUBRICS = {
    "Master": {
        "file": "company_scores_master_rubric_2018.csv",
        "scores": {
            "Total_Score": "Total score",
            "Strategic_Integration": "Strategic integration",
            "Scenario_Analysis": "Scenario analysis",
            "Governance_Policy": "Governance and policy",
            "Targets_Metrics_Price": "Targets, metrics, and price",
            "Disclosure_Quality": "Disclosure quality",
        },
    },
    "Climate": {
        "file": "company_climate_scores_2018.csv",
        "scores": {
            "total_score": "Total score",
            "strategic_score": "Strategic integration",
            "scenario_score": "Scenario analysis",
            "int_score": "Integration explanation depth",
            "barrier_score": "Barrier explanation",
        },
    },
}
TOTAL_SCORE_COLUMNS = {"Master": "Total_Score", "Climate": "total_score"}
GROUP_STYLES = {
    "English only": {"color": "#0072B2", "marker": "o"},
    "Japanese only": {"color": "#D55E00", "marker": "s"},
    "English + Japanese": {"color": "#009E73", "marker": "^"},
}


def load_cohort() -> pd.DataFrame:
    cohort = pd.read_csv(DATA / "language" / "company_response_language_2018_japanese.csv")
    answers = pd.read_csv(DATA / "answers" / "company_answers_2018.csv", usecols=["Company_Name"])
    answers.index += 1
    source_names = answers["Company_Name"].reindex(cohort["csv_data_row"])
    if not source_names.reset_index(drop=True).equals(cohort["Company_Name"]):
        raise ValueError("Language cohort names and answer record numbers disagree.")
    return cohort


def normalize_company_name(name: str) -> str:
    normalized = unicodedata.normalize("NFKC", str(name)).casefold()
    normalized = re.sub(r"[^a-z0-9]+", " ", normalized)
    normalized = re.sub(
        r"\b(incorporated|corporation|corp|company|co|limited|ltd|inc|kabushiki|kaisha)\b",
        " ",
        normalized,
    )
    return " ".join(normalized.split())


def summarize_alist(cohort: pd.DataFrame) -> pd.DataFrame:
    alist = pd.read_excel(ALIST_FILE)
    alist = alist.loc[pd.to_numeric(alist["year"], errors="coerce").eq(2018)]
    scores_by_name = dict(zip(alist["company_name"], alist["score"]))
    scores_by_normalized_name: dict[str, list[tuple[str, object]]] = {}
    for company, score in zip(alist["company_name"], alist["score"]):
        key = normalize_company_name(company)
        scores_by_normalized_name.setdefault(key, []).append((company, score))

    matched_scores = []
    for company in cohort["Company_Name"]:
        if company in scores_by_name:
            match = (company, scores_by_name[company])
        else:
            candidates = scores_by_normalized_name.get(normalize_company_name(company), [])
            if len(candidates) == 1:
                match = candidates[0]
            elif company in ALIST_ALIASES:
                target = ALIST_ALIASES[company]
                match = (target, scores_by_name[target])
            else:
                match = (None, None)
        matched_scores.append(match)

    result = cohort[["Company_Name", "response_language"]].copy()
    result[["alist_company", "alist_grade"]] = pd.DataFrame(matched_scores, index=result.index)
    result["has_grade"] = result["alist_grade"].isin(LETTER_GRADES)
    result["is_a_list"] = result["alist_grade"].eq("A")
    summary = (
        result.groupby("response_language")
        .agg(
            companies=("Company_Name", "size"),
            matched=("alist_company", "count"),
            scoreable=("has_grade", "sum"),
            a_list=("is_a_list", "sum"),
        )
        .reindex(GROUPS)
    )
    summary["unscored_matched"] = summary["matched"] - summary["scoreable"]
    summary["unmatched"] = summary["companies"] - summary["matched"]
    summary["share_of_group_pct"] = summary["a_list"] / summary["companies"] * 100
    summary["share_of_scored_pct"] = summary["a_list"] / summary["scoreable"] * 100

    TABLES_OUT.mkdir(parents=True, exist_ok=True)
    summary.to_csv(TABLES_OUT / "cdp_2018_japanese_alist_summary.csv", index_label="response_language")
    print("\nCDP 2018 A-list membership (grade A only; A- is not counted)")
    print(summary.to_string(float_format="%.2f"))
    return summary


def analyze_outcome(joined: pd.DataFrame, rubric: str, score_name: str, label: str):
    grouped = joined.groupby("response_language")
    samples = {group: grouped.get_group(group)[score_name].dropna().to_numpy() for group in GROUPS}
    if any(len(values) == 0 for values in samples.values()):
        raise ValueError(f"No score data for every language group in {rubric}: {label}.")

    summary = grouped[score_name].agg(["count", "mean", "std", "median", "min", "max"])
    summary = summary.rename(columns={"count": "n"}).reindex(GROUPS)
    descriptive = {"rubric": rubric, "score": label}
    for group in GROUPS:
        descriptive[f"{group} n"] = int(summary.loc[group, "n"])
        descriptive[f"{group} mean"] = float(summary.loc[group, "mean"])
        descriptive[f"{group} SD"] = float(summary.loc[group, "std"])
        descriptive[f"{group} median"] = float(summary.loc[group, "median"])

    result = {"rubric": rubric, "score": label}
    nonconstant = pd.concat([pd.Series(values) for values in samples.values()]).nunique() > 1
    if nonconstant:
        rank = stats.kruskal(*samples.values())
        result["Kruskal-Wallis H"] = float(rank.statistic)
        result["Kruskal-Wallis p"] = float(rank.pvalue)
    else:
        result["Kruskal-Wallis H"] = float("nan")
        result["Kruskal-Wallis p"] = float("nan")

    group_variances = [values.var(ddof=1) if len(values) > 1 else 0 for values in samples.values()]
    if all(variance > 0 for variance in group_variances) and nonconstant:
        omnibus = anova_oneway(list(samples.values()), use_var="unequal")
        result["Welch F"] = float(omnibus.statistic)
        result["Welch df2"] = float(omnibus.df_denom)
        result["Welch p"] = float(omnibus.pvalue)
    else:
        result["Welch F"] = float("nan")
        result["Welch df2"] = float("nan")
        result["Welch p"] = float("nan")

    comparisons = []
    for first, second in combinations(GROUPS, 2):
        first_values, second_values = samples[first], samples[second]
        if first_values.var(ddof=1) == 0 and second_values.var(ddof=1) == 0:
            continue
        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore",
                message="Precision loss occurred in moment calculation due to catastrophic cancellation",
                category=RuntimeWarning,
            )
            test = stats.ttest_ind(first_values, second_values, equal_var=False)
        ci = test.confidence_interval()
        comparisons.append(
            {
                "rubric": rubric,
                "score": label,
                "contrast": f"{first} minus {second}",
                "difference": float(first_values.mean() - second_values.mean()),
                "95% CI lower": float(ci.low),
                "95% CI upper": float(ci.high),
                "Welch t": float(test.statistic),
                "df": float(test.df),
                "p": float(test.pvalue),
            }
        )
    return descriptive, result, comparisons


def plot_total_score_comparison(cohort: pd.DataFrame) -> None:
    """Save means and 95% t intervals for the two rubric totals."""
    FIGURES_OUT.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True, layout="constrained")
    y_positions = {group: position for group, position in zip(GROUPS, (2, 1, 0))}
    group_sizes = {}

    for axis, (rubric, score_column) in zip(axes, TOTAL_SCORE_COLUMNS.items()):
        score_file = RUBRICS[rubric]["file"]
        scores = pd.read_csv(DATA / "scored" / score_file)
        joined = cohort.merge(scores, on="Company_Name", how="left", validate="one_to_one")
        for group in GROUPS:
            values = joined.loc[joined["response_language"].eq(group), score_column].dropna().to_numpy()
            n = len(values)
            if n < 2:
                raise ValueError(f"Need at least two scores for {group} in {rubric}.")
            group_sizes[group] = n
            mean = values.mean()
            half_width = stats.t.ppf(0.975, df=n - 1) * stats.sem(values)
            style = GROUP_STYLES[group]
            axis.errorbar(
                mean,
                y_positions[group],
                xerr=[[half_width], [half_width]],
                fmt=style["marker"],
                color=style["color"],
                markeredgecolor="black",
                markersize=7,
                capsize=4,
                linewidth=1.4,
            )
            axis.annotate(
                f"{mean:.2f}",
                (mean + half_width, y_positions[group]),
                xytext=(5, 0),
                textcoords="offset points",
                va="center",
                fontsize=9,
                color=style["color"],
            )

        axis.set_title(f"{rubric} rubric total")
        axis.set_xlim(0, 12)
        axis.set_xticks(range(0, 13, 2))
        axis.set_xlabel("Score (0–12)")
        axis.set_ylim(-0.5, 2.5)
        axis.grid(axis="x", color="#D9D9D9", linewidth=0.8)
        axis.set_axisbelow(True)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)

    axes[0].set_yticks([y_positions[group] for group in GROUPS])
    axes[0].set_yticklabels([f"{group} (n={group_sizes[group]})" for group in GROUPS])
    fig.suptitle("2018 rubric totals by response language")
    fig.savefig(FIGURES_OUT / "cdp_2018_japanese_language_score_comparison.png", dpi=300)
    svg_path = FIGURES_OUT / "cdp_2018_japanese_language_score_comparison.svg"
    fig.savefig(svg_path)
    svg_lines = svg_path.read_text(encoding="utf-8").splitlines()
    svg_path.write_text("\n".join(line.rstrip() for line in svg_lines) + "\n", encoding="utf-8")
    plt.close(fig)


def main() -> None:
    cohort = load_cohort()
    summarize_alist(cohort)
    plot_total_score_comparison(cohort)

    descriptive_rows, omnibus_rows, pairwise_rows = [], [], []
    for rubric, specification in RUBRICS.items():
        scores = pd.read_csv(DATA / "scored" / specification["file"])
        joined = cohort.merge(scores, on="Company_Name", how="left", validate="one_to_one")
        for score_name, label in specification["scores"].items():
            descriptive, omnibus, comparisons = analyze_outcome(joined, rubric, score_name, label)
            descriptive_rows.append(descriptive)
            omnibus_rows.append(omnibus)
            pairwise_rows.extend(comparisons)

    descriptive = pd.DataFrame(descriptive_rows)
    omnibus = pd.DataFrame(omnibus_rows)
    pairwise = pd.DataFrame(pairwise_rows)

    for method in ("Kruskal-Wallis", "Welch"):
        p_column = f"{method} p"
        adjusted_column = f"{method} Holm p"
        omnibus[adjusted_column] = float("nan")
        valid = omnibus[p_column].notna()
        omnibus.loc[valid, adjusted_column] = multipletests(
            omnibus.loc[valid, p_column], method="holm"
        )[1]
    pairwise["Holm p"] = multipletests(pairwise["p"], method="holm")[1]

    TABLES_OUT.mkdir(parents=True, exist_ok=True)
    descriptive.to_csv(TABLES_OUT / "cdp_2018_japanese_score_descriptives.csv", index=False)
    omnibus.to_csv(TABLES_OUT / "cdp_2018_japanese_score_omnibus.csv", index=False)
    pairwise.to_csv(TABLES_OUT / "cdp_2018_japanese_score_pairwise.csv", index=False)
    print(f"Saved 2018 language analysis tables to {TABLES_OUT.relative_to(ROOT)} and figures to {FIGURES_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
