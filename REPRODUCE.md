# Reproduction instructions

## Offline audit tables

Run the README commands from this folder. requirements.txt contains only pandas, NumPy and openpyxl; it is an inferred minimal environment, not a recovered production lockfile.

The rebuild writes annual score summaries, five-dimension summaries and counts, selected-company trajectories, yearly/master Kendall comparisons, and official-grade agreement into results/rebuilt. Zeros remain scores; absent selected company-years remain missing. Percentiles explicitly use average ties divided by cohort size. These are independent checks, not reconstructed model inference or pixel-identical plots.

The Kendall table reports both the notebook's positional row pairing and a cleaned exact-company join. The official-grade check recreates the notebook's exact-name matching, complete-row NA filtering, minus-grade collapse and continuous Total_Score comparison. It reports raw merge, legacy-reported and valid-letter sample counts separately. The 2020 counts are 3,006 / 925 / 913 respectively. No unspecified five-bin score thresholds are invented.

Dimension aliases: Strategic_Integration = Strategic Integration & Influence; Scenario_Analysis = Scenario Analysis; Governance_Policy = Governance & Oversight; Targets_Metrics_Price = Targets, Metrics & Pricing; Disclosure_Quality = Disclosure & Transparency.

Run python -B scripts/test_tables.py after rebuilding to check tied-rank calculations against an independent reference and the recovered Table 5/6 values.

## Historical notebooks

Install requirements-legacy.txt in a separate environment. Open the notebook named in each experiment guide with its working directory set to source. Never run every notebook indiscriminately: some make paid API calls or train models. Credential literals were removed; explicit calls read OPENAI_API_KEY where recovered.

Notebooks are preserved as historical evidence and still contain Colab setup and author-machine paths. For local reruns, skip Google Drive mount/setup cells, use source/data/scored for rubric CSVs and source/data/Summary_Data_Extracted for summary workbooks, and change Country_level_analysis_v2's ./Summary_Data_Extracted prefix to ./data/Summary_Data_Extracted. Inspect each cell before execution. Existing figure exports remain available without rerunning.

The Figure 4 saved-data replot can run from source after installing legacy plotting dependencies:

    python scoring_history/Figure3.py

This uses saved model_results, not new model draws. It writes raw_figures/Figure3a-d.pdf.

## Missing raw data

[DATA_DEPENDENCIES.json](provenance/DATA_DEPENDENCIES.json) records each absent LFS object's original filename, SHA-256 and expected length. In a separately obtained original Git checkout with suitable access, use git lfs pull, then restore the real workbooks under source/data/Investor and source/data/Supplier. Verify object hashes; do not rename a pointer to make it appear to be Excel data.

No raw extractor can run before those files are restored. preprocess_data.py also historically expects SupplyChain whereas the archive uses Supplier; inspect/adapt that input path before a raw-data rebuild.

## Language supplements

From source, use uv run --script analyze_cdp_2017_japanese_language.py and uv run --script analyze_cdp_2018_japanese_language.py. Their embedded dependency metadata requires Python 3.12+. The 2017 script reconstructs a kana/langid cohort and exports statistical CSVs. The 2018 script uses supplied cohort labels and prints tests, regenerating its plots. Neither adjusts for response length. Broad annual language counts are transcribed legacy summaries, not newly validated labels.

## Model and related work

Use requirements-models.txt as a starting environment, then follow the selected original report. GPU/model/library versions and exact saved weights matter; this is not a production lockfile.

For the ModernBERT plot from included metrics only, run python figures/gen_modernbert_benchmark.py from source. Other CTI figures need missing scored JSONL. Restore raw workbooks before:

    python cheap_talk_reproduction.py extract --data data --year 2020 --sample-companies 100 --limit-per-sheet 0 --output cheap_talk_outputs/company_sample_2020_records.jsonl
    python extract_temporal_initiatives.py --data data --output cheap_talk_outputs/temporal_initiatives_full_2010_2020_records.jsonl

The copied cheap-talk default data directory now resolves to source/data. CDP inference also requires restored or retrained ModernBERT checkpoints. Follow MODERNBERT_PAPER_REPRODUCTION.md in source for training; no model training or remote inference was run during cleanup.

Embedding and dynamic analysis have saved latents and metrics but lack unified input embedding pickles, some raw tensor traces and original environment details. Their outputs remain inspectable. Do not unpickle artifacts or load model weights merely to browse them.
