"""Read-only bundle checks: integrity, links, source syntax and notebook structure."""
import argparse,ast,csv,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SECRET=re.compile(r"(?<![A-Za-z0-9_-])(?:sk-(?:proj-)?[A-Za-z0-9_-]{32,}|hf_[A-Za-z0-9]{20,}|gsk_[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{25,})")
def check():
    errors=[];warnings=[];files=0;notebooks=0;python=0
    rows=list(csv.DictReader((ROOT/"provenance/ARTIFACT_MANIFEST.csv").open(encoding="utf-8",newline="")))
    listed={row["path"] for row in rows}
    actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    extra=actual-listed-{"provenance/ARTIFACT_MANIFEST.csv","provenance/VALIDATION.json"}
    if extra:errors.append("Unlisted files: "+", ".join(sorted(extra)))
    for row in rows:
        path=ROOT/row["path"]
        if not path.is_file():errors.append("Missing: "+row["path"]);continue
        b=path.read_bytes();files+=1
        if hashlib.sha256(b).hexdigest()!=row["sha256"]:errors.append("Hash mismatch: "+row["path"])
    # The paper index and archive selection must agree with the current bundle.
    with (ROOT/"ARTIFACT_INDEX.csv").open(encoding="utf-8",newline="") as stream:
        paper_items=list(csv.DictReader(stream))
    for item in paper_items:
        for relative in [item["entry_point"],"experiments/"+item["experiment"]+"/README.md"]:
            target=(ROOT/relative).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                errors.append("Missing or unsafe paper entry: "+relative)
    changes=json.loads((ROOT/"provenance/CHANGES.json").read_text(encoding="utf-8"))
    adapted={item["destination"]:item for item in changes}
    included=0
    with (ROOT/"provenance/SOURCE_INVENTORY.csv").open(encoding="utf-8",newline="") as stream:
        for item in csv.DictReader(stream):
            if item["decision"]!="include":continue
            included+=1
            relative=item["destination"];target=(ROOT/relative).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                errors.append("Missing or unsafe included source: "+relative);continue
            expected=adapted.get(relative,{}).get("clean_sha256",item["sha256"])
            if hashlib.sha256(target.read_bytes()).hexdigest()!=expected:
                errors.append("Source provenance mismatch: "+relative)
    scope=json.loads((ROOT/"provenance/PAPER_SCOPE.json").read_text(encoding="utf-8"))
    for relative in scope["removal_targets"]:
        if (ROOT/relative).exists():errors.append("Off-paper target returned: "+relative)
    for p in ROOT.rglob("*"):
        if not p.is_file():continue
        if p.suffix in {".py",".ipynb",".md",".json",".txt",".tex",".csv"}:
            s=p.read_text(encoding="utf-8-sig")
            if SECRET.search(s):errors.append("Credential-like literal: "+str(p.relative_to(ROOT)))
        if p.suffix==".py":
            python+=1
            try:ast.parse(p.read_text(encoding="utf-8-sig"))
            except SyntaxError as e:errors.append(f"Syntax: {p.relative_to(ROOT)}:{e.lineno}")
        if p.suffix==".ipynb":
            notebooks+=1;nb=json.loads(p.read_text(encoding="utf-8-sig"))
            if nb.get("nbformat")!=4 or not isinstance(nb.get("cells"),list):errors.append("Notebook schema: "+str(p.relative_to(ROOT)))
        if p.suffix==".md" and "source" not in p.relative_to(ROOT).parts:
            for link in re.findall(r"\]\(([^)]+)\)",p.read_text(encoding="utf-8")):
                if re.match(r"[a-z]+:|#",link):continue
                if not (p.parent/link.split("#")[0]).exists():errors.append(f"Broken link: {p.relative_to(ROOT)} -> {link}")
    report={"manifest_files":files,"python_files":python,"notebooks":notebooks,
            "paper_items":len(paper_items),"included_archive_sources":included,
            "off_paper_files_removed":scope["removed_file_count"],"errors":errors,"warnings":warnings}
    print(json.dumps(report,indent=2))
    return report
if __name__=="__main__":
    raise SystemExit(bool(check()["errors"]))
