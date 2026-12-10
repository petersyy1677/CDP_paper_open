# Ranking disclosures by official CDP grade

Reviewer 3 asked how the rubric compares with a simpler supervised classifier. This analysis uses **4,455 matched firm-years** from 2013–2020 with a valid letter grade under the same company-name matching and grade cleaning as the paper’s grade-agreement analysis. The binary outcome is an **A-tier grade** (A or A−), observed in 1,370 firm-years (30.8%). This grade tier includes A− and differs from the CDP A List designation.

## Evaluation

The evaluation uses five stratified folds grouped by company name after Unicode normalization, case folding, and whitespace normalization. Each of the 1,388 company-name groups is held out once, with all its years kept together. The classifier is L2-regularized logistic regression on word unigram and bigram TF-IDF features from the concatenated business-strategy responses. Terms must appear in at least two training responses, and the vocabulary is capped at 20,000 terms. The vocabulary, IDF weights, and classifier are fitted within each training fold. Hyperparameters were fixed across folds, and neither company names nor years were supplied as separate classifier features. The two comparison scores are the saved master-rubric total (0–20) and raw response character count, evaluated on exactly the same held-out rows.

## Results

| Ranking score | Mean ROC AUC | Mean average precision |
|---|---:|---:|
| Word TF-IDF logistic regression | 0.862 | 0.729 |
| Response character count | 0.817 | 0.621 |
| Saved master-rubric total | 0.629 | 0.435 |

The supervised classifier ranked A-tier disclosures more accurately than the two comparison scores on both metrics in every fold. Character count also outperformed the master total in all five folds. The prevalence of A-tier grades was about 0.308 in each fold. [Fold metrics and counts](../results/tables/official_grade_predictor_comparison.csv).

The CSV’s `mean` rows give equal-weight means of the five fold metrics and count all matched observations once.

## Interpretation

These estimates describe ranking agreement with the A-tier threshold among name-matched firms that had valid grades. Different company aliases may still fall in different folds, and the tokenizer does not segment Japanese words. All years contribute to the cross-validation, so the results address generalization across company-name groups within the study period. The saved master rubric was developed from the study corpus without official grades. The supervised classifier used official grades from its training folds. Both targets and rubric scores reflect CDP disclosures. Independent human scoring is necessary to assess agreement with human interpretation of the five rubric criteria.

## Reproduce

```bash
python scripts/compare_official_grade_predictors.py
```

The script operates offline from the existing repository data and writes aggregate metrics only. The reported run used Python 3.13.3 and scikit-learn 1.10.0.
