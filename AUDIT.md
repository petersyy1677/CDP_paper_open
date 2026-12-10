# Methodological and Evidence Audit

This document transparently summarizes what is independently verified from the preserved artifacts, what methodological caveats apply, and what remains outside the scope of the offline dataset.

## 1. Verified Reproductions

- **Annual firm counts (Response Letter Table vs. Manuscript Table 7):** Both series reconcile cleanly to different stages of the pipeline. Unique participating firms in `data/metadata_summary/` match the response-letter table exactly (375 in 2010 through 3,302 in 2020; **20,709** total firm-years). Scored open-ended business-strategy rows in `data/answers/` and `data/scored/` match Table 7 and Section 5.2 exactly (228 in 2010 through 3,302 in 2020; **20,446** total firm-years). All 20,446 master-score rows have `Total_Score` equal to the exact sum of the five dimensions (`0` mismatches).
- **Yearly-vs-master rubric agreement (Table 5):** All 11 annual Kendall $\tau_b$ values (0.5239–0.8498) match the manuscript to four decimal places. Positional row pairing (historical notebook) and exact `Company_Name` joining yield identical values in all 11 years.
- **Official CDP Climate Change grade agreement (Table 6 & Figure 7):** All 8 annual $(\tau_b, \gamma)$ pairs for 2013–2020 match the manuscript to four decimal places using exact company-name matching, minus-grade collapse (`A-`→`A`, etc.), and continuous `Total_Score`.
- **Appendix B & C exploratory adjacent-year comparisons:** `scripts/generate_pvalues.py` reproduces the signed p-value plots on a symmetric log scale with fixed y-axis labeling (`Signed p-value`) and explicit zero-variance markers (`×`), addressing Reviewer 3's axis-labeling critique.

## 2. Transparent Data-Quality and Methodological Findings

1. **Official-grade sample denominators and binning (Section 4.5, Table 6, Figure 7):**
   - For 2020, merging `cdp_company_year_score_2020_climate_all.xlsx` with `company_scores_master_rubric_2020.csv` yields **3,006** matched rows, **925** non-missing rows after dropping `"Not Available"` (the count printed in `run_alignment.ipynb` and cited in the Figure 7 caption), and **913** rows with valid letter grades (`F` through `A`) actually used in the plot and rank correlations (12 rows carried non-letter status codes). `results/tables/official_grade_agreement.csv` reports all three denominators for every year.
   - Although Section 4.5 prose mentions grouping rubric scores into five ordered categories, the recovered alignment notebook (`pipeline_legacy/notebooks/run_alignment.ipynb`) correlates official letter grades against continuous `Total_Score`. `official_grade_agreement.csv` retains the exact reproduced continuous-score statistics alongside equal-width and quantile 5-bin sensitivity columns.
   - Both official CDP grades and master-rubric scores derive from self-reported CDP submissions; positive association indicates consistency across disclosure assessments of different scope, not independent verification of physical emissions or operational implementation.

2. **Response length and Criterion 5 (`Disclosure_Quality`) sensitivity (Reviewers 2 & 3):**
   - Across all 20,446 firm-years, raw concatenated answer character length explains $R^2 = 0.531$ of `Total_Score` variance linearly ($R^2 = 0.603$ under `log1p(char_len)`), and `log1p(char_len)` explains $R^2 = 0.851$ of `Disclosure_Quality`.
   - Removing `Disclosure_Quality` leaves the four substantive dimensions (`Score_No_Disclosure`, range 0–16). In 2011–2013 all four substantive dimensions were recorded as zero; across 2015–2020, excluding `Disclosure_Quality` preserves cross-country rankings (Spearman $\rho = 0.833\text{–}1.000$ for countries with $n \ge 5$), preserves 2020 as the highest-scoring year (`mean = 5.42` vs. `2.80` in 2018 and `2.06` in 2019), and preserves 2018–2020 external CDP-grade alignment ($\tau_b = 0.349\text{–}0.459$ vs. $0.358\text{–}0.464$ full).
   - In 2014–2017 (when fewer substantive dimensions were covered in `CC2.2`), external grade agreement relies heavily on `Disclosure_Quality`, and raw character length alone correlates strongly with official CDP grades ($\tau_b = 0.440\text{–}0.606$). Full details are reported in [reports/LENGTH_AND_SAMPLE_SENSITIVITY.md](reports/LENGTH_AND_SAMPLE_SENSITIVITY.md).

3. **Non-English response-language effect (Reviewers 1 & 2):**
   - In both the 2018 (`n = 114`) and locally rebuilt 2017 (`n = 103`) Japanese-background cohorts, Japanese-only responses received significantly lower unadjusted master and yearly scores than English-only responses (−3.03 pts in 2018; −1.20 pts in 2017) and were ~7.7× shorter in raw Unicode character count (`367` vs. `2,827` median chars in 2018; `178` vs. `1,378` in 2017).
   - Once `log1p(char_len)` is controlled for in HC3-robust OLS, the negative Japanese-only penalty disappears and modestly reverses (`+0.89` pts, $p = 0.012$ in 2018; `+0.38` pts, $p = 0.034$ in 2017), confirming that raw character-count thresholds systematically penalize logographic/syllabic scripts such as Japanese. See [reports/CDP_2018_JAPANESE_LANGUAGE_SCORES.md](reports/CDP_2018_JAPANESE_LANGUAGE_SCORES.md), [reports/CDP_2017_JAPANESE_LANGUAGE_SCORES.md](reports/CDP_2017_JAPANESE_LANGUAGE_SCORES.md), and [reports/LENGTH_AND_SAMPLE_SENSITIVITY.md](reports/LENGTH_AND_SAMPLE_SENSITIVITY.md).

4. **Small-sample country counts (Reviewer 3):**
   - Exact country-year counts in `results/tables/country_year_sensitivity.csv` confirm that Russia's 2012 percentile spike to 100.0 is an `n = 1` artifact (the single Russian respondent scored `4.0`, equal to the 2012 cohort maximum). Across 2010–2020, Russia has `n = 0, 0, 1, 1, 2, 2, 1, 3, 4, 5, 6`. Sensitivity outputs filtered to `min_n >= 5` are included alongside the unfiltered Appendix B–C figures.

5. **Dimension-level zeros and questionnaire evolution:**
   - Business-strategy question coverage expanded across years (`1` column in 2010, `3–5` columns in 2011–2017, `7` columns in 2018–2019, `24` columns in 2020 including financial-services `C-FS3`). All recorded dimension zeros are preserved without imputation; an all-zero year (e.g., `Scenario_Analysis` prior to 2018 or `Governance_Policy` through 2019) characterizes only the extracted business-strategy questions and does not prove absence elsewhere in a firm's full CDP submission.

6. **Model-version provenance and missing raw LFS workbooks:**
   - Main dataset scoring in July 2025 used ChatGPT's GPT-4o CSV analysis interface, while archived API prototype scripts (`pipeline_legacy/grading_csv_whole.py`, `pipeline_legacy/grading_each_company.py`) reference `gpt-4.1` (with an older `4-o` comment) and `grading_csv_whole.py` references local `company_answers_YEAR_copy.csv` copies. Exact closed-model inference replay is therefore infeasible following GPT-4o deprecation; saved score files remain the authoritative record.
   - Raw proprietary Investor/Supplier CDP Excel workbooks were Git LFS pointers in the upstream repository and are not redistributed here; see [provenance/DATA_DEPENDENCIES.json](provenance/DATA_DEPENDENCIES.json).
   - Held-out human construct validation, post-2020 scoring, AI-rewriting experiments, and empirical compute/energy metering remain future work as stated in the manuscript's Conclusion.

7. **Selected-company trajectories and LaTeX editorial notes:**
   - `Porton` and `DOMINGUES PAES EMPRESA DE SEGURANCA` have no 2010 record under exact company names (`missing_selected_company_years = 2`); `results/tables/selected_company_trajectories.csv` leaves those cells missing rather than imputing zeros.
   - Sector regex groups can overlap (`Figure_one.ipynb`, `Sector_level_analysis_mod.ipynb`, `scripts/generate_pvalues.py`), so a firm may belong to more than one sector group. Adjacent-year p-values are exploratory and unadjusted for multiple testing; Sector Panel B uses total-score t-test p-values with median-percentile sign.
   - No root `LICENSE` existed in the upstream research repository, so none was added automatically.
