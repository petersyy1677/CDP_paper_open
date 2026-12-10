# CDP 2018 Scores by Response Language in the Japanese-Response Cohort

This report compares all scored dimensions in both 2018 score files (`company_scores_master_rubric_2018.csv` and `company_climate_scores_2018.csv`). Japanese-only responses scored lower on strategic integration and disclosure quality in the master rubric, and on integration explanation depth in the yearly climate rubric. The master total and climate total also showed lower means for Japanese-only responses. Japanese-only companies had a small higher mean on the climate barrier-explanation component, which scores reported reasons for weak integration. Pairwise tests use Holm adjustment across all 27 testable comparisons.

For length-controlled regressions on this same 2018 cohort (testing whether the gap persists after accounting for `log1p(char_len)`), see [LENGTH_AND_SAMPLE_SENSITIVITY.md](LENGTH_AND_SAMPLE_SENSITIVITY.md).

## 2010–2020 Language-Screening Context

The supplied multilingual screening summary covers 20,446 company-year answer records from 2010–2020, reporting 16,556 language-classified records and 3,890 blank, too-short, or otherwise unreliable records excluded from language groups. Counts below are pure-language / English-plus-language counts; English-only is shown separately. The [machine-readable summary](../data/language/response_language_counts_2010_2020.csv) preserves these figures.

| Year | English only | Japanese pure / mixed | Chinese pure / mixed | Portuguese pure / mixed | Spanish pure / mixed | Other pure / mixed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2010 | 192 | 0 / 0 | 1 / 0 | 1 / 0 | 0 / 0 | 1 / 0 |
| 2011 | 563 | 0 / 0 | 2 / 0 | 3 / 0 | 7 / 0 | 3 / 0 |
| 2012 | 844 | 1 / 0 | 1 / 0 | 11 / 0 | 6 / 0 | 0 / 0 |
| 2013 | 1,434 | 4 / 1 | 3 / 1 | 10 / 0 | 5 / 0 | 2 / 1 |
| 2014 | 1,620 | 12 / 1 | 4 / 0 | 12 / 0 | 7 / 1 | 2 / 1 |
| 2015 | 1,801 | 19 / 4 | 4 / 2 | 16 / 0 | 23 / 1 | 4 / 1 |
| 2016 | 2,025 | 40 / 6 | 5 / 3 | 67 / 0 | 39 / 0 | 2 / 0 |
| 2017 | 2,193 | 63 / 6 | 12 / 5 | 111 / 0 | 90 / 0 | 3 / 1 |
| 2018 | 1,038 | 79 / 18 | 20 / 2 | 32 / 2 | 33 / 0 | 0 / 2 |
| 2019 | 1,453 | 122 / 1 | 181 / 7 | 54 / 0 | 54 / 1 | 1 / 0 |
| 2020 | 1,541 | 146 / 1 | 331 / 8 | 72 / 1 | 50 / 1 | 2 / 0 |
| **Total** | **14,704** | **486 / 38** | **564 / 28** | **389 / 3** | **314 / 4** | **20 / 6** |

The original full-archive language ZIP was later deleted; the annual table above is transcribed from the supplied summary, while the locally rebuilt [2010–2020 Japanese-script screen](../data/language/company_year_japanese_script_screen_2010_2020.csv) is generated reproducibly from the local answer CSVs. All 2018 cohort and score analyses below are fully reproduced from committed CSV/XLSX files in this repository.

## Candidate Comparison Matrix

Linking language background across years by exact company name (without inferring registration country or headquarters) identifies 1,215 companies with at least one non-English response history. Only the 2018 Japanese combination has more than 15 companies in all three groups:

| Year | Language background | English only | Pure language | Mixed |
| --- | --- | ---: | ---: | ---: |
| 2018 | Japanese | 17 | 79 | 18 |
| 2019 | Chinese | 24 | 181 | 7 |
| 2017 | Japanese | 36 | 63 | 6 |
| 2016 | Japanese | 25 | 40 | 6 |
| 2017 | Chinese | 52 | 12 | 5 |
| 2020 | Chinese | 5 | 331 | 8 |

## Cohort and Score Matching

The 2018 Japanese-background cohort contains **114 companies**: 17 with English-only answers in 2018 and Japanese response history in another year, 79 with Japanese-only answers, and 18 with mixed English–Japanese answers ([Cohort CSV](../data/language/company_response_language_2018_japanese.csv)). All 114 companies matched their exact names and record positions in [2018 answers](../data/answers/company_answers_2018.csv) and matched 1-to-1 to [Master scores](../data/scored/company_scores_master_rubric_2018.csv) and [Climate scores](../data/scored/company_climate_scores_2018.csv).

## CDP A-List Representation

Using the 2018 [official grade workbook](../data/official_grades/cdp_company_year_score_2018_climate_all.xlsx), grade `A` alone counts as A-list (`A-` is excluded). Company names were matched exactly or after case, punctuation, and legal-suffix normalization (plus the alias `"Nippon Yusen Kaisha Line"` → `"Nippon Yusen Kaisha (NYK Line)"`). Ten cohort names remained unmatched. Full CSV: [cdp_2018_japanese_alist_summary.csv](../results/tables/cdp_2018_japanese_alist_summary.csv).

| Response language | Confirmed A / group size | Confirmed A share of group | A / scoreable matched | A share of scoreable matched | Matched | Scoreable | Matched without grade | Unmatched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English only | 1 / 17 | 5.9% | 1 / 10 | 10.0% | 14 | 10 | 4 | 3 |
| Japanese only | 3 / 79 | 3.8% | 3 / 35 | 8.6% | 73 | 35 | 38 | 6 |
| English + Japanese | 0 / 18 | 0.0% | 0 / 13 | 0.0% | 17 | 13 | 4 | 1 |

Matched grade-A companies: *Nippon Yusen Kaisha Line* (English-only) and *Nabtesco Corporation*, *Sumitomo Chemical Co., Ltd.*, and *Toyota Industries Corporation* (Japanese-only).

## Scores for Every Rubric Dimension

Entries give mean (sample SD) across 17 English-only, 79 Japanese-only, and 18 mixed responses ([descriptives CSV](../results/tables/cdp_2018_japanese_score_descriptives.csv)).

| Rubric and dimension | English only mean (SD) | Japanese only mean (SD) | English + Japanese mean (SD) |
| --- | ---: | ---: | ---: |
| **Master total** | 7.76 (2.22) | 4.73 (2.99) | 7.83 (2.28) |
| Master strategic integration | 3.35 (1.11) | 1.78 (1.51) | 3.33 (1.19) |
| Master scenario analysis | 0.76 (0.97) | 0.49 (0.73) | 0.83 (0.92) |
| Master governance and policy | 0.00 (0.00) | 0.00 (0.00) | 0.00 (0.00) |
| Master targets, metrics, and price | 0.00 (0.00) | 0.00 (0.00) | 0.00 (0.00) |
| Master disclosure quality | 3.65 (0.79) | 2.46 (1.15) | 3.67 (0.69) |
| **Climate total** | 9.59 (1.97) | 6.62 (3.04) | 9.44 (2.68) |
| Climate strategic integration | 4.00 (0.00) | 3.29 (1.54) | 3.78 (0.94) |
| Climate scenario analysis | 2.06 (1.52) | 1.52 (1.29) | 2.22 (1.44) |
| Climate integration explanation depth | 3.53 (0.94) | 1.62 (1.22) | 3.39 (1.14) |
| Climate barrier explanation | 0.00 (0.00) | 0.19 (0.43) | 0.06 (0.24) |

![Point estimates and 95% confidence intervals for 2018 total master-rubric and climate-rubric scores by response-language group.](../results/figures/generated/cdp_2018_japanese_language_score_comparison.png)

## Overall and Pairwise Tests

Welch's one-way ANOVA is Holm-adjusted across the 7 outcomes with nonzero variance in all three groups; Kruskal–Wallis is Holm-adjusted across the 9 nonconstant outcomes ([omnibus CSV](../results/tables/cdp_2018_japanese_score_omnibus.csv)). Pairwise two-sided Welch t-tests are Holm-adjusted across all 27 testable pairs ([pairwise CSV](../results/tables/cdp_2018_japanese_score_pairwise.csv)).

| Rubric and dimension | Welch F (2, df2) | Welch Holm p | Kruskal–Wallis H (2) | Kruskal–Wallis Holm p |
| --- | ---: | ---: | ---: | ---: |
| Master total | 17.86 (34.89) | 0.0000228 | 23.45 | 0.0000405 |
| Master strategic integration | 17.89 (34.67) | 0.0000228 | 25.46 | 0.0000177 |
| Master scenario analysis | 1.46 (27.26) | 0.251 | 2.60 | 0.346 |
| Master governance and policy | — | — | — | — |
| Master targets, metrics, and price | — | — | — | — |
| Master disclosure quality | 22.21 (38.11) | 0.00000242 | 25.81 | 0.0000174 |
| Climate total | 15.92 (35.13) | 0.0000360 | 26.41 | 0.0000147 |
| Climate strategic integration | —* | — | 4.88 | 0.346 |
| Climate scenario analysis | 2.37 (28.53) | 0.223 | 4.71 | 0.346 |
| Climate integration explanation depth | 34.06 (32.88) | 0.0000000678 | 38.99 | 0.0000000308 |
| Climate barrier explanation | —* | — | 4.90 | 0.346 |

Significant pairwise contrasts (`Holm p < 0.05`, first group minus second group):

| Rubric and dimension | Contrast | Difference | 95% CI | Welch t (df) | Holm-adjusted p |
| --- | --- | ---: | ---: | ---: | ---: |
| Master total | English − Japanese | +3.03 | [1.73, 4.33] | 4.77 (29.95) | 0.000897 |
| Master total | Japanese − mixed | −3.10 | [−4.39, −1.81] | −4.89 (31.85) | 0.000616 |
| Master strategic integration | English − Japanese | +1.57 | [0.92, 2.22] | 4.91 (30.12) | 0.000619 |
| Master strategic integration | Japanese − mixed | −1.55 | [−2.22, −0.88] | −4.73 (30.86) | 0.000897 |
| Master disclosure quality | English − Japanese | +1.19 | [0.72, 1.66] | 5.17 (32.79) | 0.000274 |
| Master disclosure quality | Japanese − mixed | −1.21 | [−1.63, −0.79] | −5.84 (42.10) | 0.0000172 |
| Climate total | English − Japanese | +2.97 | [1.77, 4.16] | 5.05 (34.71) | 0.000323 |
| Climate total | Japanese − mixed | −2.82 | [−4.30, −1.35] | −3.93 (27.87) | 0.00822 |
| Climate strategic integration | English − Japanese | +0.71 | [0.36, 1.05] | 4.10 (78.00) | 0.00182 |
| Climate integration explanation depth | English − Japanese | +1.91 | [1.36, 2.46] | 7.15 (28.89) | 0.00000198 |
| Climate integration explanation depth | Japanese − mixed | −1.77 | [−2.39, −1.15] | −5.84 (26.59) | 0.0000855 |
| Climate barrier explanation | English − Japanese | −0.19 | [−0.29, −0.09] | −3.96 (78.00) | 0.00278 |

## Interpretation

Both the [2018 yearly rubric](../rubrics/yearly/rubric_2018.txt) and [master rubric](../rubrics/master_rubric.txt) include length/character-count guidelines that can disproportionately affect non-Latin scripts such as Japanese. As shown in [LENGTH_AND_SAMPLE_SENSITIVITY.md](LENGTH_AND_SAMPLE_SENSITIVITY.md), controlling for `log1p(char_len)` eliminates and modestly reverses the Japanese-only score deficit. Unadjusted language-based differences therefore do not establish lower underlying climate performance.

## Reproduce

```bash
uv run --python 3.12 --script scripts/analyze_language_2018.py
```

The script regenerates all CSV tables under `results/tables/cdp_2018_japanese_*.csv` and the figure in [PNG](../results/figures/generated/cdp_2018_japanese_language_score_comparison.png) and [SVG](../results/figures/generated/cdp_2018_japanese_language_score_comparison.svg) formats.
