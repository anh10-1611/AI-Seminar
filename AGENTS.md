# Agent instructions: CS420 Project 2 (Graph Neural Networks)

Read before working here: [README.md](README.md) (layout, Drive hook), [docs/AUDIT.md](docs/AUDIT.md) (requirements, decisions, pitfalls), [docs/WORKPLAN.md](docs/WORKPLAN.md) (who owns what). Report-writing rules are in [report/AGENTS.md](report/AGENTS.md). `legacy/` is a finished seminar: don't edit it.

## Hard rules from the specification

Breaking any of these costs marks, however good the code is.

- `Source/gcn.py` must not import `torch_geometric.nn` or any other GNN library. Plain tensors, `nn.Parameter`, `nn.Linear`, autograd and `torch.optim` only. Â is built from `data.edge_index` and stored sparse.
- Never modify the public masks, except in Experiment 2, which resamples the training mask only.
- The test set is never used for any decision: not in tuning, early stopping, model or run selection. Select by validation; compute test accuracy once per final configuration. "Best run" means best **validation** accuracy.
- Every reported accuracy is mean ± std over `workspace.SEEDS` (10 seeds). Never change the seeds.
- Apply the same feature preprocessing (`NormalizeFeatures()`) to every model, the MLP included.
- Plots go in the notebooks; numbers and insights go in the report.
- Never commit datasets, results, checkpoints or notebooks. They live on Google Drive; `.gitignore` enforces this.

## Code in `Source/`

- Notebooks import from here; put shared logic here, never copy-paste it between notebooks.
- Keep modules flat. `Source/` is shipped as-is next to the notebooks, so `from gcn import GCN` must work with no package install.
- Must run on CPU. Keep memory in check on PubMed: no dense n × n matrices.
- Long loops (tuning, experiments) write each finished row to `paths.results/<Dataset>/*.csv` and skip rows already there, so a Colab disconnect loses nothing.
- Seed with `workspace.set_seed(seed)` at the start of every run.
- Tests live in `tests/`; run `pytest tests/` before opening a pull request.

## Writing and editing notebooks

Adapted from OpenAI's `jupyter-notebook` skill (Apache-2.0, [openai/skills](https://github.com/openai/skills/tree/main/skills/.curated/jupyter-notebook)), plus this project's rules.

**Structure.**
- Start from [templates/dataset_template.ipynb](templates/dataset_template.ipynb). It is the reference notebook with all code for 2.1 to 2.6: per dataset, change only `DATASET`. Fixes that concern every dataset go in the template, not in one copy.
- The Findings are the owner's own analysis. An agent may check them against the outputs, but leaves the writing to the owner unless asked.
- Follow the spec's order: 2.1 to 2.6, one `##` heading each, matching the template.
- Each section has three parts:
  - a short markdown cell saying what the step does and what to look for;
  - small code cells, one step per cell;
  - a **Findings** markdown cell with 2–5 bullets quoting the numbers printed above it.
- Keep configuration (grids, epochs, k values, L values) in one cell per section, not scattered through the code.
- Notebooks orchestrate; `Source/` computes. A code cell longer than ~25 lines is a sign the logic belongs in a module.

**Outputs.**
- Keep outputs small and readable: summary tables (`pandas` DataFrames, rounded to 2 decimals for %), not raw tensors. No per-epoch printing; log every 20–50 epochs at most, or plot the curve.
- Every plot needs:
  - a title naming the dataset;
  - labelled axes with units;
  - a legend when there are several series;
  - a log scale where the spec asks for one (degree distribution).
- Use one consistent colour per class across all plots in a notebook. Call `plt.show()`; don't leave figure objects as cell outputs.
- Save figures the report or another notebook will reuse to `paths.figures`.
- Accuracies print as mean ± std with the seed count, e.g. `81.4 ± 0.6 % (10 seeds)`.

**Reproducibility.**
- The notebook must run top to bottom in a fresh runtime with no hidden state. Before calling one done:
  - restart and run all;
  - then also run once with `get_paths(use_drive=False)`, which is what the grader gets.
- Submit with outputs. A cell with no output in the final notebook is a defect.
- No secrets, tokens or personal data in cells or outputs. The repo and the submitted notebooks are public.
- No absolute or personal paths. Every path comes from `paths`.

**Editing notebook files as an agent.**
- Notebooks live on Google Drive, not in this repo. Work on a downloaded copy, say so, and tell the owner to upload it back. Never overwrite a notebook a teammate may have open in Colab.
- Edit with a notebook-aware tool (e.g. NotebookEdit), not raw JSON. If JSON must be edited:
  - preserve `nbformat` and `nbformat_minor`;
  - keep cell order;
  - give new code cells `"execution_count": null` and `"outputs": []`.
- Prefer targeted cell edits over rewriting the notebook. Don't reorder cells unless it fixes the top-to-bottom story.
- If you couldn't execute the notebook, say so and state exactly what remains to run.

**Final check before handing over a notebook.**
- Runs top to bottom.
- `QUICK = False`, and every Findings question is answered.
- Every number in a Findings cell appears in an output above it.
- No giant outputs.
- No TODOs left unless labelled and reported.

## Environment notes

- Windows with PowerShell. The Bash tool is Git Bash.
- `.venv` holds the ML packages (CPU PyTorch); run Python as `.venv\Scripts\python`. Full tuning grids can run in Colab.
- After changing `Source/`, run `pytest tests/` and `scripts/check_pipeline.py --dataset Cora`.
- LaTeX: MiKTeX with automatic package installation **off**. A package that isn't installed opens a dialog and hangs the build, so check that a package exists before adding it (see [report/AGENTS.md](report/AGENTS.md)).
- The GitHub repo is public. Colab clones it without credentials (see the bootstrap cell); never commit secrets or tokens.
