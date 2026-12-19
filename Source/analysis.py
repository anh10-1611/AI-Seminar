"""Graph statistics, error analysis and the notebooks' plots (spec 2.1, 2.3, 2.5, 2.6).

Tables come back as pandas objects; plot_* functions draw, optionally save, and call
plt.show(). Class c has the same colour in every plot. Where classes can overlap (t-SNE,
subgraph) the class number is printed as well, so colour is never the only cue.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import torch
from matplotlib.ticker import MaxNLocator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.manifold import TSNE
from sklearn.metrics import classification_report, confusion_matrix
from torch import Tensor

CLASS_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]
DARK_CLASSES = {5, 6}  # fills that need white text
MODEL_COLORS = {"mlp": "#f47230", "gcn": "#257de0"}
MODEL_LABELS = {"mlp": "MLP", "gcn": "GCN (ours)", "gcnconv": "GCNConv", "gat": "GAT", "sage": "GraphSAGE"}
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


# ---------------------------------------------------------------------------
# Graph statistics (spec 2.1)
# ---------------------------------------------------------------------------
def undirected_edges(data) -> Tensor:
    """2 x |E| tensor with each undirected edge once; self-loops and duplicates removed."""
    row, col = data.edge_index
    keep = row != col
    lo, hi = torch.minimum(row, col)[keep], torch.maximum(row, col)[keep]
    return torch.unique(torch.stack([lo, hi]), dim=1)


def degrees(data) -> Tensor:
    return torch.bincount(undirected_edges(data).reshape(-1), minlength=data.num_nodes)


def graph_stats(data) -> pd.Series:
    """Every number spec 2.1 asks for. Average degree is 2|E| / n."""
    edges, n = undirected_edges(data), data.num_nodes
    u, v = edges.numpy()
    _, component = connected_components(coo_matrix((np.ones(len(u)), (u, v)), shape=(n, n)), directed=False)
    sizes = np.bincount(component)
    return pd.Series({
        "Nodes": n,
        "Undirected edges": edges.size(1),
        "Features": data.num_features,
        "Classes": int(data.y.max()) + 1,
        "Average degree": 2 * edges.size(1) / n,
        "Connected components": len(sizes),
        "Largest component (nodes)": int(sizes.max()),
        "Isolated nodes": int((degrees(data) == 0).sum()),
        "Edge homophily ratio": (data.y[edges[0]] == data.y[edges[1]]).float().mean().item(),
    }, dtype=object)


def neighbour_agreement(data) -> Tensor:
    """Share of each node's neighbours that have its label; NaN for isolated nodes."""
    u, v = undirected_edges(data)
    same = (data.y[u] == data.y[v]).float()
    total = torch.zeros(data.num_nodes).index_add_(0, u, same).index_add_(0, v, same)
    return total / degrees(data)  # 0 / 0 = NaN


# ---------------------------------------------------------------------------
# Where the graph helps or hurts (spec 2.6). Predictions are for all nodes.
# ---------------------------------------------------------------------------
def _accuracy_table(data, predictions: dict[str, Tensor], groups: list[tuple[str, Tensor]]) -> pd.DataFrame:
    rows = []
    for name, members in groups:
        mask = members & data.test_mask
        if not mask.any():
            continue
        row = {"group": name, "test nodes": int(mask.sum())}
        for model, pred in predictions.items():
            row[MODEL_LABELS.get(model, model)] = 100 * (pred[mask] == data.y[mask]).float().mean().item()
        rows.append(row)
    table = pd.DataFrame(rows).set_index("group")
    if {"mlp", "gcn"} <= set(predictions):
        table["gain (pp)"] = table[MODEL_LABELS["gcn"]] - table[MODEL_LABELS["mlp"]]
    return table


def accuracy_by_degree(data, predictions: dict[str, Tensor]) -> pd.DataFrame:
    """Test accuracy (%) per degree bucket, e.g. predictions={"mlp": pred_mlp, "gcn": pred_gcn}."""
    d = degrees(data)
    buckets = [("0 (isolated)", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3-4", 3, 4), ("5-9", 5, 9), ("10+", 10, 10**9)]
    return _accuracy_table(data, predictions, [(name, (d >= lo) & (d <= hi)) for name, lo, hi in buckets])


def accuracy_by_agreement(data, predictions: dict[str, Tensor]) -> pd.DataFrame:
    """Test accuracy (%) by the share of neighbours that have the node's own label."""
    a = neighbour_agreement(data)
    return _accuracy_table(data, predictions, [
        ("isolated", a.isnan()), ("0 %", a == 0), ("1-50 %", (a > 0) & (a <= 0.5)),
        ("51-99 %", (a > 0.5) & (a < 1)), ("100 %", a == 1),
    ])


def accuracy_by_class(data, predictions: dict[str, Tensor]) -> pd.DataFrame:
    classes = range(int(data.y.max()) + 1)
    return _accuracy_table(data, predictions, [(f"class {c}", data.y == c) for c in classes])


def test_report(data, pred: Tensor) -> str:
    """sklearn classification_report on the test nodes."""
    m = data.test_mask
    return classification_report(data.y[m].numpy(), pred[m].numpy(), digits=3, zero_division=0)


test_report.__test__ = False  # a report about the test set, not a pytest test


# ---------------------------------------------------------------------------
# Plots
# ---------------------------------------------------------------------------
def _style(ax, title: str, xlabel: str = "", ylabel: str = "", grid: str | None = "y") -> None:
    ax.set_title(title, color=INK, fontsize=11)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.tick_params(colors=MUTED, length=0, which="both")
    for side in ax.spines:
        ax.spines[side].set_visible(False)
    if grid:
        ax.grid(axis=grid, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)


def _finish(fig, save: str | Path | None) -> None:
    fig.tight_layout()
    if save is not None:
        Path(save).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save, dpi=150, bbox_inches="tight")
    plt.show()
    plt.close(fig)


def plot_class_distribution(data, name: str, save=None) -> None:
    """Share of each class in the whole graph and in each split, with node counts on the bars."""
    c = int(data.y.max()) + 1
    splits = {"Whole graph": torch.ones_like(data.train_mask), "Training": data.train_mask,
              "Validation": data.val_mask, "Test": data.test_mask}
    fig, axes = plt.subplots(1, 4, figsize=(14, 3.2), sharey=True)
    for ax, (split, mask) in zip(axes, splits.items()):
        counts = torch.bincount(data.y[mask], minlength=c).numpy()
        bars = ax.bar(range(c), 100 * counts / counts.sum(), width=0.7, color=CLASS_COLORS[:c])
        ax.bar_label(bars, [f"{n:,}" for n in counts], fontsize=8, color=MUTED, padding=2)
        ax.set_xticks(range(c))
        ax.margins(y=0.12)  # room for the count labels below the title
        _style(ax, f"{split} ({counts.sum():,} nodes)", "Class", "Share of nodes (%)" if ax is axes[0] else "")
    fig.suptitle(f"{name}: class distribution (labels: node counts)", color=INK)
    _finish(fig, save)


def plot_degree_distribution(data, name: str, save=None) -> None:
    """Nodes per degree on log-log axes. A log axis has no 0, so the title states the isolated nodes."""
    count = torch.bincount(degrees(data)).numpy()
    k = np.nonzero(count)[0]
    k = k[k > 0]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(k, count[k], s=34, color=CLASS_COLORS[0], edgecolor="white", linewidth=0.8, zorder=3)
    ax.set_xscale("log")
    ax.set_yscale("log")
    hidden = f" ({count[0]} isolated nodes not shown)" if count[0] else ""
    _style(ax, f"{name}: degree distribution{hidden}",
           "Degree (log scale)", "Number of nodes (log scale)", grid="both")
    _finish(fig, save)


def two_hop_subgraph(data, node: int) -> nx.Graph:
    g = nx.Graph()
    g.add_nodes_from(range(data.num_nodes))
    g.add_edges_from(undirected_edges(data).t().tolist())
    return nx.ego_graph(g, node, radius=2)


def plot_two_hop(data, name: str, node: int | None = None, seed: int = 0, size=(15, 60), save=None) -> int:
    """2-hop neighbourhood of a node, coloured and numbered by label; returns the node.

    Without `node`, one is drawn at random among nodes whose neighbourhood has a readable size.
    """
    if node is None:
        for node in np.random.default_rng(seed).permutation(data.num_nodes).tolist():
            if size[0] <= len(two_hop_subgraph(data, node)) <= size[1]:
                break
        else:
            raise ValueError(f"no node has a 2-hop neighbourhood of {size[0]}-{size[1]} nodes")
    g = two_hop_subgraph(data, node)
    pos = nx.spring_layout(g, seed=seed, iterations=200)
    labels = {v: int(data.y[v]) for v in g}
    fig, ax = plt.subplots(figsize=(7, 5.5))
    nx.draw_networkx_edges(g, pos, ax=ax, edge_color="#bbbbbb", width=1)
    nx.draw_networkx_nodes(g, pos, ax=ax, node_size=[420 if v == node else 190 for v in g],
                           node_color=[CLASS_COLORS[labels[v]] for v in g],
                           edgecolors=[INK if v == node else "white" for v in g], linewidths=1.5)
    for color, dark_fill in ((INK, False), ("white", True)):
        part = {v: c for v, c in labels.items() if (c in DARK_CLASSES) == dark_fill}
        nx.draw_networkx_labels(g, pos, part, ax=ax, font_size=8, font_color=color)
    _style(ax, f"{name}: 2-hop neighbourhood of node {node} (outlined), numbers are classes", grid=None)
    _finish(fig, save)
    return node


def plot_history(history: pd.DataFrame, name: str, best_epoch: int | None = None, save=None) -> None:
    """Training loss, and training / validation accuracy, over the epochs of one run."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 3.8))
    left.plot(history["epoch"], history["train_loss"], color=CLASS_COLORS[0], linewidth=2)
    _style(left, f"{name}: training loss", "Epoch", "Cross-entropy")
    right.plot(history["epoch"], 100 * history["train_acc"], color=CLASS_COLORS[0], linewidth=2, label="Training")
    right.plot(history["epoch"], 100 * history["val_acc"], color=CLASS_COLORS[1], linewidth=2, label="Validation")
    if best_epoch is not None:
        right.axvline(best_epoch, color=MUTED, linewidth=1.5, linestyle=(0, (4, 3)), label=f"Best epoch ({best_epoch})")
    _style(right, f"{name}: accuracy", "Epoch", "Accuracy (%)")
    right.legend(frameon=False, labelcolor=INK)
    _finish(fig, save)


def plot_depth(summary: pd.DataFrame, name: str, save=None) -> None:
    """Experiment 1 from summarise(depth, ["num_layers"]): accuracy and similarity against L."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 3.8))
    L = summary["num_layers"].to_numpy()
    left.errorbar(L, summary["test_mean"], yerr=summary["test_std"], color=CLASS_COLORS[0], marker="o", markersize=7,
                  linewidth=2, capsize=3)
    _style(left, f"{name}: accuracy vs depth (mean ± std)", "Number of layers L", "Test accuracy (%)")
    right.plot(L, summary["cosine"], color=CLASS_COLORS[0], marker="o", markersize=7, linewidth=2)
    _style(right, f"{name}: over-smoothing", "Number of layers L", "Mean pairwise cosine similarity")
    for ax in (left, right):
        ax.set_xscale("log", base=2)
        ax.set_xticks(L, [str(v) for v in L])
    _finish(fig, save)


def plot_labels(summary: pd.DataFrame, name: str, save=None) -> None:
    """Experiment 2 from summarise(labels, ["model", "k"]): MLP and GCN on one chart."""
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for model, part in summary.groupby("model", sort=False):
        ax.errorbar(part["k"], part["test_mean"], yerr=part["test_std"], color=MODEL_COLORS.get(model, CLASS_COLORS[2]),
                    marker="o", markersize=7, linewidth=2, capsize=3, label=MODEL_LABELS.get(model, model))
    ax.set_xscale("log")
    ks = sorted(summary["k"].unique())
    ax.set_xticks(ks, [str(k) for k in ks])
    ax.minorticks_off()
    _style(ax, f"{name}: accuracy with fewer labels (mean ± std)", "Labelled nodes per class k (log scale)", "Test accuracy (%)")
    ax.legend(frameon=False, labelcolor=INK)
    _finish(fig, save)


def plot_confusion(data, predictions: dict[str, Tensor], name: str, save=None) -> None:
    """Test-set confusion matrices side by side: counts printed, shade = share of the true class."""
    m, c = data.test_mask, int(data.y.max()) + 1
    fig, axes = plt.subplots(1, len(predictions), figsize=(5.2 * len(predictions), 4.6), squeeze=False)
    for ax, (model, pred) in zip(axes[0], predictions.items()):
        counts = confusion_matrix(data.y[m].numpy(), pred[m].numpy(), labels=range(c))
        share = counts / counts.sum(axis=1, keepdims=True).clip(min=1)
        ax.imshow(share, cmap="Blues", vmin=0, vmax=1)
        for i in range(c):
            for j in range(c):
                ax.text(j, i, counts[i, j], ha="center", va="center", fontsize=9, color="white" if share[i, j] > 0.55 else INK)
        _style(ax, f"{name}: {MODEL_LABELS.get(model, model)}", "Predicted class", "True class", grid=None)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    _finish(fig, save)


def plot_tsne(representations: dict[str, np.ndarray], y: Tensor, name: str, max_nodes: int = 3000, seed: int = 0, save=None) -> None:
    """t-SNE of several representations of the same nodes, coloured by true label.

    Graphs larger than `max_nodes` are subsampled (the same nodes in every panel) and the
    title says so. A class number marks the median position of each class.
    """
    y = y.numpy()
    idx = np.sort(np.random.default_rng(seed).permutation(len(y))[:max_nodes])
    sampled = f", random {len(idx):,} of {len(y):,} nodes" if len(idx) < len(y) else ""
    fig, axes = plt.subplots(1, len(representations), figsize=(6 * len(representations), 5.2), squeeze=False)
    for ax, (title, h) in zip(axes[0], representations.items()):
        xy = TSNE(n_components=2, random_state=seed, init="pca", perplexity=min(30, len(idx) // 4)).fit_transform(np.asarray(h)[idx])
        for c in range(int(y.max()) + 1):
            part = xy[y[idx] == c]
            ax.scatter(*part.T, s=9, color=CLASS_COLORS[c], alpha=0.75, linewidth=0, label=f"Class {c}")
            if len(part):
                ax.text(*np.median(part, axis=0), str(c), fontsize=12, weight="bold", color=INK, ha="center", va="center",
                        bbox=dict(boxstyle="circle,pad=0.25", facecolor="white", edgecolor=INK, linewidth=0.8))
        _style(ax, f"{name}: {title}{sampled}", "t-SNE 1", "t-SNE 2", grid=None)
        ax.set_xticks([])
        ax.set_yticks([])
    axes[0, -1].legend(frameon=False, markerscale=2.5, loc="center left", bbox_to_anchor=(1, 0.5), labelcolor=INK)
    _finish(fig, save)
