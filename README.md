# CS420 Project 2: Graph Neural Networks

Node classification on Cora, CiteSeer and PubMed with an MLP baseline, a GCN written from scratch, and PyTorch Geometric models. The assignment is [docs/AI 24TT - Project 2.pdf](docs/AI%2024TT%20-%20Project%202.pdf); its requirements, open questions and pitfalls are in [docs/AUDIT.md](docs/AUDIT.md).

The earlier fuzzy-logic seminar is archived in [legacy/](legacy/).

## Where things live

| What | Where | Why |
| --- | --- | --- |
| Shared code (see [Using `Source/`](#using-source-in-a-notebook)), `requirements.txt` | git: [Source/](Source/) | Reviewed, versioned, imported by all three notebooks |
| Notebooks `Cora.ipynb`, `CiteSeer.ipynb`, `PubMed.ipynb` | Google Drive: `notebooks/` | One copy everyone opens in Colab; outputs make them heavy for git |
| Datasets, tuning tables, figures, checkpoints | Google Drive: `data/`, `results/`, `figures/`, `checkpoints/` | Kept out of git; survive Colab disconnects |
| Reference notebook, complete code for 2.1 to 2.6 | git: [templates/dataset_template.ipynb](templates/dataset_template.ipynb) | Source for the three notebooks on Drive |
| Report (IEEE LaTeX, one section file per owner) | git: [report/](report/) | Built locally with `report/build.ps1` → `report/Report.pdf` |
| Who does what | [docs/WORKPLAN.md](docs/WORKPLAN.md) | Phase 1 Triet → phase 2 three members in parallel → phase 3 |
| Rules for AI agents (notebooks, report) | [AGENTS.md](AGENTS.md), [report/AGENTS.md](report/AGENTS.md) | Also loaded by Claude Code through `CLAUDE.md` |

Shared Drive folder, [CS420-Project2-GNN](https://drive.google.com/drive/folders/1utKS7mOvq-BPqBECPbdIPbG88qaBNlLH) (members need to be given access):

```
CS420-Project2-GNN/
├── notebooks/     Cora.ipynb  CiteSeer.ipynb  PubMed.ipynb
├── data/          Planetoid downloads (created automatically)
├── results/       CSV/JSON: tuning grids, per-seed accuracies
├── figures/
└── checkpoints/
```

## How the Drive hook works

Each notebook starts with two cells from the template:

1. **Bootstrap.** Only in Colab: installs `torch_geometric`, clones this public repo (or pulls the latest code when rerun), and puts `Source/` on the import path. Elsewhere it does nothing.
2. **Setup.** `paths = get_paths()` from [Source/workspace.py](Source/workspace.py) mounts Drive in Colab, or finds Google Drive for desktop locally, and returns `paths.data`, `paths.results` and the other folders. If no Drive is found, it falls back to `./data` and similar folders next to the notebook. The grader gets that fallback, so the submitted notebooks run without Drive.

To force a location, set the environment variable `P2_DRIVE_ROOT` to the folder's path.

## One-time setup, per team member

1. **Drive folder.** One person creates `CS420-Project2-GNN` in their My Drive and shares it with the team as Editor. Everyone else opens *Shared with me*, right-clicks the folder, and chooses **Organize → Add shortcut → My Drive**. Without the shortcut, Colab can't see the folder at `/content/drive/MyDrive/...`.
2. **Local development (for `Source/` work).** Create the virtual environment once, then run the tests:
   ```powershell
   python -m venv .venv
   .venv\Scripts\pip install -r Source/requirements.txt pytest
   .venv\Scripts\python -m pytest tests/
   ```
   Select `.venv` as the interpreter in VS Code. Cora and CiteSeer run in seconds on a CPU.
3. **Optional: Drive on your PC.** Install [Google Drive for desktop](https://www.google.com/drive/download/); the hook finds `G:\My Drive\CS420-Project2-GNN` (any drive letter) automatically. To run Jupyter locally on a notebook stored on Drive, set `P2_SOURCE_DIR` to this repo's `Source` folder.

## Working rules

- Edit notebooks only on Drive (open them with Colab). Don't make local copies that drift.
- Colab doesn't merge edits: two people saving the same notebook overwrites one person's changes. Give each notebook one owner at a time.
- Shared logic goes in `Source/*.py` through git, not copy-pasted between notebooks. After pushing a change, set `BRANCH` in the bootstrap cell, then rerun the notebook or restart the runtime to pull it.
- Write long-running outputs (tuning grids) to `paths.results` and skip configurations already present, so a Colab disconnect doesn't lose finished work.

## Running your dataset's notebook

The three notebooks are copies of one reference notebook. Only the `DATASET` line differs.

1. Open your notebook on Drive with Colab. If it is missing or outdated, open the [reference notebook in Colab](https://colab.research.google.com/github/anh10-1611/AI-Seminar/blob/master/templates/dataset_template.ipynb) (works once it is on `master`), choose **File → Save a copy in Drive**, name it after your dataset and move it to `notebooks/`.
2. In the setup cell, set `DATASET` to `"Cora"`, `"CiteSeer"` or `"PubMed"`.
3. Trial: set `QUICK = True` in the settings cell and run all. It takes minutes and writes to separate `quick_...` folders.
4. Real run: set `QUICK = False`, restart the session and run all. After a disconnect, run all again; finished runs are skipped.
5. Replace every _TODO_ in the Findings cells with your own bullets that answer the questions and quote the printed numbers.
6. Copy the numbers and insights to your section in `report/sections/`. `results/<DATASET>/comparison.csv` holds the model table.

Need something extra for your dataset? Add cells at the end of the matching section. If all three notebooks would need it, change the template and `Source/` through a pull request instead.

## Using `Source/` in a notebook

After the two setup cells, `data` is ready with normalised features. Every function that takes `log=` resumes after a disconnect.

```python
from models import ModelSpec, run_model, retrain, graph_for
from train import TrainConfig, ResultsLog, predict
from baseline import tune_mlp, run_mlp, fit_mlp, mlp_hidden
from tuning import tune_model
from experiments import depth_sweep, label_sweep, summarise
import analysis

out = paths.results / DATASET
analysis.graph_stats(data)                                                    # 2.1
mlp_rank, mlp_cfg = tune_mlp(data, log=ResultsLog(out / "mlp_tuning.csv"))    # 2.2
mlp = run_mlp(data, mlp_cfg, log=ResultsLog(out / "mlp_final.csv"))
gcn = run_model(ModelSpec("gcn"), data, log=ResultsLog(out / "final.csv"))    # 2.3, starting configuration
ranking, spec, cfg = tune_model("gat", data, log=ResultsLog(out / "tuning.csv"))            # 2.4
tuned = run_model(spec, data, cfg, log=ResultsLog(out / "final.csv"))         # test accuracy, once
depth = depth_sweep(data, ModelSpec("gcn"), TrainConfig(), log=ResultsLog(out / "depth.csv"))  # 2.5
analysis.plot_depth(summarise(depth, ["num_layers"]), DATASET)
best = retrain(ModelSpec("gcn"), data, TrainConfig(), gcn.best_seed())        # 2.6, best run by validation
```

[scripts/check_pipeline.py](scripts/check_pipeline.py) uses every function once and is a complete worked example. It downloads a dataset and checks the code against the spec, PyG, networkx and the published accuracies:

```powershell
.venv\Scripts\python scripts/check_pipeline.py --dataset Cora
```

## Building the report

```powershell
powershell -ExecutionPolicy Bypass -File report/build.ps1
```

In VS Code, choose the recipe **pdflatex -> bibtex -> pdflatex x2 (report/)** with `report/Report.tex` open. Needs MiKTeX (setup steps in [legacy/README.md](legacy/README.md)). The script prints how many `\todo`/`\tbd` placeholders remain.

## Submitting

Download the three executed notebooks from Drive (or use the Drive for desktop folder), build the report PDF, then:

```powershell
python scripts/make_submission.py --ids <StudentID1_StudentID2_StudentID3> --notebooks "<notebooks folder>" --report report/Report.pdf
```

The script assembles `dist/<ids>.zip` as `Source/{3 notebooks, *.py, requirements.txt}` plus `Report.pdf`, with no datasets. It warns about unexecuted notebook cells and about archives over 20 MB, which must be submitted as a Drive link instead.
