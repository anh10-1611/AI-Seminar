import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from make_submission import content_warnings
from workspace import get_paths

TEMPLATE = ROOT / "templates" / "dataset_template.ipynb"


def test_template_is_clean_and_ready_to_run_in_full():
    cells = json.loads(TEMPLATE.read_text(encoding="utf-8"))["cells"]
    code = ["".join(c["source"]) for c in cells if c["cell_type"] == "code"]
    assert all(not c["outputs"] and c["execution_count"] is None for c in cells if c["cell_type"] == "code")
    for source in code:
        compile(source, "cell", "exec")
        assert len(source.splitlines()) <= 25
    joined = "\n".join(code)
    assert "\nQUICK = False" in joined and joined.count('DATASET = "') == 1
    headings = "".join("".join(c["source"]) + "\n" for c in cells if c["cell_type"] == "markdown")
    assert all(f"## 2.{i} " in headings for i in range(1, 7))


def test_submission_warnings(tmp_path):
    text = TEMPLATE.read_text(encoding="utf-8")
    ready = tmp_path / "Cora.ipynb"
    ready.write_text(text.replace("TODO:", ""), encoding="utf-8")
    assert content_warnings(ready) == []
    bad = tmp_path / "PubMed.ipynb"
    bad.write_text(text.replace("QUICK = False", "QUICK = True"), encoding="utf-8")
    found = " ".join(content_warnings(bad))
    assert "QUICK" in found and "DATASET" in found and "TODO" in found


def test_local_workspace_does_not_print_the_path(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    get_paths(use_drive=False)
    assert str(tmp_path) not in capsys.readouterr().out
