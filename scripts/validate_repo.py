# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Verify repository structure, file hashes, syntax, notebook schema, links, and secret absence.

Pass --update-manifest to regenerate provenance/ARTIFACT_MANIFEST.csv and
provenance/VALIDATION.json after intentional file updates.
"""

from __future__ import annotations

import argparse
import ast
import csv
from datetime import date
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "provenance" / "ARTIFACT_MANIFEST.csv"
VALIDATION_PATH = ROOT / "provenance" / "VALIDATION.json"
EXCLUDED_FROM_MANIFEST = {
    "provenance/ARTIFACT_MANIFEST.csv",
    "provenance/VALIDATION.json",
}
SECRET_RE = re.compile(
    r"(?<![A-Za-z0-9_-])(?:"
    r"sk-(?:proj-)?[A-Za-z0-9_-]{32,}|"
    r"hf_[A-Za-z0-9]{20,}|"
    r"gsk_[A-Za-z0-9]{20,}|"
    r"gh[pousr]_[A-Za-z0-9]{25,})"
)


def iter_repo_files() -> list[Path]:
    files = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if any(part in {".git", "__pycache__", ".venv", ".ipynb_checkpoints"} for part in rel.parts):
            continue
        files.append(p)
    return files


def write_manifest() -> int:
    rows = []
    for p in iter_repo_files():
        rel = p.relative_to(ROOT).as_posix()
        if rel in EXCLUDED_FROM_MANIFEST:
            continue
        data = p.read_bytes()
        rows.append(
            {
                "path": rel,
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST_PATH.open("w", encoding="utf-8", newline="\n") as fh:
        writer = csv.DictWriter(fh, fieldnames=["path", "bytes", "sha256"])
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def validate(write_validation_json: bool = False) -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    for forbidden in ("reviewer_artifacts", "artifacts"):
        if (ROOT / forbidden).exists():
            errors.append(f"Forbidden legacy staging folder exists: {forbidden}")

    if not MANIFEST_PATH.is_file():
        errors.append("Missing provenance/ARTIFACT_MANIFEST.csv (run with --update-manifest)")
        rows = []
    else:
        with MANIFEST_PATH.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))

    listed = {row["path"] for row in rows}
    actual = {p.relative_to(ROOT).as_posix() for p in iter_repo_files()}
    extra = sorted(actual - listed - EXCLUDED_FROM_MANIFEST)
    if extra:
        errors.append("Unlisted files: " + ", ".join(extra))

    checked_files = 0
    for row in rows:
        path = ROOT / row["path"]
        if not path.is_file():
            errors.append("Missing manifest file: " + row["path"])
            continue
        content = path.read_bytes()
        checked_files += 1
        if hashlib.sha256(content).hexdigest() != row["sha256"]:
            errors.append("SHA-256 mismatch: " + row["path"])

    # Verify ARTIFACT_INDEX.csv entry points & outputs
    index_path = ROOT / "ARTIFACT_INDEX.csv"
    paper_items = []
    if index_path.is_file():
        with index_path.open(encoding="utf-8", newline="") as fh:
            paper_items = list(csv.DictReader(fh))
        for item in paper_items:
            for col in ("entry_point", "primary_output"):
                rel = item[col]
                target = (ROOT / rel).resolve()
                if not target.is_relative_to(ROOT) or not target.exists():
                    errors.append(f"Missing or invalid ARTIFACT_INDEX {col}: {rel}")
    else:
        errors.append("Missing ARTIFACT_INDEX.csv")

    python_files = 0
    notebooks = 0
    markdown_files = 0

    for p in iter_repo_files():
        rel = p.relative_to(ROOT)
        rel_str = rel.as_posix()
        if p.suffix in {".py", ".ipynb", ".md", ".json", ".txt", ".tex", ".csv"}:
            text = p.read_text(encoding="utf-8-sig")
            if SECRET_RE.search(text):
                errors.append(f"Credential-like literal detected: {rel_str}")
        if p.suffix == ".py":
            python_files += 1
            try:
                ast.parse(p.read_text(encoding="utf-8-sig"))
            except SyntaxError as exc:
                errors.append(f"Python syntax error in {rel_str}:{exc.lineno}")
        elif p.suffix == ".ipynb":
            notebooks += 1
            try:
                nb = json.loads(p.read_text(encoding="utf-8-sig"))
                if nb.get("nbformat") != 4 or not isinstance(nb.get("cells"), list):
                    errors.append(f"Invalid notebook schema: {rel_str}")
            except json.JSONDecodeError as exc:
                errors.append(f"Invalid notebook JSON in {rel_str}: {exc}")
        elif p.suffix == ".md":
            markdown_files += 1
            md_text = p.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", md_text):
                if re.match(r"^(?:[a-zA-Z]+:|#)", link):
                    continue
                target_path = (p.parent / link.split("#")[0]).resolve()
                if not target_path.exists():
                    errors.append(f"Broken Markdown link in {rel_str} -> {link}")

    report = {
        "status": "passed" if not errors else "failed",
        "date_local": date.today().isoformat(),
        "manifest_files": checked_files,
        "python_files": python_files,
        "notebooks": notebooks,
        "markdown_files": markdown_files,
        "artifact_index_items": len(paper_items),
        "credential_scan": "passed" if not any("Credential" in e for e in errors) else "failed",
        "reviewer_artifacts_absent": not (ROOT / "reviewer_artifacts").exists(),
        "errors": errors,
        "warnings": warnings,
    }
    if write_validation_json:
        VALIDATION_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--update-manifest",
        action="store_true",
        help="Regenerate provenance/ARTIFACT_MANIFEST.csv and provenance/VALIDATION.json.",
    )
    args = parser.parse_args()
    if args.update_manifest:
        VALIDATION_PATH.parent.mkdir(parents=True, exist_ok=True)
        if not VALIDATION_PATH.exists():
            VALIDATION_PATH.write_text("{}\n", encoding="utf-8")
        count = write_manifest()
        print(f"Wrote {count} entries to {MANIFEST_PATH.relative_to(ROOT)}")
    report = validate(write_validation_json=args.update_manifest)
    raise SystemExit(1 if report["errors"] else 0)


if __name__ == "__main__":
    main()
