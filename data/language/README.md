# Response-Language Data

## Source Summary

`response_language_counts_2010_2020.csv` is the annual language-count table transcribed from the full multilingual screening summary supplied during revision. It retains pure-language and English-plus-language counts across all 20,446 firm-years from 2010 to 2020.

## Local Japanese-Script Screen

`company_year_japanese_script_screen_2010_2020.csv` is generated from every local `data/answers/company_answers_YEAR.csv` file by [scripts/analyze_language_2017.py](../../scripts/analyze_language_2017.py). It records company name, answer-record row number, combined answer-text length, number of Hiragana/Katakana code points, and a signal flag set at five or more kana. It screens for Japanese-script evidence only and does not classify other non-English languages.

`japanese_script_screen_counts_2010_2020.csv` summarizes that local screen by year.

## 2018 and 2017 Japanese-Background Cohorts

- `company_response_language_2018_japanese.csv`: 114-company 2018 Japanese-background cohort (17 English-only, 79 Japanese-only, 18 English + Japanese) analyzed by [scripts/analyze_language_2018.py](../../scripts/analyze_language_2018.py) and reported in [reports/CDP_2018_JAPANESE_LANGUAGE_SCORES.md](../../reports/CDP_2018_JAPANESE_LANGUAGE_SCORES.md).
- `company_response_language_2017_japanese_rebuilt.csv`: locally reconstructed 103-company 2017 Japanese-background cohort (35 English-only, 64 Japanese-only, 4 English + Japanese) analyzed by [scripts/analyze_language_2017.py](../../scripts/analyze_language_2017.py) and reported in [reports/CDP_2017_JAPANESE_LANGUAGE_SCORES.md](../../reports/CDP_2017_JAPANESE_LANGUAGE_SCORES.md).
- `cdp_2017_japanese_*.csv`: 2017 score descriptives, omnibus and pairwise Holm-adjusted tests, and official CDP grade-A (A-list) matching tables. Grade `A` alone counts as A-list (`A-` is excluded), and unmatched company names are not counted as non-A companies.
