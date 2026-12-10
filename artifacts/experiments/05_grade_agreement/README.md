# Agreement with official CDP grades

Paper content: official-grade comparison (`tab:tau_gamma_2010_2020`) and the 2020 score-by-grade plot (`fig:violin-2020`).

Inputs are `source/data/alist/cdp_company_year_score_YEAR_climate_all.xlsx` and master-score CSVs. Historical code is in `source/data/alist/run_alignment.ipynb`, with embedded grade plots and printed tau-b/gamma values. Independent recalculations are in `results/rebuilt/official_grade_agreement.csv`.

Exact-name matching, minus-grade collapse, and denominator differences are documented in [REPRODUCE.md](../../REPRODUCE.md). The supplied code compares continuous master totals; no five-bin thresholds were recovered. For 2020 there are 925 historically reported rows but 913 eligible letter-grade rows. The final standalone `figures/2020_violin_plot.png` referenced by the LaTeX was not recovered. This is agreement between disclosure assessments, without independent verification of corporate outcomes.

[Paper artifact index](../../ARTIFACT_INDEX.md) · [Audit](../../AUDIT.md)
