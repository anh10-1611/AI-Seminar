"""End-to-end check of Source/ on a real dataset (the phase-1 verification gate).

    .venv\\Scripts\\python scripts/check_pipeline.py --dataset Cora

Downloads the dataset into ./data, runs every module, and compares the results with
independent references: the spec's Table 1, PyTorch Geometric, networkx and the accuracies
published by Kipf & Welling. Results and plots go to results/check_<dataset>/ and
figures/check_<dataset>/ (git-ignored). Exit code 0 means every check passed.

The headline accuracies use all 10 seeds. Tuning and the two experiments only use
--seeds runs (default 2) to prove that they work: their numbers are not for the report.
"""
from __future__ import annotations

import argparse
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Source"))

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore", message=".*non-interactive.*")
warnings.filterwarnings("ignore", category=FutureWarning)

import networkx as nx
import torch
from torch_geometric.nn.conv.gcn_conv import gcn_norm
from torch_geometric.utils import homophily

import analysis
from baseline import fit_mlp, mlp_hidden, run_mlp, tune_mlp
from experiments import DEPTHS, LABELS_PER_CLASS, depth_sweep, label_sweep, resample_train_mask, summarise
from gcn import normalized_adjacency, sanity_check
from models import ModelSpec, graph_for, retrain, run_model
from train import ResultsLog, TrainConfig, mean_std, predict
from tuning import tune_model
from workspace import SEEDS, get_paths, load_dataset

# nodes, features, classes, train, val, test: Table 1 of the spec
TABLE_1 = {"Cora": (2708, 1433, 7, 140, 500, 1000), "CiteSeer": (3327, 3703, 6, 120, 500, 1000),
           "PubMed": (19717, 500, 3, 60, 500, 1000)}
KIPF_WELLING = {"Cora": 81.5, "CiteSeer": 70.3, "PubMed": 79.0}

failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""), flush=True)
    if not ok:
        failures.append(name)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=sorted(TABLE_1), default="Cora")
    ap.add_argument("--seeds", type=int, default=2, help="seeds for tuning and experiments (headline runs always use 10)")
    args = ap.parse_args()
    name, few, start = args.dataset, SEEDS[: args.seeds], time.time()

    paths = get_paths(use_drive=False)
    out, figs = paths.results / f"check_{name}", paths.figures / f"check_{name}"

    print(f"\n1. Dataset ({name})")
    dataset = load_dataset(name, paths)
    data, raw = dataset[0], load_dataset(name, paths, normalize=False)[0]
    found = (data.num_nodes, data.num_features, dataset.num_classes, *(int(m.sum()) for m in (data.train_mask, data.val_mask, data.test_mask)))
    check("sizes match the spec's Table 1", found == TABLE_1[name], str(found))
    check("splits do not overlap", int((data.train_mask.int() + data.val_mask.int() + data.test_mask.int()).max()) == 1)
    sums = data.x.sum(1)
    check("feature rows are normalised to sum 1", bool(torch.allclose(sums[sums > 0], torch.ones(()), atol=1e-4)),
          f"{int((sums == 0).sum())} nodes have no features")
    check("normalising kept the sparsity pattern", torch.equal(raw.x != 0, data.x != 0))

    print("\n2. Graph statistics")
    stats = analysis.graph_stats(data)
    print(stats.to_string())
    g = nx.Graph(data.edge_index.t().tolist())
    g.remove_edges_from(list(nx.selfloop_edges(g)))
    g.add_nodes_from(range(data.num_nodes))
    check("edges, components, isolated nodes agree with networkx",
          (stats["Undirected edges"], stats["Connected components"], stats["Isolated nodes"], stats["Largest component (nodes)"])
          == (g.number_of_edges(), nx.number_connected_components(g), nx.number_of_isolates(g), max(map(len, nx.connected_components(g)))))
    pyg_h = homophily(data.edge_index, data.y, method="edge")
    check("homophily agrees with PyG", abs(stats["Edge homophily ratio"] - pyg_h) < 1e-3, f"{stats['Edge homophily ratio']:.4f} vs {pyg_h:.4f}")

    print("\n3. From-scratch GCN against GCNConv")
    check("4-node example matches the hand calculation", sanity_check()[2])
    a_hat = normalized_adjacency(data.edge_index, data.num_nodes)
    index, weight = gcn_norm(data.edge_index, num_nodes=data.num_nodes)
    reference = torch.sparse_coo_tensor(index, weight, a_hat.shape).coalesce()
    check("Â equals PyG's gcn_norm on the whole graph",
          torch.equal(a_hat.indices(), reference.indices()) and torch.allclose(a_hat.values(), reference.values(), atol=1e-6), f"nnz {a_hat._nnz():,}")
    ours = ModelSpec("gcn").build(data.num_features, dataset.num_classes).eval()
    library = ModelSpec("gcnconv").build(data.num_features, dataset.num_classes).eval()
    with torch.no_grad():
        for mine, theirs in zip(ours.layers, library.layers):
            theirs.lin.weight.copy_(mine.linear.weight)
        gap = (ours(data.x, a_hat) - library(data.x, data.edge_index)).abs().max().item()
    check("same weights give the same outputs", gap < 1e-5, f"largest difference {gap:.1e}")

    print("\n4. Accuracy with the spec's starting configuration, 10 seeds")
    cfg, log = TrainConfig(), ResultsLog(out / "final.csv")
    gcn = run_model(ModelSpec("gcn"), data, cfg, log=log)
    conv = run_model(ModelSpec("gcnconv"), data, cfg, log=log)
    gat = run_model(ModelSpec("gat", hidden=64), data, cfg, log=log)
    sage = run_model(ModelSpec("sage"), data, cfg, log=log)
    _, mlp_cfg = tune_mlp(data, [16, 64], [1e-4, 1e-2, 1e-1], few, ResultsLog(out / "mlp_tuning.csv"))
    mlp = run_mlp(data, mlp_cfg, log=ResultsLog(out / "mlp_final.csv"))
    for label, runs in [("MLP", mlp), ("GCN (ours)", gcn), ("GCNConv", conv), ("GAT", gat), ("GraphSAGE", sage)]:
        print(f"  {label:11s} test {runs.summary()}")
    means = {k: mean_std(r.table["test_acc"])[0] for k, r in {"mlp": mlp, "gcn": gcn, "conv": conv}.items()}
    check("our GCN is within 2 pp of Kipf & Welling", abs(means["gcn"] - KIPF_WELLING[name]) <= 2, f"{means['gcn']:.1f} vs {KIPF_WELLING[name]}")
    check("our GCN is within 2 pp of GCNConv", abs(means["gcn"] - means["conv"]) <= 2, f"{means['gcn'] - means['conv']:+.2f} pp")
    check("the graph helps: GCN beats the MLP", means["gcn"] > means["mlp"], f"{means['gcn'] - means['mlp']:+.1f} pp")

    print(f"\n5. Tuning (reduced grid, {len(few)} seeds)")
    grid = {"hidden": [16], "dropout": [0.5, 0.8], "lr": [0.01, 0.05], "weight_decay": [5e-4]}
    tuning_csv = out / "tuning.csv"
    ranking, spec, best_cfg = tune_model("gcn", data, grid, few, ResultsLog(tuning_csv), verbose=False)
    print(ranking.round({"val_mean": 2, "val_std": 2}).to_string(index=False))
    before, t = tuning_csv.read_bytes(), time.time()
    tune_model("gcn", data, grid, few, ResultsLog(tuning_csv), verbose=False)
    check("a finished grid is not retrained", tuning_csv.read_bytes() == before and time.time() - t < 5)
    check("the tuning log contains no test accuracy", b"test" not in before)

    print(f"\n6. Experiments ({len(few)} seeds)")
    depth = summarise(depth_sweep(data, ModelSpec("gcn"), cfg, DEPTHS, few, ResultsLog(out / "depth.csv")), ["num_layers"])
    print(depth.round(3).to_string(index=False))
    by_l = depth.set_index("num_layers")
    check("16 layers do worse than 2", by_l.loc[16, "test_mean"] < by_l.loc[2, "test_mean"])
    check("outputs are more alike at 16 layers than at 2", by_l.loc[16, "cosine"] > by_l.loc[2, "cosine"])
    held_out = data.val_mask | data.test_mask
    masks = [(k, resample_train_mask(data, k, s)) for k in LABELS_PER_CLASS for s in SEEDS]
    check("resampled training sets: k per class, none from val/test",
          all((torch.bincount(data.y[m]) == k).all() and not (m & held_out).any() for k, m in masks))
    labels = summarise(label_sweep(data, ModelSpec("gcn"), cfg, mlp_cfg, seeds=few, gnn_log=ResultsLog(out / "labels_gcn.csv"),
                                   mlp_log=ResultsLog(out / "labels_mlp.csv")), ["model", "k"])
    print(labels.round(2).to_string(index=False))
    acc = labels.set_index(["model", "k"])["test_mean"]
    check("more labels help both models (k=20 vs k=1)", all(acc[m, 20] > acc[m, 1] for m in ("mlp", "gcn")))

    print("\n7. Error analysis and plots")
    seed = gcn.best_seed()
    best = retrain(ModelSpec("gcn"), data, cfg, seed)
    logged = gcn.table.set_index("seed").loc[seed, "test_acc"]
    check("retraining the best seed reproduces its logged accuracy", abs(best.test_acc - logged) < 1e-6, f"seed {seed}")
    best_mlp = fit_mlp(data, mlp_cfg, mlp.best_seed())
    preds = {"mlp": torch.from_numpy(best_mlp.model.predict(data.x.numpy())), "gcn": predict(best.model, data, a_hat)[0]}
    for title, table in [("class", analysis.accuracy_by_class(data, preds)), ("degree", analysis.accuracy_by_degree(data, preds)),
                         ("neighbour-label agreement", analysis.accuracy_by_agreement(data, preds))]:
        print(f"\n  Test accuracy (%) by {title}\n{table.round(1).to_string()}")
        check(f"breakdown by {title} covers all test nodes", table["test nodes"].sum() == 1000)
    with torch.no_grad():
        first_layer = best.model.eval().representations(data.x, graph_for("gcn", data))[0].numpy()
    analysis.plot_class_distribution(data, name, save=figs / "classes.png")
    analysis.plot_degree_distribution(data, name, save=figs / "degrees.png")
    analysis.plot_two_hop(data, name, save=figs / "two_hop.png")
    analysis.plot_history(best.history, name, best.best_epoch, save=figs / "history.png")
    analysis.plot_depth(depth, name, save=figs / "depth.png")
    analysis.plot_labels(labels, name, save=figs / "labels.png")
    analysis.plot_confusion(data, preds, name, save=figs / "confusion.png")
    analysis.plot_tsne({"GCN first layer": first_layer, "MLP hidden layer": mlp_hidden(best_mlp.model, data.x)}, data.y, name, save=figs / "tsne.png")
    check("all 8 plots were written", len(list(figs.glob("*.png"))) == 8, str(figs))

    print(f"\n{'ALL CHECKS PASSED' if not failures else 'FAILED: ' + '; '.join(failures)}  ({(time.time() - start) / 60:.1f} min)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
