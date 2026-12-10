# Yearly rubrics and master scoring

Paper content: the rubric workflow (`fig:our-workflow`), 2010 rubric (`tab:2010_rubric`), and master rubric (`tab:master_rubric`).

Inputs are `source/data/scored/rubric_2010.txt` through `rubric_2020.txt`, `rubric_all.txt`, `11rubrics_to_onemaster_rubric.txt`, and `source/data/company_answers_YEAR.csv`. Historical prompts are in `source/scoring_history/prompts_2010_2020.txt`; scoring entry points are `source/grading_csv_whole.py` and `source/scoring_history/grading_each_company.py`.

Saved outputs include all 11 `company_climate_scores_YEAR.csv` and `company_scores_master_rubric_YEAR.csv` tables. The workflow's final `chatgpt_latex_v1.pdf` artwork was not recovered. Missing `_copy.csv` inputs and conflicting GPT model descriptions limit exact inference reproduction. Existing prompts document the historical method; running them can invoke paid model APIs.

[Paper artifact index](../../ARTIFACT_INDEX.md) · [Reproduction instructions](../../REPRODUCE.md) · [Audit](../../AUDIT.md)
