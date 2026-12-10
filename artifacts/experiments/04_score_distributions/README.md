# Scores, dimension distributions and trajectories

Paper content: annual score distributions and company examples (`fig:scoring_rubric`), dimension distributions (`fig:master_dimension_trends`), selected-company dimension trajectories (`fig:master_dimension_firm_trends`), and yearly/master agreement (`tab:kendaltauu`).

Inputs are the saved yearly/master score CSVs. Historical code is in `source/kendall_tau_test.ipynb` and `kendall_tau_test_mod.ipynb`. `source/Dimension_distributions.ipynb` isolates the paper-related dimension histograms from a mixed notebook.

Historical exports include `source/raw_figures/histogram_*.eps`, `score_distribution_over_time*.eps`, `masterrubric_score.eps`, `masterrubric_percentile.eps`, and `yearbyyearrubric_percentile.eps`. The supplied LaTeX combines some of these as `Fig4.eps`; no exact final composite writer was recovered.

`scripts/rebuild_tables.py` emits annual/dimension summaries, score-level proportions, observed selected-company trajectories, and both positional and exact-company Kendall checks. The numerical tables preserve zeros and missing company-years. The final dimension violin/heatmap artwork was not recovered, and the supplied LaTeX repeats the selected-company figure and label in its appendix.

[Paper artifact index](../../ARTIFACT_INDEX.md) · [Reproduction instructions](../../REPRODUCE.md) · [Audit](../../AUDIT.md)
