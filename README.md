# CDP climate disclosure paper artifacts

Research artifacts for **Rubric-based framework for Responsible Sustainability Governance through LLM-Enabled Climate Disclosure Evaluation**.

The [paper artifact bundle](reviewer_artifacts/README.md) contains the 2010–2020 CDP business-strategy response data, annual and master rubrics, saved scores, analysis code, and historical figure exports relevant to the paper.

- [Figure and table artifact index](reviewer_artifacts/ARTIFACT_INDEX.md)
- [Reproduction instructions](reviewer_artifacts/REPRODUCE.md)
- [Evidence and limitations](reviewer_artifacts/AUDIT.md)
- [Validation results](reviewer_artifacts/provenance/VALIDATION.json)

To run the offline integrity and table checks with Python 3.12+:

```sh
cd reviewer_artifacts
python -m pip install -r requirements.txt
python scripts/validate_bundle.py
python scripts/rebuild_tables.py
python -B scripts/test_tables.py
```

These checks use the included derived data without model calls. Raw-workbook extraction and exact historical inference have additional requirements documented in the reproduction guide.
