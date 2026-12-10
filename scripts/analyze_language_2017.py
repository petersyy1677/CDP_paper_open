# /// script
# requires-python = ">=3.12"
# dependencies = ["langid==1.1.6", "matplotlib>=3.8", "openpyxl>=3.1", "pandas>=2.2", "scipy>=1.12", "statsmodels>=0.14"]
# ///
"""Rebuild the 2017 Japanese-response cohort locally and compare its CDP scores.

Adapted from CDP-project/analyze_cdp_2017_japanese_language.py with clean
repository paths and outputs under data/language/ and results/.
"""

from __future__ import annotations

from itertools import combinations
from math import ceil
from pathlib import Path
import re
import unicodedata
import warnings

import langid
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
YEARS = range(2010, 2021)
YEAR = 2017
GROUPS = ("English only", "Japanese only", "English + Japanese")
KANA_RE = re.compile(r"[\u3040-\u30ff]")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[。！？!?])\s*|\n+")
LATIN_RE = re.compile(r"[A-Za-z]")
LETTER_GRADES = {"A", "A-", "B", "B-", "C", "C-", "D", "D-", "F"}
GROUP_STYLES = {
    "English only": {"color": "#0072B2", "marker": "o"},
    "Japanese only": {"color": "#D55E00", "marker": "s"},
    "English + Japanese": {"color": "#009E73", "marker": "^"},
}
RUBRICS = {
    "Master": {
        "file": "company_scores_master_rubric_2017.csv",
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
        "file": "company_climate_scores_2017.csv",
        "scores": {
            "Total": "Total score",
            "Strategic_Integration": "Strategic integration",
            "Process_Detail": "Process detail",
            "Rationale_NonIntegration": "Rationale for non-integration",
            "Internal_Carbon_Price": "Internal carbon price",
            "Carbon_Price_Use_Detail": "Carbon-price-use detail",
        },
    },
}
TOTAL_SCORE_COLUMNS = {"Master": "Total_Score", "Climate": "Total"}


def kana_count(value: object) -> int:
    return len(KANA_RE.findall(str(value)))


def response_text(frame: pd.DataFrame, columns: list[str]) -> pd.Series:
    return frame[columns].fillna("").astype(str).agg(" ".join, axis=1).str.strip()


def japanese_screen() -> pd.DataFrame:
    """Export row-level kana counts for every local answer file."""
    records = []
    annual = []
    for year in YEARS:
        answers = pd.read_csv(DATA / "answers" / f"company_answers_{year}.csv").fillna("")
        columns = [column for column in answers.columns if column != "Company_Name"]
        text = response_text(answers, columns)
        kana = text.map(kana_count)
        lengths = text.str.len()
        screen = pd.DataFrame(
            {
                "year": year,
                "Company_Name": answers["Company_Name"].astype(str),
                "csv_data_row": range(1, len(answers) + 1),
                "response_text_chars": lengths,
                "japanese_kana_chars": kana,
                "japanese_script_signal": kana.ge(5),
            }
        )
        records.append(screen)
        annual.append(
            {
                "year": year,
                "answer_records": len(answers),
                "records_with_at_least_5_kana": int(kana.ge(5).sum()),
                "companies_with_at_least_5_kana": int(
                    answers.loc[kana.ge(5), "Company_Name"].astype(str).nunique()
                ),
            }
        )

    screen = pd.concat(records, ignore_index=True)
    screen.to_csv(DATA / "language" / "company_year_japanese_script_screen_2010_2020.csv", index=False)
    pd.DataFrame(annual).to_csv(DATA / "language" / "japanese_script_screen_counts_2010_2020.csv", index=False)
    return screen


def is_english_sentence(text: str) -> bool:
    """Recognize a substantive English-only sentence inside a Japanese-signal response."""
    text = text.strip()
    if len(text) < 40 or len(LATIN_RE.findall(text)) < 25 or KANA_RE.search(text):
        return False
    return langid.classify(text)[0] == "en"


def is_english_response(text: str) -> bool:
    text = text.strip()
    return len(text) >= 50 and len(LATIN_RE.findall(text)) >= 25 and langid.classify(text)[0] == "en"


def build_cohort(screen: pd.DataFrame) -> pd.DataFrame:
    answers = pd.read_csv(DATA / "answers" / f"company_answers_{YEAR}.csv").fillna("")
    open_columns = [
        column
        for column in answers.columns
        if any(marker in column for marker in ("CC2.2a", "CC2.2b", "CC2.2d"))
    ]
    if not open_columns:
        raise ValueError("Could not find the 2017 open-ended answer fields.")
    text = response_text(answers, open_columns)
    kana = text.map(kana_count)
    length = text.str.len()
    english_history = set(
        screen.loc[screen["japanese_script_signal"] & screen["year"].ne(YEAR), "Company_Name"].astype(str)
    )
    history_by_company = (
        screen.loc[screen["japanese_script_signal"] & screen["year"].ne(YEAR)]
        .groupby("Company_Name")["year"]
        .apply(lambda years: "|".join(str(int(y)) for y in sorted(set(years))))
        .to_dict()
    )

    cohort_rows = []
    for idx, row in answers.iterrows():
        name = str(row["Company_Name"])
        row_text = text.iloc[idx]
        japanese_kana = int(kana.iloc[idx])
        other_years = history_by_company.get(name, "")
        if japanese_kana >= 5:
            english_evidence = any(
                is_english_sentence(sentence)
                for column in open_columns
                for sentence in SENTENCE_SPLIT_RE.split(str(row[column]))
            )
            group = "English + Japanese" if english_evidence else "Japanese only"
        elif name in english_history and is_english_response(row_text):
            group = "English only"
        else:
            continue

        cohort_rows.append(
            {
                "Company_Name": name,
                "csv_data_row": idx + 1,
                "response_language": group,
                "response_text_chars_2017": int(length.iloc[idx]),
                "japanese_kana_chars_2017": japanese_kana,
                "other_japanese_response_years": other_years,
                "language_screen_method": (
                    "Unicode kana signal (>=5); mixed requires a substantive English sentence; "
                    "English control requires prior/other-year Japanese signal and English language-ID"
                ),
            }
        )

    cohort = pd.DataFrame(cohort_rows)
    if cohort.empty or cohort["Company_Name"].duplicated().any():
        raise ValueError("The rebuilt 2017 Japanese cohort is empty or has duplicate company names.")
    cohort = cohort.sort_values(["response_language", "Company_Name"]).reset_index(drop=True)
    cohort.to_csv(DATA / "language" / "company_response_language_2017_japanese_rebuilt.csv", index=False)
    print("Rebuilt 2017 cohort sizes")
    print(cohort["response_language"].value_counts().reindex(GROUPS, fill_value=0).to_string())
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


def summarize_alist(cohort: pd.DataFrame):
    path = DATA / "official_grades" / "cdp_company_year_score_2017_climate_all.xlsx"
    alist = pd.read_excel(path)
    alist = alist.loc[pd.to_numeric(alist["year"], errors="coerce").eq(YEAR)]
    exact = dict(zip(alist["company_name"], alist["score"]))
    normalized: dict[str, list[tuple[str, object]]] = {}
    for company, score in zip(alist["company_name"], alist["score"]):
        normalized.setdefault(normalize_company_name(company), []).append((company, score))

    matches = []
    for company in cohort["Company_Name"]:
        if company in exact:
            matches.append((company, exact[company]))
        else:
            candidates = normalized.get(normalize_company_name(company), [])
            matches.append(candidates[0] if len(candidates) == 1 else (None, None))

    result = cohort[["Company_Name", "response_language"]].copy()
    result[["alist_company", "alist_grade"]] = pd.DataFrame(matches, index=result.index)
    result["has_grade"] = result["alist_grade"].isin(LETTER_GRADES)
    result["is_a_list"] = result["alist_grade"].eq("A")
    result.to_csv(DATA / "language" / "cdp_2017_japanese_alist_matches.csv", index=False)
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
    summary["matched_without_grade"] = summary["matched"] - summary["scoreable"]
    summary["unmatched"] = summary["companies"] - summary["matched"]
    summary["a_list_pct_of_group"] = summary["a_list"] / summary["companies"] * 100
    summary["a_list_pct_of_scoreable"] = summary["a_list"] / summary["scoreable"] * 100
    summary.to_csv(DATA / "language" / "cdp_2017_japanese_alist_summary.csv", index_label="response_language")
    return summary, result


def analyze_outcome(joined: pd.DataFrame, rubric: str, score_name: str, label: str):
    grouped = joined.groupby("response_language")
    samples = {group: grouped.get_group(group)[score_name].dropna().to_numpy() for group in GROUPS}
    if any(len(values) == 0 for values in samples.values()):
        raise ValueError(f"No score data for every language group in {rubric}: {label}.")

    descriptives = []
    for group in GROUPS:
        values = samples[group]
        descriptives.append(
            {
                "rubric": rubric,
                "score": label,
                "response_language": group,
                "n": len(values),
                "mean": float(values.mean()),
                "sd": float(values.std(ddof=1)),
                "median": float(pd.Series(values).median()),
            }
        )

    omnibus = {"rubric": rubric, "score": label}
    nonconstant = pd.concat([pd.Series(values) for values in samples.values()]).nunique() > 1
    if nonconstant:
        rank = stats.kruskal(*samples.values())
        omnibus["Kruskal-Wallis H"] = float(rank.statistic)
        omnibus["Kruskal-Wallis p"] = float(rank.pvalue)
    else:
        omnibus["Kruskal-Wallis H"] = float("nan")
        omnibus["Kruskal-Wallis p"] = float("nan")

    variances = [values.var(ddof=1) if len(values) > 1 else 0 for values in samples.values()]
    if all(variance > 0 for variance in variances) and nonconstant:
        result = anova_oneway(list(samples.values()), use_var="unequal")
        omnibus["Welch F"] = float(result.statistic)
        omnibus["Welch df2"] = float(result.df_denom)
        omnibus["Welch p"] = float(result.pvalue)
    else:
        omnibus["Welch F"] = float("nan")
        omnibus["Welch df2"] = float("nan")
        omnibus["Welch p"] = float("nan")

    pairs = []
    for first, second in combinations(GROUPS, 2):
        x, y = samples[first], samples[second]
        if x.var(ddof=1) == 0 and y.var(ddof=1) == 0:
            continue
        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore",
                message="Precision loss occurred in moment calculation due to catastrophic cancellation",
                category=RuntimeWarning,
            )
            result = stats.ttest_ind(x, y, equal_var=False)
        ci = result.confidence_interval()
        pairs.append(
            {
                "rubric": rubric,
                "score": label,
                "contrast": f"{first} minus {second}",
                "difference": float(x.mean() - y.mean()),
                "ci_lower": float(ci.low),
                "ci_upper": float(ci.high),
                "welch_t": float(result.statistic),
                "df": float(result.df),
                "p": float(result.pvalue),
            }
        )
    return descriptives, omnibus, pairs


def plot_totals(cohort: pd.DataFrame):
    FIGURES_OUT.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True, layout="constrained")
    y = {group: position for group, position in zip(GROUPS, (2, 1, 0))}
    sizes = {}
    maxima = []
    total_data = {}

    for rubric, column in TOTAL_SCORE_COLUMNS.items():
        scores = pd.read_csv(DATA / "scored" / RUBRICS[rubric]["file"])
        joined = cohort.merge(scores, on="Company_Name", how="left", validate="one_to_one")
        total_data[rubric] = joined
        maxima.extend(pd.to_numeric(joined[column], errors="coerce").dropna().tolist())
    axis_max = max(2, ceil(max(maxima) / 2) * 2)

    for axis, (rubric, column) in zip(axes, TOTAL_SCORE_COLUMNS.items()):
        joined = total_data[rubric]
        for group in GROUPS:
            values = joined.loc[joined["response_language"].eq(group), column].dropna().to_numpy()
            if len(values) < 2:
                raise ValueError(f"Need at least two recorded total scores for {group} in {rubric}.")
            sizes[group] = len(values)
            mean = values.mean()
            half = stats.t.ppf(0.975, df=len(values) - 1) * stats.sem(values)
            style = GROUP_STYLES[group]
            axis.errorbar(
                mean,
                y[group],
                xerr=[[half], [half]],
                fmt=style["marker"],
                color=style["color"],
                markeredgecolor="black",
                markersize=7,
                capsize=4,
                linewidth=1.4,
            )
            axis.annotate(
                f"{mean:.2f}",
                (mean + half, y[group]),
                xytext=(5, 0),
                textcoords="offset points",
                va="center",
                fontsize=9,
                color=style["color"],
            )
        axis.set_title(f"{rubric} rubric total")
        axis.set_xlim(0, axis_max)
        axis.set_xticks(range(0, axis_max + 1, 2))
        axis.set_xlabel(f"Score (0–{axis_max})")
        axis.set_ylim(-0.5, 2.5)
        axis.grid(axis="x", color="#D9D9D9", linewidth=0.8)
        axis.set_axisbelow(True)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)
    axes[0].set_yticks([y[group] for group in GROUPS])
    axes[0].set_yticklabels([f"{group} (n={sizes[group]})" for group in GROUPS])
    fig.suptitle("2017 scores by response language in the Japanese-response cohort")
    png = FIGURES_OUT / "cdp_2017_japanese_language_score_comparison.png"
    svg = FIGURES_OUT / "cdp_2017_japanese_language_score_comparison.svg"
    fig.savefig(png, dpi=300)
    fig.savefig(svg)
    svg_lines = svg.read_text(encoding="utf-8").splitlines()
    svg.write_text("\n".join(line.rstrip() for line in svg_lines) + "\n", encoding="utf-8")
    plt.close(fig)
    return png, svg


def main() -> None:
    screen = japanese_screen()
    cohort = build_cohort(screen)
    summarize_alist(cohort)

    descriptive_rows, omnibus_rows, pairwise_rows = [], [], []
    for rubric, specification in RUBRICS.items():
        scores = pd.read_csv(DATA / "scored" / specification["file"])
        joined = cohort.merge(scores, on="Company_Name", how="left", validate="one_to_one")
        for score_column, label in specification["scores"].items():
            descriptive, omnibus, pairs = analyze_outcome(joined, rubric, score_column, label)
            descriptive_rows.extend(descriptive)
            omnibus_rows.append(omnibus)
            pairwise_rows.extend(pairs)

    descriptive = pd.DataFrame(descriptive_rows)
    omnibus = pd.DataFrame(omnibus_rows)
    pairwise = pd.DataFrame(pairwise_rows)
    for method in ("Kruskal-Wallis", "Welch"):
        pcol = f"{method} p"
        adjusted = f"{method} Holm p"
        omnibus[adjusted] = float("nan")
        valid = omnibus[pcol].notna()
        if valid.any():
            omnibus.loc[valid, adjusted] = multipletests(omnibus.loc[valid, pcol], method="holm")[1]
    if not pairwise.empty:
        pairwise["Holm p"] = multipletests(pairwise["p"], method="holm")[1]

    descriptive.to_csv(DATA / "language" / "cdp_2017_japanese_score_descriptives.csv", index=False)
    omnibus.to_csv(DATA / "language" / "cdp_2017_japanese_score_omnibus.csv", index=False)
    pairwise.to_csv(DATA / "language" / "cdp_2017_japanese_score_pairwise.csv", index=False)
    png, svg = plot_totals(cohort)
    print(f"Saved 2017 language analysis tables to data/language/ and figures to {png.relative_to(ROOT)}, {svg.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
