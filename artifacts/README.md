# CDP climate disclosure paper artifacts

This folder supports *Rubric-based framework for Responsible Sustainability Governance through LLM-Enabled Climate Disclosure Evaluation*. It contains the 2010–2020 business-strategy response data, yearly and master rubrics, saved scores, analysis code, and figure exports relevant to the supplied paper.

Start with [ARTIFACT_INDEX.md](ARTIFACT_INDEX.md) to locate the evidence for a paper figure or table. Six [experiment guides](experiments) describe the inputs, code, outputs, and limitations.

## Use

From this folder, with Python 3.12+:

```powershell
python -m pip install -r requirements.txt
python scripts/validate_bundle.py
python scripts/rebuild_tables.py
python -B scripts/test_tables.py
```

The table rebuild uses included score CSVs and official-grade XLSX files without model calls. Read [REPRODUCE.md](REPRODUCE.md) before running historical notebooks or grading scripts. [AUDIT.md](AUDIT.md) documents the limits of the recovered evidence.

## Contents

- [source](source): paper-related code, prompts, notebook outputs, derived data, and historical figure exports.
- [experiments](experiments): corpus and terms; rubric-free controls; rubric scoring; score distributions; official-grade agreement; sector and country comparisons.
- [results/rebuilt](results/rebuilt): independent recalculations with explicit matching and missing-value rules.
- [references/manuscript.txt](references/manuscript.txt): supplied manuscript text retained as reference evidence.
- [provenance](provenance): source selection decisions, file hashes, documented adaptations, and missing raw-data objects.

The scope follows the supplied paper. Separate follow-on embedding, open-model, agent-framework, benchmark, synthetic-response, and language experiments are excluded.

[PAPER_SCOPE.json](provenance/PAPER_SCOPE.json) records the removal decisions, file hashes, preserved dimension-plot extraction, and external recovery policy.

This is a curated local copy of the supplied CDP-project ZIP snapshot; its origin is recorded in [ORIGIN.json](provenance/ORIGIN.json). The original ZIP and remote repository were not changed. Preserved outputs are historical evidence, rather than proof that every proposed validation was completed.

Raw CDP Investor/Supplier XLSX entries were LFS pointers, not usable Excel files. [DATA_DEPENDENCIES.json](provenance/DATA_DEPENDENCIES.json) records those missing inputs. Exact production model snapshots and a complete inference record were not recovered.
