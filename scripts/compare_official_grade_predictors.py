# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib>=3.8", "numpy>=1.26", "openpyxl>=3.1", "pandas>=2.2", "scikit-learn>=1.5", "scipy>=1.12", "statsmodels>=0.14"]
# ///
"""Compare rankings of matched A/A− disclosures in held-out company groups."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline

from analyze_length_sensitivity import ROOT, load_panel, match_valid_official_grades


FOLDS = 5
SEED = 42


def compare(frame: pd.DataFrame) -> pd.DataFrame:
    a_tier = frame["clean_grade"].isin(["A", "A-"])
    groups = (
        frame["Company_Name"]
        .str.normalize("NFKC")
        .str.casefold()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
    responses = frame["response_text"]
    splits = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=SEED)
    rows = []

    for fold, (train, test) in enumerate(splits.split(responses, a_tier, groups), start=1):
        model = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=20_000),
            LogisticRegression(max_iter=1000),
        )
        model.fit(responses.iloc[train], a_tier.iloc[train])
        predictors = {
            "word_tfidf_logistic": model.predict_proba(responses.iloc[test])[:, 1],
            "master_total": frame["Total_Score"].iloc[test],
            "response_character_count": frame["char_len"].iloc[test],
        }
        test_labels = a_tier.iloc[test]
        for predictor, scores in predictors.items():
            rows.append(
                {
                    "fold": str(fold),
                    "predictor": predictor,
                    "test_firm_years": len(test),
                    "test_company_name_groups": groups.iloc[test].nunique(),
                    "test_a_tier": int(test_labels.sum()),
                    "test_a_tier_prevalence": test_labels.mean(),
                    "roc_auc": roc_auc_score(test_labels, scores),
                    "average_precision": average_precision_score(test_labels, scores),
                }
            )

    fold_results = pd.DataFrame(rows)
    mean_results = (
        fold_results.groupby("predictor", sort=False)[["roc_auc", "average_precision"]]
        .mean()
        .reset_index()
        .assign(
            fold="mean",
            test_firm_years=len(frame),
            test_company_name_groups=groups.nunique(),
            test_a_tier=int(a_tier.sum()),
            test_a_tier_prevalence=a_tier.mean(),
        )
    )
    return pd.concat([fold_results, mean_results], ignore_index=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "results" / "tables" / "official_grade_predictor_comparison.csv",
    )
    args = parser.parse_args()
    panel = load_panel(ROOT, include_text=True)
    matched = pd.concat(
        [match_valid_official_grades(ROOT, panel, year) for year in range(2013, 2021)],
        ignore_index=True,
    )
    results = compare(matched)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.output, index=False, float_format="%.10g", lineterminator="\n")


if __name__ == "__main__":
    main()
