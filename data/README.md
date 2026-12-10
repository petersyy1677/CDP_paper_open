# Paper-Scoped Derived Data

This directory contains only the derived datasets required to verify the manuscript's 2010–2020 analyses and peer-review sensitivity checks.

| Subdirectory | Contents | Used By |
|---|---|---|
| [answers/](answers/) | `company_answers_2010.csv`–`2020.csv` contain verbatim extracted business-strategy responses for 20,446 scored firm-years, including some closed fields retained by question prefix | Length sensitivity, language cohorts, official-grade predictor comparison, legacy scoring scripts |
| [scored/](scored/) | `company_climate_scores_2010.csv`–`2020.csv` (yearly rubric scores), `company_scores_master_rubric_2010.csv`–`2020.csv` (master rubric scores), `company_scores_onebyone_2010.csv`, `question_answer_df.csv`, `selected_companies.csv` | All core tables, dimension distributions, official-grade agreement, sector/country trends, sensitivity checks |
| [official_grades/](official_grades/) | `cdp_company_year_score_2010_climate_all.xlsx`–`2020`: official CDP Climate Change grade records | Table 6, Figure 7, 2017/2018 language A-list representation |
| [metadata_summary/](metadata_summary/) | `Copy of Supply Chain CDP CC 2010..2020_Public Data_summary.xlsx`: firm country and industry-group metadata (`N = 20,709` distinct firm-years) | Figure 2, Response-Letter firm counts table, sector/country scores, Appendix B–C p-values |
| [rubric_free_baseline/](rubric_free_baseline/) | `fig3_data.py`, `Bloomberg_different_methods`, `Bloomberg_other_model_score.txt` | Figure 4 (`fig:scoring_naive`) |
| [corpus_terms/](corpus_terms/) | Historical word-frequency aggregates (`supplychain*.csv`, `all_industry_across_time.txt`) | Figure 3 (`fig:word_frequency`) |
| [language/](language/) | 2010–2020 response-language count summary, local Japanese-script screen, and 2017/2018 Japanese-background cohorts ([README](language/README.md)) | Reviewers 1 & 2 non-English language-bias analyses |
| [synthetic_validation/](synthetic_validation/) | `2020_syn.txt`: ordered synthetic 2020 responses (`0`–`20` rubric progression) | Cited in Response Letter to Reviewer 2 (Validation) |

## Excluded Raw Proprietary Workbooks

Raw proprietary CDP Investor and Supply Chain Excel workbooks (`data/Investor/*.xlsx` and `data/Supplier/*.xlsx` in the upstream research repository) are not redistributed here. Their original filenames, expected byte lengths, and SHA-256 checksums are documented in [provenance/DATA_DEPENDENCIES.json](../provenance/DATA_DEPENDENCIES.json).
