# /// script
# requires-python = ">=3.12"
# dependencies = ["langid==1.1.6", "matplotlib>=3.8", "numpy>=1.26", "openpyxl>=3.1", "pandas>=2.2", "scikit-learn>=1.6", "scipy>=1.12", "statsmodels>=0.14"]
# ///
"""Run the complete offline reproduction and sensitivity analysis pipeline."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
COMMANDS = [
    [sys.executable, str(ROOT / "scripts" / "rebuild_tables.py")],
    [sys.executable, str(ROOT / "scripts" / "generate_pvalues.py")],
    [sys.executable, str(ROOT / "scripts" / "generate_pvalues.py"), "--min-n", "5"],
    [sys.executable, str(ROOT / "scripts" / "analyze_language_2018.py")],
    [sys.executable, str(ROOT / "scripts" / "analyze_language_2017.py")],
    [sys.executable, str(ROOT / "scripts" / "analyze_length_sensitivity.py")],
    [sys.executable, str(ROOT / "scripts" / "compare_official_grade_predictors.py")],
    [sys.executable, str(ROOT / "scripts" / "plot_dimension_and_grades.py")],
    [sys.executable, str(ROOT / "pipeline_legacy" / "plot_rubric_free_baseline.py")],
]


def main() -> None:
    for cmd in COMMANDS:
        label = " ".join(Path(arg).name if i == 1 else arg for i, arg in enumerate(cmd[1:], 1))
        print(f"\n=== Running: {label} ===", flush=True)
        subprocess.run(cmd, cwd=ROOT, check=True)
    print("\nAll offline reproduction scripts completed successfully.")


if __name__ == "__main__":
    main()
