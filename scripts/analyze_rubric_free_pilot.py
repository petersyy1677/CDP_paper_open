# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Summarize archived rubric-free runs without exporting individual scores."""

import argparse
import ast
import csv
from pathlib import Path
from statistics import mean, median, stdev


ROOT = Path(__file__).resolve().parents[1]
YEARS = set(range(2010, 2021))
COMPANIES = (
    "ABM INDUSTRIES INC",
    "DANFOSS",
    "DOMINGUES PAES EMPRESA DE SEGURANCA",
)


def summarize(input_dir: Path, company: str) -> dict[str, str | int]:
    path = input_dir / f"year_list_llm_{company}_try.txt"
    runs = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        run = ast.literal_eval(line)
        if len(run) != len(YEARS) or {year for year, _ in run} != YEARS:
            raise ValueError(f"{path.name}, line {line_number}: expected one slot per year")
        if any(score is not None and not 0 <= score <= 1 for _, score in run):
            raise ValueError(f"{path.name}, line {line_number}: score outside the 0–1 scale")
        runs.append(run)

    orders = {tuple(year for year, _ in run) for run in runs}
    complete_runs = [dict(run) for run in runs if all(score is not None for _, score in run)]
    annual_scores = [[run[year] for run in complete_runs] for year in sorted(YEARS)]
    if len(complete_runs) >= 2:
        mean_sd = f"{mean(stdev(scores) for scores in annual_scores):.4f}"
        ranges = [max(scores) - min(scores) for scores in annual_scores]
        median_range = f"{median(ranges):.4f}"
        max_range = f"{max(ranges):.4f}"
    else:
        mean_sd = median_range = max_range = ""

    return {
        "company": company,
        "years_per_run": len(YEARS),
        "archived_runs": len(runs),
        "distinct_orders": len(orders),
        "complete_runs": len(complete_runs),
        "archived_score_slots": len(runs) * len(YEARS),
        "nonmissing_score_slots": sum(score is not None for run in runs for _, score in run),
        "analyzed_score_slots": len(complete_runs) * len(YEARS),
        "mean_within_year_sd": mean_sd,
        "median_within_year_range": median_range,
        "max_within_year_range": max_range,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path, help="Local CDP-project/archived_20250525/Data folder")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "results/tables/rubric_free_pilot_summary.csv",
        help="Path for the aggregate CSV",
    )
    args = parser.parse_args()
    rows = [summarize(args.input_dir, company) for company in COMPANIES]
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
