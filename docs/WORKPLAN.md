# Work plan: 4 members, 3 phases

Grading reminder (see [AUDIT.md](AUDIT.md)): Cora 30%, CiteSeer 25%, PubMed 25%, cross-dataset comparison 10%, notebook quality 10%. Within each dataset, the from-scratch GCN alone is worth 25%.

| Phase | Who | Runs | Ends when |
| --- | --- | --- | --- |
| 1. Shared foundation | **Triet** (lead) | Alone, first | The verification gate below passes and one reviewer signs it off |
| 2. Datasets | **Thuan** (Cora), **Duy** (CiteSeer), **Member 4** (PubMed) | All three in parallel | Each notebook and report section meets its done criteria |
| 3. Synthesis & submission | **Triet** with everyone reviewing | After phase 2 | Archive built and checked |

Phase 2 can't start until phase 1 is verified. All three notebooks import the same `Source/` code, so a bug found late in that code would have to be fixed and rerun three times.

## Phase 1: Triet builds `Source/` (week 1)

Write each module, then a reference run on Cora with a reduced budget (2 seeds, small grids) to show the whole pipeline works.

| Module | Provides | Spec |
| --- | --- | --- |
| `gcn.py` | `normalized_adjacency(edge_index, num_nodes)`: Â = D̃^-1/2 (A+I) D̃^-1/2 as a sparse COO tensor. `GCN(in_dim, hidden, out_dim, num_layers=2, dropout=0.5)`: from scratch, no `torch_geometric.nn`; exposes the first-layer output for t-SNE | 2.3, 2.5 |
| `models.py` | `GCNConv`, `GATConv`/`SAGEConv` models with the same constructor and `forward` signature as `GCN` | 2.4 |
| `train.py` | One training run (Adam, loss on the train mask only, early stopping / best epoch by validation accuracy, per-epoch history), and a 10-seed runner returning a per-seed table | 2.3–2.6 |
| `baseline.py` | `MLPClassifier` tuning on validation (hidden size, `alpha`), the 10-seed run, hidden representations `relu(X W₀ + b₀)` | 2.2, 2.6 |
| `tuning.py` | Resumable grid search: each finished (model, config, seed) row is appended to a CSV in `paths.results/<Dataset>/` and skipped on rerun. Selection by mean validation accuracy only | 2.4 |
| `experiments.py` | Depth sweep L ∈ {1,2,4,8,16} plus average pairwise cosine similarity (10,000 sampled pairs); k-per-class training-mask resampling outside val/test; fewer-labels sweep for MLP and GCN | 2.5 |
| `analysis.py` | Graph statistics (undirected edges, degrees, components, isolated nodes, edge homophily); standard plots (class distributions, log-degree histogram, 2-hop subgraph, training curves, t-SNE, confusion matrix); accuracy broken down by degree bucket and by neighbour-label agreement | 2.1, 2.6 |
| `tests/test_gcn.py` | The 4-node hand-computed Â check (also shown in each notebook) | 2.3 |

Also pin `requirements.txt` and fill [report/sections/method.tex](../report/sections/method.tex) (GCN implementation, sparse storage, 1.5 GB calculation, protocol).

### Verification gate (all must hold; reviewer: Thuan)

1. `pytest tests/` passes; the hand-computed 4-node Â matches the code.
2. Cora, 10 seeds, starting configuration (16 hidden units, dropout 0.5, lr 0.01, weight decay 5e-4, 200 epochs): our GCN reaches roughly **81 ± 1%** test accuracy (Kipf & Welling report 81.5%).
3. `GCNConv` with the same configuration is within 2 pp of our GCN, or the gap is explained.
4. The MLP baseline lands well below the GCN on Cora (expect about 55–60%).
5. Interrupting and rerunning a tuning grid skips finished rows.
6. A notebook using `Source/` runs top to bottom in a fresh environment with `get_paths(use_drive=False)` (the grader's situation).
7. No test-set value is read by any selection or early-stopping code (code review).

Once all seven hold, merge to `master` and post in the team chat that phase 2 can start.

## Phase 2: one dataset each, in parallel (week 2)

| Member | Notebook on Drive | Report section | Cross-checks |
| --- | --- | --- | --- |
| Thuan | `Cora.ipynb` | `report/sections/cora.tex` | Duy's notebook |
| Duy | `CiteSeer.ipynb` | `report/sections/citeseer.tex` | Member 4's notebook |
| Phu | `PubMed.ipynb` | `report/sections/pubmed.tex` | Thuan's notebook |

Each owner, on their dataset:

- Completes sections 2.1 to 2.6 of the notebook with the **full** budget (10 seeds, full grids), writing results to `results/<Dataset>/`.
- Writes the **Findings** markdown after each notebook section, then moves the numbers and insights into their report section. Plots stay in the notebook (spec 3.2).
- Logs their own GenAI use and key prompts in `report/sections/appendix.tex`.
- Only edits `Source/` through a pull request reviewed by Triet. A change there affects all three notebooks; tell the others to rerun.

Done criteria: the notebook runs top to bottom from a fresh runtime; `QUICK` is `False` and no TODO is left in the Findings; every number in the report section matches a cell output or a results CSV.

Member 4's PubMed runs are the slowest (19,717 nodes, GAT especially). Start the tuning grid first and let it resume across Colab sessions.

## Phase 3: synthesis and submission (week 3)

| Task | Owner |
| --- | --- |
| Cross-dataset comparison: GCN-over-MLP gain vs homophily ratio and labelled-node count | Triet (data from all three) |
| Abstract, introduction, conclusion, member and work-assignment tables with completion % | Triet |
| Proofread a section written by someone else | Everyone (rotation as in phase 2) |
| Final clean rerun of each notebook, pin versions, `make_submission.py` | Owners rerun; Triet packages |

## Rules for everyone

- One owner per notebook. Colab doesn't merge edits, so never edit another member's notebook; leave a Drive comment instead.
- `Source/` changes go through pull requests. Report sections are separate files, so parallel edits don't conflict.
- Test accuracy is computed once per final configuration, never inside tuning or early stopping.
- Use `workspace.SEEDS` everywhere. Don't change them after results exist.
