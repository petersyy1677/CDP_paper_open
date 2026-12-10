# Paper evidence audit

## Scope and provenance

The retained analyses support the supplied paper's CDP business-strategy assessment from 2010 to 2020. The artifact index connects its figures and tables with recovered code, data, and exports. The supplied LaTeX uses duplicate labels for some main-text and appendix figures, so the index identifies content and labels rather than relying only on figure numbers.

Archive selection decisions and source hashes are recorded in `provenance/SOURCE_INVENTORY.csv`; the current file hashes are in `provenance/ARTIFACT_MANIFEST.csv`. Documented source adaptations are listed in `provenance/CHANGES.json`. Credential literals were removed without logging their values. The original source ZIP, Git history, and remote repository were not rewritten.

## Unresolved scientific and reproduction issues

- Recovered grading scripts specify `gpt-4.1`, with a contradictory 4-o comment. Exact deployed snapshots, inference dates, input-size/context handling, and generation traces are incomplete. `grading_csv_whole.py` expects absent `company_answers_YEAR_copy.csv` files.
- The yearly/master Kendall calculation historically pairs rows positionally and truncates to the smaller file. An exact-company calculation is emitted alongside it. Selected-company plots use hardcoded historical vectors in some notebooks, and some selected company-years are absent from the score files.
- The official-grade notebook uses exact company strings and continuous master totals. The manuscript describes five bins without thresholds. A printed company count precedes eligible-letter filtering, and a gamma label hardcodes 2018. The rebuilt tables preserve separate denominators.
- The supplied LaTeX repeats the selected-company dimension figure and its label in the main text and appendix; sector/country adjacent-year labels also repeat. No reliable exact final composite writer was recovered for the dimension heatmap/trajectory panels. The extracted dimension histogram notebook preserves related evidence, without substituting it for missing final artwork.
- Adjacent-year p-values are exploratory and unadjusted. The sector percentile-direction panel reuses total-score test p-values; it is not a percentile significance test. GDP provenance/units and the exact final term-map panel binding remain unresolved.
- Recorded dimension zeros are retained. Dimension-specific question eligibility was not established, so zeros do not establish that a firm lacked a practice or omitted it elsewhere in its submission.
- Agreement with official CDP grades compares disclosure-based assessments with different scopes. It does not independently verify implementation or environmental outcomes.
- Post-2020 evaluation, held-out human construct validation, AI-rewriting sensitivity, future prediction, and measured pipeline energy/carbon costs are not present.
- All raw Investor/Supplier XLSX entries are missing LFS objects. The included derived answer/score CSVs, summary workbooks, and official-grade workbooks are usable data.
- The source snapshot has no root LICENSE; no license grant was added.

## Validation scope

The validator checks current file hashes, Python syntax, notebook JSON structure, credential-pattern absence, and local links in bundle-owned Markdown. The table rebuild reads the included CSV/XLSX inputs and records data-quality findings. These checks do not validate all scientific claims or rerun remote inference, missing-data extraction, or every historical notebook.

## Recalculated results

All eleven yearly/master tau-b values and all eight annual official-grade tau-b/gamma pairs reproduce the paper's values to four decimal places. In this snapshot, the exact-company join gives the same yearly/master results as positional pairing.

For 2020, the official-grade merge contains 3,006 rows; 925 survive the historical missing-value / Not Available filtering, but only 913 have eligible letter grades. The manuscript's 925 count therefore differs from the analytic letter-grade sample. The rebuilt CSV retains all three denominators.

Porton and DOMINGUES PAES EMPRESA DE SEGURANCA have no 2010 record under the selected exact names. Their trajectories retain missing values. All 11 saved master-score tables have totals equal to the sum of their five dimensions.

The statistics checks compare tied-rank calculations against independent pair enumeration on 100 seeded cases and verify the recovered paper values. No new model inference is included.
