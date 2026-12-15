# Audit of the Project 2 specification

Source: [AI 24TT - Project 2.pdf](AI%2024TT%20-%20Project%202.pdf), 11 pages, read in full on 15 Dec 2026. This file records what the spec requires, where it is ambiguous (with the decision we propose to state in the report), and the traps that cost marks.

## 1. Deliverables

| Item | Requirement | Spec section |
| --- | --- | --- |
| `Cora.ipynb`, `CiteSeer.ipynb`, `PubMed.ipynb` | Same tasks on each dataset; **submitted with outputs**; run top to bottom without errors after installing `requirements.txt` | 2, 3.1 |
| `gcn.py` (optional) | Shared code may live in a `.py` module | 2 |
| `requirements.txt` | Every library the notebooks need | 3.1 |
| `Report.pdf` | Member info; work-assignment table with completion %; short GCN implementation description (how Â is built and stored); statistics and insights; references; appendix on GenAI use and key prompts. **All visualisations go in the notebooks; statistics and insights go in the report.** No figures cut by page breaks. | 3.2 |
| Archive | `StudentID1_StudentID2_....zip/.rar/.7z` containing `Source/` and `Report.pdf`; **no datasets**; over 20 MB means submit a Drive link; no edits after the deadline | 3.3 |

Environment: Python with PyTorch, PyTorch Geometric and scikit-learn. Must run on CPU or free Colab; no GPU needed.

## 2. Grading weights

| Overall | % | Per dataset (applies to each of the 3 datasets) | % |
| --- | --- | --- | --- |
| Cora | 30 | 2.1 Exploring the graph | 15 |
| CiteSeer | 25 | 2.2 MLP baseline | 10 |
| PubMed | 25 | 2.3 GCN from scratch | **25** |
| Cross-dataset comparison | 10 | 2.4 Library GNNs + tuning | 15 |
| Well-structured notebooks | 10 | 2.5 Exp 1 depth / Exp 2 labels | 10 / 5 |
| | | 2.6 Reports, confusion matrix, t-SNE / insights | 10 / 10 |

Cora carries the most weight, and the from-scratch GCN is the largest single item in every dataset. Insights count as much as the plots.

## 3. Requirement checklist

**Global.** Every reported accuracy is mean ± std over 10 runs with 10 fixed, reported seeds (`workspace.SEEDS`). Standard public split; never modify the masks (except in Experiment 2). Validation labels are used only for selection; test labels only for final evaluation.

**2.1 Exploring the graph.** Nodes, undirected edges, features, classes, average degree. Class distribution plots for whole / train / val / test. Log-scale degree distribution plus a comment. Number of connected components, size of the largest, number of isolated nodes, and how a GCN vs an MLP classifies an isolated node. 2-hop subgraph coloured by label. Edge homophily ratio plus its interpretation.

**2.2 MLP baseline.** `sklearn.neural_network.MLPClassifier` on training-node features only. Tune at least the hidden size and `alpha` on validation. Report the selected model's test accuracy.

**2.3 GCN from scratch.** Only tensors, `nn.Parameter`, `nn.Linear`, autograd and `torch.optim`; **no `torch_geometric.nn` or other GNN library.** Build Â from `data.edge_index` and store it sparse. Explain the ~1.5 GB dense PubMed figure. Loss on training nodes only. Validation-based early stopping or selection. Hand-computed 4-node sanity check of Â. Starting configuration: 16 hidden units, dropout 0.5, lr 0.01, weight decay 5e-4, Adam, 200 epochs. Plot train loss, train accuracy and validation accuracy for one run.

**2.4 Library models and tuning.** `GCNConv` with the same configuration as our GCN; explain the reason if test accuracy differs by more than 2 pp. At least one other architecture (GAT or GraphSAGE). For each model, tune hidden units, dropout, lr and weight decay on validation. Tuning table; choose the best mean validation accuracy; never use the test set to decide.

**2.5 Exp 1.** L ∈ {1, 2, 4, 8, 16}, all else fixed. Mean test accuracy and average pairwise cosine similarity of the output vectors (all pairs or 10,000 sampled pairs), both plotted against L. Explain using Figure 1 (growing receptive field, averaging).
**Exp 2.** k ∈ {1, 2, 5, 10, 20} labelled nodes per class, sampled from nodes outside val and test. Val and test unchanged. MLP and GCN on one chart. Say for which k the graph helps most, and why.

**2.6 Evaluation.** One table of mean ± std test accuracy: MLP, our GCN, GCNConv, the extra GNN. `classification_report` and `confusion_matrix` for the best run of the MLP and of our GCN. t-SNE of the first GCN layer output and of the MLP hidden layer, coloured by true label. Interpret: which classes and which nodes (low vs high degree, heterophilous neighbourhoods) the graph helps or hurts.

**Cross-dataset (report).** Relate GCN-over-MLP gain on each dataset to its homophily ratio and number of labelled nodes.

## 4. Ambiguities and proposed decisions

State each decision in the report so the grader sees it was deliberate.

| # | Issue | Proposed decision |
| --- | --- | --- |
| A1 | "Number of (undirected) edges": PyG's `edge_index` stores each edge in both directions. | Report `edge_index.size(1) / 2` and say so. Expected: Cora 5,278, CiteSeer 4,552, PubMed 44,324 (our check, not from the spec; verify in the notebook). The original Cora paper's 5,429 counts duplicates. |
| A2 | Feature normalisation isn't specified. Kipf & Welling row-normalise features, and PyG's examples use `NormalizeFeatures()`. | Use `NormalizeFeatures()` for **every** model, including the MLP, so comparisons are fair. |
| A3 | `MLPClassifier(early_stopping=True)` carves its own validation set out of the 140/120/60 training nodes. | Keep `early_stopping=False`; select by our validation mask. For the "10 runs", vary `random_state` over `SEEDS`. |
| A4 | "Best run" for the classification report and confusion matrix. | Choose the run with the highest **validation** accuracy, not test, to avoid leakage. |
| A5 | Exp 1, L = 1: a one-layer GCN is `softmax(ÂXW)` and has no hidden layer. | Allowed; note that hidden units don't apply. For L ≥ 2, keep hidden = 16 and the other settings fixed. |
| A6 | Exp 1, "output vectors": logits, softmax probabilities, or last hidden layer? | Use the final-layer output (logits) as primary. Optionally also show the last hidden layer. State which one. |
| A7 | Exp 2: is k = 20 the public split? | No. Resample for every k, including 20, with the sampling seeded per run. Use the MLP and GCN hyperparameters already selected (no retuning per k), and say so. |
| A8 | Exp 2 for classes with too few eligible nodes. | Not expected to happen for these datasets, but assert it in code. |
| A9 | The t-SNE MLP "hidden representations": `MLPClassifier` doesn't expose them. | Compute `relu(X @ coefs_[0] + intercepts_[0])` by hand. |
| A10 | The 1.5 GB dense Â claim. | It holds for float32: 19,717² × 4 B = 1.555 × 10⁹ B ≈ 1.55 GB (1.45 GiB). float64 would double it. Compare with the sparse cost: (nnz = 2·E + N) × (2 int64 indices + 1 float32). |

## 5. Pitfalls that cost marks

- **GCNConv vs our GCN gap over 2 pp.** Usual causes: weight initialisation (`nn.Linear` uses Kaiming-uniform; `GCNConv` uses Glorot), bias placement, dropout on the input features, weight decay applied to both layers versus only the first (Kipf & Welling apply it to the first layer only), or self-loops / normalisation differences. Match these deliberately before comparing.
- **Test leakage.** Don't print or look at test accuracy inside tuning loops or early-stopping logic. Select on validation, evaluate test once.
- **Submission notebooks must run without Drive or Colab.** The bootstrap cell is guarded for this, and `workspace.get_paths()` falls back to `./data`. Before submitting, test one clean run locally (or in a fresh Colab without Drive) with `get_paths(use_drive=False)`.
- **Visualisations belong in the notebooks, numbers and insights in the report.** Both are graded separately.
- **Compute budget.** A full grid of 3 values × 4 hyperparameters is 81 configurations × 10 seeds × 3 models × 3 datasets. That is fine for GCN on Cora, slow for GAT on PubMed on CPU. Use a small grid (2–3 values per hyperparameter) or a fixed-size random search, and cache every finished configuration to `results/` on Drive so runs can resume.
- **Deep GCN (L = 8, 16).** It may train poorly. That is the expected finding; report it rather than "fixing" it with residual connections, which would change the experiment.
- **Isolated nodes (CiteSeer has some).** With self-loops, a GCN reduces to an MLP-like transform of the node's own features. That answers the 2.1 question.
- **Pin exact versions in `requirements.txt`** from the environment that produced the final outputs.
- **Report admin:** member IDs and names, a work table with completion %, references (including the PyG docs and any tutorials used), and the GenAI appendix with key prompts.
