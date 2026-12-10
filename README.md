# CDP reviewer artifact bundle

Start with [ARTIFACT_INDEX.md](ARTIFACT_INDEX.md) for a paper figure/table, or [REVIEWER_INDEX.md](REVIEWER_INDEX.md) for a reviewer comment. Each experiment has an input, code, output and limitation guide.

This is a curated copy of the supplied CDP-project ZIP snapshot (commit recorded in [provenance](provenance/ORIGIN.json)). The original ZIP and remote repository were not changed. Preserved outputs are historical evidence; a filename or response-letter promise does not establish that an experiment was completed.

## Use

From this folder, with Python 3.12+:

    python -m pip install -r requirements.txt
    python scripts/validate_bundle.py
    python scripts/rebuild_tables.py
    python -B scripts/test_tables.py

The table rebuild uses included score CSVs and official-grade XLSX files, without model calls. Read [REPRODUCE.md](REPRODUCE.md) before running historical notebooks or model experiments. See [AUDIT.md](AUDIT.md) for unresolved claims and data gaps.

## Contents

- [experiments](experiments): nine focused guides.
- [source](source): selected code, notebook outputs, prompts, derived data and original figure exports.
- [results/rebuilt](results/rebuilt): independent recalculations with explicit matching and missing-value rules.
- [references](references): supplied response letter and manuscript, retained as source evidence.
- [provenance](provenance): per-file selection/exclusion reasons, hashes, missing raw-data objects and sanitation changes.

Meeting logs, duplicate old notebooks, process files, backup images, duplicate summary workbooks and the separate new agent product were omitted. Later embedding and cheap-talk work is retained under separate experiment guides because its relationship to the supplied paper is unproven.

Raw CDP Investor/Supplier XLSX entries were LFS pointers, not usable Excel files. They are recorded in DATA_DEPENDENCIES.json instead of being presented as data. No exact production model snapshot, original response-length plot, human validity set or complete inference record was recovered.
