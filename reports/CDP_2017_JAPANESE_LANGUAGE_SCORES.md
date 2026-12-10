# CDP 2017 Scores by Response Language in the Japanese-Response Cohort

This report repeats the 2018 response-language score comparison for the 2017 CDP data and adds official CDP A-list representation. Because the external multilingual-label archive was deleted, the 2017 cohort is reconstructed reproducibly from local answer CSVs using a documented Japanese-script screen and `langid` 1.1.6 English detection.

For length-controlled regressions on this same 2017 cohort, see [LENGTH_AND_SAMPLE_SENSITIVITY.md](LENGTH_AND_SAMPLE_SENSITIVITY.md).

## Locally Rebuilt Cohort

Across all 11 local answer files (`20,446` records), [scripts/analyze_language_2017.py](../scripts/analyze_language_2017.py) screens open-text answers for Hiragana/Katakana characters (`>=5` kana) and matches exact company names across years without using company nationality or headquarters. For 2017 (`CC2.2a`, `CC2.2b`, `CC2.2d`), mixed responses require a Japanese-script signal plus an English sentence (`>=40` chars, `>=25` Latin letters, `langid == "en"`), and the English-only control consists of English 2017 responses from companies showing a Japanese-script signal in another year.

| Year | Local answer records | Records with at least five Japanese kana |
| ---: | ---: | ---: |
| 2010 | 228 | 0 |
| 2011 | 659 | 0 |
| 2012 | 958 | 1 |
| 2013 | 1,600 | 7 |
| 2014 | 1,875 | 13 |
| 2015 | 2,163 | 24 |
| 2016 | 2,502 | 48 |
| 2017 | 2,862 | 68 |
| 2018 | 1,578 | 99 |
| 2019 | 2,719 | 124 |
| 2020 | 3,302 | 153 |
| **Total** | **20,446** | **537** |

| 2017 local group | Companies |
| --- | ---: |
| English only, with Japanese response history | 35 |
| Japanese-script response, no English sentence detected | 64 |
| English + Japanese evidence | 4 |
| **Total** | **103** |

Full screening outputs: [2017 cohort CSV](../data/language/company_response_language_2017_japanese_rebuilt.csv), [2010–2020 Japanese-script screen](../data/language/company_year_japanese_script_screen_2010_2020.csv), and [annual screen counts](../data/language/japanese_script_screen_counts_2010_2020.csv).

## Total Scores and Dimension Breakdown

All 103 cohort names matched 1-to-1 to both 2017 score files ([descriptives CSV](../data/language/cdp_2017_japanese_score_descriptives.csv)).

| Rubric and dimension | English only mean (SD) | Japanese only mean (SD) | English + Japanese mean (SD) |
| --- | ---: | ---: | ---: |
| **Master total** | 5.17 (1.60) | 3.97 (1.43) | 6.25 (0.50) |
| Master strategic integration | 0.14 (0.43) | 0.06 (0.24) | 0.00 (0.00) |
| Master scenario analysis | 0.00 (0.00) | 0.00 (0.00) | 0.00 (0.00) |
| Master governance and policy | 0.00 (0.00) | 0.00 (0.00) | 0.00 (0.00) |
| Master targets, metrics, and price | 1.86 (0.85) | 1.91 (0.61) | 2.25 (0.50) |
| Master disclosure quality | 3.17 (1.15) | 2.00 (1.18) | 4.00 (0.00) |
| **Climate total** | 7.34 (2.51) | 5.75 (2.40) | 8.75 (1.50) |
| Climate strategic integration | 3.54 (1.29) | 3.31 (1.52) | 4.00 (0.00) |
| Climate process detail | 2.46 (1.04) | 1.36 (1.26) | 3.00 (0.00) |
| Climate rationale for non-integration | 0.14 (0.43) | 0.06 (0.24) | 0.00 (0.00) |
| Climate internal carbon price | 1.00 (0.54) | 0.98 (0.38) | 1.25 (0.50) |
| Climate carbon-price-use detail | 0.20 (0.53) | 0.03 (0.18) | 0.50 (1.00) |

![Mean 2017 master-rubric and climate-rubric total scores with 95% confidence intervals by response-language group.](../results/figures/generated/cdp_2017_japanese_language_score_comparison.png)

## Overall and Significant Pairwise Tests

Omnibus Welch ANOVA and Kruskal–Wallis results ([omnibus CSV](../data/language/cdp_2017_japanese_score_omnibus.csv)) and significant Holm-adjusted pairwise Welch comparisons across 30 tests ([pairwise CSV](../data/language/cdp_2017_japanese_score_pairwise.csv)):

| Rubric and dimension | Contrast | Difference | 95% CI | Welch t (df) | Holm-adjusted p |
| --- | --- | ---: | ---: | ---: | ---: |
| Master total | English − Japanese | +1.20 | [0.56, 1.85] | 3.71 (63.47) | 0.0104 |
| Master total | Japanese − mixed | −2.28 | [−3.01, −1.55] | −7.43 (6.74) | 0.00439 |
| Master disclosure quality | English − Japanese | +1.17 | [0.68, 1.66] | 4.80 (71.70) | 0.000237 |
| Master disclosure quality | English − mixed | −0.83 | [−1.22, −0.43] | −4.26 (34.00) | 0.00395 |
| Master disclosure quality | Japanese − mixed | −2.00 | [−2.30, −1.70] | −13.54 (63.00) | 7.75 × 10⁻¹⁹ |
| Climate strategic integration | Japanese − mixed | −0.69 | [−1.07, −0.31] | −3.62 (63.00) | 0.0137 |
| Climate process detail | English − Japanese | +1.10 | [0.63, 1.57] | 4.65 (82.28) | 0.000342 |
| Climate process detail | Japanese − mixed | −1.64 | [−1.96, −1.32] | −10.38 (63.00) | 8.32 × 10⁻¹⁴ |

Notice that on the four substantive master-rubric dimensions combined (`Score_No_Disclosure`), English-only (`2.00`) and Japanese-only (`1.97`) were virtually identical (`diff = −0.031, p = 0.807`); nearly the entire −1.20 pt unadjusted total-score gap arose inside `Disclosure_Quality` (−1.17 pts).

## CDP A-List Representation

Only grade `A` counts as A-list (`A-` is excluded). Company-level matches: [cdp_2017_japanese_alist_matches.csv](../data/language/cdp_2017_japanese_alist_matches.csv); summary: [cdp_2017_japanese_alist_summary.csv](../data/language/cdp_2017_japanese_alist_summary.csv).

| Response language | Confirmed A / group size | Confirmed A share of group | A / scoreable matched | A share of scoreable matched | Matched | Scoreable | Unmatched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English only | 2 / 35 | 5.7% | 2 / 19 | 10.5% | 19 | 19 | 16 |
| Japanese only | 0 / 64 | 0.0% | 0 / 22 | 0.0% | 22 | 22 | 42 |
| English + Japanese | 0 / 4 | 0.0% | 0 / 4 | 0.0% | 4 | 4 | 0 |

The two confirmed grade-A companies are *Fujitsu Ltd.* and *Nabtesco Corporation* (both in the English-only group). Many Japanese-only names remained unmatched in the English-language A-list workbook (`42 / 64`), so zero confirmed matches does not prove absence of A-list firms among unmatched names.

## Reproduce

```bash
uv run --python 3.12 --script scripts/analyze_language_2017.py
```

The script rebuilds the row-level screen, 2017 cohort, test tables under `data/language/`, and the [PNG](../results/figures/generated/cdp_2017_japanese_language_score_comparison.png) and [SVG](../results/figures/generated/cdp_2017_japanese_language_score_comparison.svg) figure.
