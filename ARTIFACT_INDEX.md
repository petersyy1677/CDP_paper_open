# Paper artifact index

Figure numbers follow the supplied manuscript; the response letter sometimes uses older numbers. Status refers to evidence in this snapshot. [CSV version](ARTIFACT_INDEX.csv).

| Paper item | Experiment and entry point | Evidence / limitation |
|---|---|---|
| F1: Conceptual governance diagram | [01_corpus_and_terms](experiments/01_corpus_and_terms/README.md); [entry](references/manuscript.txt) | Editorial figure; original editable artwork absent |
| F2: Country/sector participation and GDP normalization | [01_corpus_and_terms](experiments/01_corpus_and_terms/README.md); [entry](source/Figure_one.ipynb) | EPS exports present; GDP provenance and historical paths need review |
| F3: Country term frequencies, 2010/2020 | [01_corpus_and_terms](experiments/01_corpus_and_terms/README.md); [entry](source/scoring_history/cdp2010_business_strategy_syy_supply_chain.ipynb) | Word-map PDFs and historical code present; exact panel binding is a candidate |
| F4A-D: Bloomberg rubric-free models and prompt/temperature variations | [02_rubric_free_baseline](experiments/02_rubric_free_baseline/README.md); [entry](source/scoring_history/Figure3.py) | Exact saved-data writer for old Figure3a-d.pdf; renumbered F4 in manuscript |
| F5: Rubric/scoring workflow diagram | [03_rubrics_and_scoring](experiments/03_rubrics_and_scoring/README.md); [entry](references/manuscript.txt) | Editorial figure; original editable artwork absent |
| F6A: 2010 yearly-rubric score histogram | [04_score_distributions](experiments/04_score_distributions/README.md); [entry](source/kendall_tau_test_mod.ipynb) | Cell 30; raw_figures/histogram_2010.eps |
| F6B-C,F6F: Yearly/master percentiles and selected-company scores | [04_score_distributions](experiments/04_score_distributions/README.md); [entry](source/kendall_tau_test.ipynb) | Cells 10/14/16 export trajectory EPS files; inspect hardcoded historical vectors |
| F6D-E: Annual master-score counts and density | [04_score_distributions](experiments/04_score_distributions/README.md); [entry](source/kendall_tau_test_mod.ipynb) | Cells 38/41; score_distribution_over_time*.eps |
| F7,T6: Official CDP grade agreement | [05_grade_agreement](experiments/05_grade_agreement/README.md); [entry](source/data/alist/run_alignment.ipynb) | Exact-name matching; plots embedded; 2020: 925 legacy-reported, 913 valid letter grades |
| F8,A1,A2: Five dimension distributions and trajectories | [04_score_distributions](experiments/04_score_distributions/README.md); [entry](source/embedding/LogisticRegression.ipynb) | Per-year dimension histograms embedded; exact composite/heatmap writer absent; F8/A2 captions duplicate |
| F9A-B: Sector score and percentile trends | [06_sector_country](experiments/06_sector_country/README.md); [entry](source/Sector_level_analysis_mod.ipynb) | Cells 24/32; original sector EPS exports |
| F10A-B: Country score and percentile trends | [06_sector_country](experiments/06_sector_country/README.md); [entry](source/Country_level_analysis_v2.ipynb) | Cells 7/27; original country EPS exports |
| F11A-D: Across-year sector/country correlations | [06_sector_country](experiments/06_sector_country/README.md); [entry](source/Country_level_analysis_v2.ipynb) | Country cells 13/29; sector cells 26/34; EPS exports |
| A3A-B: Adjacent-year sector comparisons | [06_sector_country](experiments/06_sector_country/README.md); [entry](source/Sector_level_analysis_mod.ipynb) | Cells 25/33; both panels test total scores; B uses percentile-median direction |
| A4A-B: Adjacent-year country comparisons | [06_sector_country](experiments/06_sector_country/README.md); [entry](source/Country_level_analysis_v2.ipynb) | Cells 12/28; unadjusted exploratory p-values |
| T1,T2,T7: Decision contexts, methods and policy timeline | [01_corpus_and_terms](experiments/01_corpus_and_terms/README.md); [entry](references/manuscript.txt) | Editorial/context tables; no causal estimation |
| T3: 2010 yearly rubric | [03_rubrics_and_scoring](experiments/03_rubrics_and_scoring/README.md); [entry](source/data/scored/rubric_2010.txt) | Prompt/rubric text present |
| T4: Master rubric | [03_rubrics_and_scoring](experiments/03_rubrics_and_scoring/README.md); [entry](source/data/scored/rubric_all.txt) | Master text present; alias mapping in REPRODUCE.md |
| T5: Yearly-vs-master Kendall tau-b | [04_score_distributions](experiments/04_score_distributions/README.md); [entry](source/kendall_tau_test.ipynb) | All-record positional comparison in cell 31; canonical check also matches names |
| RESPONSE-Fig1: Character length versus total score, claimed R2=0.541 | [07_length_and_language](experiments/07_length_and_language/README.md); [entry](references/response_letter.tex) | figures_response/Fig1.eps and its exact producer absent |
| LANGUAGE-2017: Japanese/English/mixed score comparison | [07_length_and_language](experiments/07_length_and_language/README.md); [entry](source/CDP_2017_JAPANESE_LANGUAGE_SCORES.md) | Heuristic rebuilt cohort; unadjusted; saved CSV/PNG/SVG |
| LANGUAGE-2018: Japanese/English/mixed score comparison | [07_length_and_language](experiments/07_length_and_language/README.md); [entry](source/CDP_2018_JAPANESE_LANGUAGE_SCORES.md) | Supplied cohort; unadjusted; original labels not reconstructible |
| EMBEDDING: Embedding reduction, regressors and layer traces | [08_embedding_and_dynamic](experiments/08_embedding_and_dynamic/README.md); [entry](source/embedding_experiments) | Related exploratory results; no supplied-paper panel attribution established |
| BENCHMARK: ClimateBERT/ModernBERT and CDP cheap-talk adaptation | [09_climatebert_benchmark](experiments/09_climatebert_benchmark/README.md); [entry](source/MODERNBERT_PAPER_REPRODUCTION.md) | Related later study; not validity evidence for main rubric |

The exact Figure 8/A2 composite and response-letter Fig1 source were not found. Embedded notebook plots can be inspected, but are not substituted for missing final artwork. Figures 1 and 5 and Tables 1, 2 and 7 are conceptual/editorial rather than numerical experiments.

Original exports are in [raw_figures](source/raw_figures) and [figures](source/figures). The raw Figure3a-d files correspond to manuscript Figure 4A-D. Word maps have no provable one-to-one final layout binding. Later ModernBERT figures named figure1/2/3 refer to the Bingler adaptation, not this manuscript's Figures 1/2/3.
