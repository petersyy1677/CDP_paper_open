# Reproduction Instructions

## 1. Environment Setup

Install the core offline dependencies with Python 3.12+:

```bash
python -m pip install -r requirements.txt
```

Alternatively, every script in `scripts/` embeds PEP 723 metadata and can be executed directly with `uv run --python 3.12 --script <script>`.

## 2. Reproducing All Offline Tables, Figures, and Sensitivity Checks

Run the entire offline pipeline in one command:

```bash
python scripts/run_all.py
```

Or run individual modules directly:

| Command | Purpose & Outputs |
|---|---|
| `python scripts/rebuild_tables.py` | Rebuilds `results/tables/annual_score_summary.csv` (both summary-workbook counts matching the response-letter table and scored counts matching Table 7), `dimension_summary.csv`, `dimension_distribution.csv`, `selected_company_trajectories.csv`, `kendall_yearly_vs_master.csv` (Table 5), `official_grade_agreement.csv` (Table 6 + 5-bin sensitivity), and `audit_summary.json`. |
| `python scripts/generate_pvalues.py` | Reproduces Appendix B & C signed p-value data (`results/tables/cdp_pvalues_data.csv`) and figures (`results/figures/generated/cdp_sector_pvalues.{eps,pdf,png}`, `cdp_country_pvalues.{eps,pdf,png}`). |
| `python scripts/generate_pvalues.py --min-n 5` | Produces small-sample-filtered sensitivity outputs (`cdp_pvalues_data_min_n5.csv`, `cdp_*_pvalues_min_n5.{eps,pdf,png}`) removing low-count comparisons such as Russia 2012 (`n = 1`). |
| `python scripts/analyze_length_sensitivity.py` | Evaluates response-length $R^2$, 4-dimension scores excluding `Disclosure_Quality`, pooled and within-year `log1p(char_len)` controls, external CDP-grade alignment without `Disclosure_Quality`, country/sector robustness with `min_n` flags, and length-controlled 2017/2018 Japanese-language regressions. Writes CSVs/JSON to `results/tables/` and `results/figures/generated/length_sensitivity_analysis.{pdf,png}`. |
| `python scripts/analyze_language_2018.py` | Reproduces the 2018 Japanese-background cohort (`n = 114`) score comparisons, Holm-adjusted Welch/Kruskal-Wallis tests, A-list representation, tables (`results/tables/cdp_2018_japanese_*.csv`), and figure (`results/figures/generated/cdp_2018_japanese_language_score_comparison.{png,svg}`). |
| `python scripts/analyze_language_2017.py` | Rebuilds the local 2010–2020 Japanese-script screen and 2017 Japanese-background cohort (`n = 103`), writes CSVs under `data/language/`, and regenerates `results/figures/generated/cdp_2017_japanese_language_score_comparison.{png,svg}`. |
| `python scripts/plot_dimension_and_grades.py` | Generates standalone reproducible figures for Appendix A (`master_dimension_distributions.{pdf,png}`) and Figure 7 (`official_grade_violin_2020.{pdf,png}`). |
| `python pipeline_legacy/plot_rubric_free_baseline.py` | Replotting of the saved Bloomberg rubric-free baseline panels (`results/figures/generated/rubric_free_Figure3{a..d}.pdf`) without calling any external LLM API. |

## 3. Running Verification and Repository Integrity Checks

```bash
python -B scripts/test_pipeline.py
python -B scripts/validate_repo.py
```

`test_pipeline.py` checks:
- tied-rank Kendall $\tau_b$ and Goodman–Kruskal $\gamma$ against brute-force pair enumeration across 100 random seeded cases and constant edge cases;
- exact 4-decimal reproduction of all 11 Table 5 yearly-vs-master Kendall $\tau_b$ values and all 8 Table 6 official-grade $(\tau_b, \gamma)$ pairs;
- exact match of annual distinct firm counts against the response-letter table (375–3,302; total 20,709) and scored firm counts against Table 7 (228–3,302; total 20,446);
- zero mismatches between `Total_Score` and the sum of the five rubric dimensions across all 20,446 firm-years;
- consistency of Appendix B–C p-values, length/language sensitivity outputs, and flagging of Russia 2012 (`n = 1`).

`validate_repo.py` verifies SHA-256 checksums in `provenance/ARTIFACT_MANIFEST.csv`, Python syntax, Jupyter notebook JSON validity, local Markdown links, absence of hardcoded credentials/API keys, and absence of any `reviewer_artifacts` staging folder.

## 4. Saved Score Column Mapping

| CSV Column (`data/scored/company_scores_master_rubric_*.csv`) | Master Rubric Dimension (Table 4) |
|---|---|
| `Strategic_Integration` | 1. Strategic Integration & Influence (0–4) |
| `Scenario_Analysis` | 2. Scenario Analysis & Forward-Looking Planning (0–4) |
| `Governance_Policy` | 3. Governance, Policy & Oversight (0–4) |
| `Targets_Metrics_Price` | 4. Targets, Metrics & Internal Pricing (0–4) |
| `Disclosure_Quality` | 5. Disclosure Quality & Transparency (0–4) |
| `Total_Score` | Sum of all 5 dimensions (0–20) |

## 5. Historical Notebooks, API Scoring Scripts, and Raw CDP Workbooks

Historical scripts and Colab notebooks are preserved in [pipeline_legacy/](pipeline_legacy/README.md) with all hardcoded credentials removed.

- **Legacy dependencies:** Install `requirements-legacy.txt` in a separate environment if inspecting or re-executing historical notebooks. Inspect every cell before execution because legacy grading scripts call the OpenAI API using `OPENAI_API_KEY`.
- **LLM inference caveat:** Main corpus scoring (July 2025) was run via the ChatGPT GPT-4o CSV manipulation interface (see response letter), while archived API prototypes (`pipeline_legacy/grading_csv_whole.py`, `pipeline_legacy/grading_each_company.py`) specify `gpt-4.1`. Because GPT-4o has been deprecated and batch-invariant closed-model kernels are unavailable, exact live re-generation of the historical scores is not possible; all saved score outputs are preserved under `data/scored/`.
- **Raw proprietary workbooks:** Raw CDP Investor and Supply Chain Excel files are external proprietary inputs documented in [provenance/DATA_DEPENDENCIES.json](provenance/DATA_DEPENDENCIES.json). `pipeline_legacy/preprocess_data.py` documents the exact business-strategy question prefixes extracted per year (`9.1.` in 2010; `2.2` in 2011–2013; `CC2.2` in 2014–2017; `C3.1` in 2018–2019; `C3.1` and `C-FS3` in 2020).
