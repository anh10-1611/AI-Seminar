"""Assemble the submission archive in the layout the assignment asks for (Section 3.3).

    python scripts/make_submission.py --ids 24125047_24125098_24125105 \
        --notebooks "<folder with Cora.ipynb, CiteSeer.ipynb, PubMed.ipynb>" \
        --report report/Report.pdf

Downloads the notebooks from Drive first (or point --notebooks at the Drive for desktop
folder). Datasets are never included. Warns about notebooks without outputs, trial (QUICK)
runs, unfinished Findings, the wrong DATASET, and archives over 20 MB (which must be shared through a Drive link instead).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ["Cora.ipynb", "CiteSeer.ipynb", "PubMed.ipynb"]
LIMIT_MB = 20


def unexecuted_cells(nb_path: Path) -> int:
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    return sum(
        1
        for c in nb["cells"]
        if c["cell_type"] == "code" and "".join(c["source"]).strip() and c.get("execution_count") is None
    )


def content_warnings(nb_path: Path) -> list[str]:
    """Problems that an executed notebook can still have."""
    cells = json.loads(nb_path.read_text(encoding="utf-8"))["cells"]
    code = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "code")
    text = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "markdown")
    found = []
    if re.search(r"^QUICK\s*=\s*True", code, re.M):
        found.append("QUICK = True: these are trial numbers, not valid results; rerun with QUICK = False")
    if not re.search(rf"^DATASET\s*=\s*[\"']{nb_path.stem}[\"']", code, re.M):
        found.append(f"DATASET is not set to {nb_path.stem}")
    if todos := text.count("TODO:"):
        found.append(f"{todos} Findings cell(s) still contain a TODO")
    if any(o["output_type"] == "error" for c in cells for o in c.get("outputs", [])):
        found.append("a cell ended with an error")
    return found


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True, help="StudentID1_StudentID2_...")
    ap.add_argument("--notebooks", required=True, type=Path)
    ap.add_argument("--report", required=True, type=Path)
    ap.add_argument("--out", type=Path, default=ROOT / "dist")
    args = ap.parse_args()

    stage = args.out / args.ids
    if stage.exists():
        shutil.rmtree(stage)
    source = stage / "Source"
    source.mkdir(parents=True)

    ok = True
    for name in NOTEBOOKS:
        nb = args.notebooks / name
        if not nb.is_file():
            print(f"MISSING  {nb}")
            ok = False
            continue
        missing = unexecuted_cells(nb)
        if missing:
            print(f"WARNING  {name}: {missing} code cell(s) have no outputs; the notebooks must be submitted executed")
        for problem in content_warnings(nb):
            print(f"WARNING  {name}: {problem}")
        shutil.copy2(nb, source / name)

    for f in sorted((ROOT / "Source").iterdir()):
        if f.suffix in {".py", ".txt"}:
            shutil.copy2(f, source / f.name)

    if not args.report.is_file():
        print(f"MISSING  {args.report}")
        ok = False
    else:
        shutil.copy2(args.report, stage / "Report.pdf")

    archive = args.out / f"{args.ids}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(stage.rglob("*")):
            if f.is_file():
                zf.write(f, f.relative_to(args.out))

    size_mb = archive.stat().st_size / 1e6
    print(f"Wrote {archive} ({size_mb:.1f} MB)")
    if size_mb > LIMIT_MB:
        print(f"WARNING  over {LIMIT_MB} MB: upload to Google Drive and submit the link")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
