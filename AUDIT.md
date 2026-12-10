# Evidence and cleanup audit

## What the bundle establishes

Selected code and saved outputs are linked to the manuscript and reviewer comments. Every archive file has an include/exclude decision and source hash. Copied credential literals were removed without logging values; changes are listed in provenance/CHANGES.json. Existing notebook outputs were retained as evidence. The local source ZIP, Git history and remote repository were not rewritten.

## Unresolved scientific and provenance issues

- Response-letter figures_response/Fig1.eps and the exact character-length regression claiming R2=0.541 were not found. Adjusting length, omitting Disclosure & Transparency, and adjusted multilingual comparisons remain unverified promises.
- The letter says GPT-4o in summer 2025; recovered grading scripts specify gpt-4.1, including a contradictory 4-o comment. Exact deployed snapshot, input size/context handling, dates and generation traces are incomplete. grading_csv_whole.py expects absent company_answers_YEAR_copy.csv files.
- Table 5's historical calculation pairs rows positionally and truncates to the smaller file. A cleaned exact-name calculation is emitted alongside it. Seven hardcoded company trajectories are a separate calculation. Some selected company-years are absent from the score files.
- The official-grade notebook uses exact company strings and continuous master totals. The manuscript describes five bins but gives no thresholds. The notebook prints a pre-grade-filter company count, and its gamma label hardcodes 2018. Use the rebuilt count columns to distinguish denominators.
- Fig 8 and Fig A2 have duplicate captions. The response refers to Fig 11-12 while the supplied manuscript has Fig 11 and appendix A3/A4. No reliable final composite source was found for the dimension heatmap/trajectory panels.
- Adjacent-year p-values are exploratory and unadjusted. Sector A3B uses total-score test p-values with percentile-median direction; it is not a percentile significance test. GDP source/units, precise final term-map binding and some caption/axis fixes remain unresolved.
- Dimension zeros are retained. Changes in question eligibility are unverified; zero scores do not establish absence of real corporate action.
- Official-grade agreement is disclosure-based agreement. Synthetic examples, language-group associations, later embedding plots and ModernBERT paragraph benchmarks do not establish independent human construct validity or actual environmental outcomes.
- Post-2020 evaluation, held-out human validation, AI-rewriting sensitivity, future prediction and measured pipeline energy/carbon costs are not present.
- All raw Investor/Supplier XLSX entries are missing LFS objects. Derived answer/score CSVs, summary workbooks and official-grade workbooks are real data. ModernBERT checkpoints, row-level CTI JSONL, some embedding inputs and raw layer tensors are absent.
- Later workflow products and their generated review/annotation fixtures were excluded rather than treated as human validation evidence. No license grant was invented; the source snapshot has no root LICENSE.

## Validation scope

The validator checks copied/generated file hashes, Python syntax, notebook JSON structure, credential-pattern absence and local links in bundle-owned Markdown. The table rebuild reads the included CSV/XLSX inputs and records data-quality findings. These checks do not validate the paper's scientific claims or rerun APIs, training, missing-data pipelines or all historical notebooks.

## Recalculated results

All eleven Table 5 tau-b values and all eight Table 6 tau-b/gamma pairs reproduce the supplied values to four decimal places. In this snapshot, the exact-company join also gives the same Table 5 results as positional pairing, so the methodological risk does not change these recovered numbers.

For 2020, the official-grade merge contains 3,006 rows; 925 survive the notebook's missing-value / Not Available filtering, but only 913 have eligible letter grades. Thus the manuscript's 925 count is not the analytic letter-grade sample. The rebuilt CSV retains all three denominators.

Porton and DOMINGUES PAES EMPRESA DE SEGURANCA have no 2010 record under the selected exact names. Their trajectories retain missing values. All 11 saved master-score tables have totals equal to the sum of their five dimensions; no sum mismatch was found.

The statistics tests compare tied-rank calculations against independent pair enumeration on 100 seeded cases and check the recovered paper values. No inference or new model training is included in these checks.
