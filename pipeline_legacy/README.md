# Legacy Pipeline Scripts and Notebooks

This directory preserves the original research scripts and Jupyter notebooks used during the 2025 development of the paper, with all hardcoded API keys scrubbed (see [provenance/SOURCE_CHANGES.json](../provenance/SOURCE_CHANGES.json)).

For reproducible offline verification, prefer the clean standalone scripts under [scripts/](../scripts/).

## Scripts

- [preprocess_data.py](preprocess_data.py): Extracts open-ended business-strategy questions from raw proprietary CDP Supply Chain Excel workbooks into `company_answers_YEAR.csv` (requires external raw workbooks listed in [provenance/DATA_DEPENDENCIES.json](../provenance/DATA_DEPENDENCIES.json)).
- [grading_csv_whole.py](grading_csv_whole.py): Scrubbed OpenAI Assistants API (`code_interpreter`) script for whole-CSV grading (`OPENAI_API_KEY` read from environment).
- [grading_each_company.py](grading_each_company.py): Scrubbed OpenAI Chat Completions JSON-mode script for per-company grading (`OPENAI_API_KEY` read from environment).
- [get_company_quantile.py](get_company_quantile.py): Extracts quantile-stratified example responses (`selected_companies.csv`, `question_answer_df.csv`).
- [calculate_word_frequency.py](calculate_word_frequency.py) & [calculate_word_frequency_specific_question.py](calculate_word_frequency_specific_question.py): Historical term-frequency scripts for Figure 3.
- [plot_rubric_free_baseline.py](plot_rubric_free_baseline.py): Offline replotting script (adapted from historical `Figure3.py`) that regenerates `results/figures/generated/rubric_free_Figure3{a..d}.pdf` from saved arrays in `data/rubric_free_baseline/fig3_data.py`.

## Historical Notebooks (`notebooks/`)

| Notebook | Paper Coverage | Notes |
|---|---|---|
| `Figure_one.ipynb` | Figure 2 (`fig:company_num`) | Country/sector participation & GDP normalization |
| `cdp2010_business_strategy_syy_supply_chain.ipynb`, `cdp2020_business_strategy_syy_supply_chain.ipynb` | Figure 3 (`fig:word_frequency`) | 2010 & 2020 country term frequency maps (2020 scrubbed of credentials) |
| `Batch_test_for_compnaies_runs_bloom_syy.ipynb` | Figure 4 (`fig:scoring_naive`) | Bloomberg rubric-free prompt/temperature trials (scrubbed of credentials) |
| `kendall_tau_test.ipynb`, `kendall_tau_test_mod.ipynb` | Figure 6 (`fig:scoring_rubric`), Table 5 (`tab:kendaltauu`) | Score distributions, selected-company trajectories, yearly-vs-master Kendall $\tau_b$ |
| `Dimension_distributions.ipynb` | Section 5.1 & Appendix A | Extracted dimension-distribution cells from historical exploratory notebook |
| `run_alignment.ipynb` | Section 4.5, Table 6, Figure 7 | Official CDP Climate Change grade alignment and embedded violin plots |
| `Sector_level_analysis_mod.ipynb` | Figures 9, 11, 12 | Sector scores, percentiles, correlations, and original adjacent-year p-values |
| `Country_level_analysis_v2.ipynb` | Figures 10, 11, 13 | Country scores, percentiles, correlations, and original adjacent-year p-values |

Historical Colab notebooks retain original Google Drive / local-machine mount paths; inspect cells before executing and install [requirements-legacy.txt](../requirements-legacy.txt) in an isolated environment if needed.
