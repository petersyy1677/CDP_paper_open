# Rubrics and Prompts

All prompts and generated evaluation rubrics used in Section 4 of the paper.

## Files

- [prompt_yearly_rubric.txt](prompt_yearly_rubric.txt): Step 1 prompt used to induce each annual rubric and score each year's CSV of open-ended business-strategy responses.
- [yearly/](yearly/): All 11 automatically induced yearly rubrics (`rubric_2010.txt` through `rubric_2020.txt`). `rubric_2010.txt` corresponds to **Table 3** (`tab:2010_rubric`) in the manuscript.
- [prompt_master_rubric.txt](prompt_master_rubric.txt): Step 2 prompt combining all 11 yearly rubrics to derive the harmonized master rubric.
- [master_rubric.txt](master_rubric.txt): The harmonized five-dimension master rubric (0–4 points per dimension, 0–20 total), corresponding to **Table 4** (`tab:master_rubric`) in the manuscript.
- [prompts_bloomberg_2010_2020.txt](prompts_bloomberg_2010_2020.txt): Year-masked Bloomberg 2010–2020 prompt used for the rubric-free baseline experiment in Section 4.2 (`fig:scoring_naive`).

## Business-Strategy Question Scope by Year

As recorded in [pipeline_legacy/preprocess_data.py](../pipeline_legacy/preprocess_data.py), each annual input CSV (`data/answers/company_answers_YEAR.csv`) extracts the open-ended questions CDP placed in the business-strategy section of that year's Supply Chain Climate Change questionnaire:

| Years | Extracted CDP Question Prefix(es) | Answer Columns |
|---|---|---:|
| 2010 | `9.1.` | 1 |
| 2011–2013 | `2.2` | 3–4 |
| 2014–2017 | `CC2.2` (`CC2.2c`/`d` internal carbon pricing from 2015) | 3–5 |
| 2018–2019 | `C3.1` (introduces scenario analysis `C3.1a`/`b`) | 7 |
| 2020 | `C3.1`, `C-FS3` (adds financial-services policy questions) | 24 |
