# Reproduction instructions

## Offline audit tables

Run the commands in [README.md](README.md) from this folder. `requirements.txt` contains pandas, NumPy, and openpyxl; it is an inferred minimal environment rather than a recovered production lockfile.

`scripts/rebuild_tables.py` writes annual score summaries, five-dimension summaries and counts, selected-company trajectories, yearly/master Kendall comparisons, and official-grade agreement into `results/rebuilt`. Zeros remain scores; absent selected company-years remain missing. Percentiles use average tied ranks divided by cohort size. These are independent checks, rather than reconstructed model inference or pixel-identical plots.

The Kendall table reports both the historical notebook's positional row pairing and an exact-company join. The official-grade check recreates exact-name matching, complete-row NA filtering, minus-grade collapse, and continuous `Total_Score` comparison. It reports raw merge, legacy-reported, and valid-letter sample counts separately. The 2020 counts are 3,006 / 925 / 913 respectively. The manuscript describes five bins but does not specify thresholds; the rebuild preserves the recovered continuous-score procedure.

| Saved column | Master-rubric dimension |
|---|---|
| `Strategic_Integration` | Strategic Integration & Influence |
| `Scenario_Analysis` | Scenario Analysis |
| `Governance_Policy` | Governance & Oversight |
| `Targets_Metrics_Price` | Targets, Metrics & Pricing |
| `Disclosure_Quality` | Disclosure & Transparency |

Run `python -B scripts/test_tables.py` after rebuilding to check tied-rank calculations against an independent reference and the paper's yearly/master and official-grade association values.

## Historical analysis and grading

Install `requirements-legacy.txt` in a separate environment. Open the notebook named in the relevant [experiment guide](experiments) with its working directory set to `source`. Inspect cells before execution: grading scripts and historical prompt-control notebooks can make paid API calls. Credential literals were removed; recovered explicit calls use `OPENAI_API_KEY`.

Historical notebooks retain Colab setup and author-machine paths. The trimmed legacy requirements omit unused historical `torch` imports; skip those imports when running the retained analysis. Skip Google Drive mount/setup cells, use `data/scored` for rubric CSVs and `data/Summary_Data_Extracted` for summary workbooks, and change `Country_level_analysis_v2.ipynb`'s `./Summary_Data_Extracted` prefix to `./data/Summary_Data_Extracted`. Existing figure exports remain available without rerunning.

`Dimension_distributions.ipynb` isolates paper-related dimension histograms from a mixed historical notebook. It uses the included master-score CSVs. The canonical numerical distributions and selected-company trajectories are also available from the offline table rebuild. Neither establishes that the exact final heatmap/trajectory artwork was recovered.

The saved Bloomberg rubric-free comparison can be replotted from `source`:

```powershell
python scoring_history/Figure3.py
```

This uses saved `model_results`, without fresh LLM draws. It writes `raw_figures/Figure3a.pdf` through `Figure3d.pdf`, corresponding to the manuscript's rubric-free comparison (`fig:scoring_naive`), despite the historical filenames.

The retained grading entry points are `grading_csv_whole.py` and `scoring_history/grading_each_company.py`, supported by annual rubric files and `prompts_2010_2020.txt`. Exact inference reproduction remains limited by conflicting model descriptions, incomplete production settings/context handling, and missing `company_answers_YEAR_copy.csv` inputs expected by the former script.

## Missing raw data

[DATA_DEPENDENCIES.json](provenance/DATA_DEPENDENCIES.json) records each absent LFS object's original filename, SHA-256, and expected length. In a separately obtained original Git checkout with suitable access, use `git lfs pull`, then restore the actual workbooks under `source/data/Investor` and `source/data/Supplier`. Verify object hashes before extraction.

Raw-data extraction requires those workbooks. `preprocess_data.py` also historically expects `SupplyChain` whereas the archive uses `Supplier`; adapt that path before rebuilding from raw data. The included answer CSVs, score CSVs, summary workbooks, and official-grade workbooks support the offline checks independently of those missing inputs.
