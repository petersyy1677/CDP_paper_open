# Sector and country comparisons

Paper content: sector and country score/percentile trends (`fig:sector_scores`, `fig:country_comparison`), correlations (`fig:correlaiton_full`), and exploratory adjacent-year comparisons (`fig:sector_comparison_pvalue`, `fig:country_comparison_pvalue`).

Inputs are `source/data/Summary_Data_Extracted` and master-score CSVs. Code is in `source/Sector_level_analysis_mod.ipynb` and `source/Country_level_analysis_v2.ipynb`. Historical outputs are `source/raw_figures/sector*.eps` and `country*.eps` for scores, percentiles, correlations, and p-values. Final assembled filenames used by the supplied LaTeX differ from these component exports.

Working paths need the adaptations in [REPRODUCE.md](../../REPRODUCE.md). Sector regex groups can overlap; changing respondent composition and zero-variance cases matter. The sector percentile-direction panel uses total-score test p-values. Comparisons are exploratory and unadjusted. The supplied LaTeX repeats the adjacent-year labels for main-text and appendix versions.

[Paper artifact index](../../ARTIFACT_INDEX.md) · [Audit](../../AUDIT.md)
