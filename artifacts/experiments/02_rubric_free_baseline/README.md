# Rubric-free scoring and prompt controls

Paper content: the Bloomberg comparison across LLMs, prompt variants, and temperature settings (`fig:scoring_naive`).

Inputs are `source/data/archived/fig3_data.py`, `Bloomberg_other_model_score.txt`, and the saved arrays. The plot writer is `source/scoring_history/Figure3.py`; `Batch_test_for_compnaies_runs_bloom_syy.ipynb` contains historical prompt evidence.

Outputs are `source/raw_figures/Figure3a.pdf` through `Figure3d.pdf`. They are historical components of the rubric-free figure referenced as `Fig3_v2.eps` in the supplied LaTeX. Replotting uses saved means and standard deviations, without fresh LLM repetitions. Prompt order, seeds, and exact model snapshots remain incomplete.

[Paper artifact index](../../ARTIFACT_INDEX.md) · [Reproduction instructions](../../REPRODUCE.md) · [Audit](../../AUDIT.md)
