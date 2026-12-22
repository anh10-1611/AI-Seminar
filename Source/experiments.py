"""The two experiments of spec 2.5.

Experiment 1, depth and over-smoothing:
    depth = depth_sweep(data, spec, cfg, log=ResultsLog(paths.results / "Cora" / "depth.csv"))
Experiment 2, fewer labels:
    labels = label_sweep(data, spec, cfg, mlp_cfg, gnn_log=..., mlp_log=...)

Both return one row per (setting, seed); summarise() turns that into mean ± std per setting.
"""
from __future__ import annotations

from dataclasses import replace

import pandas as pd
import torch
import torch.nn.functional as F
from torch import Tensor

from baseline import MLPConfig, run_mlp
from models import ModelSpec, graph_for, run_model
from train import ResultsLog, TrainConfig, mean_std
from workspace import SEEDS

DEPTHS = [1, 2, 4, 8, 16]
LABELS_PER_CLASS = [1, 2, 5, 10, 20]
COSINE_PAIRS = 10_000


def average_cosine(z: Tensor, n_pairs: int = COSINE_PAIRS, seed: int = 0) -> float:
    """Mean cosine similarity over `n_pairs` random pairs of distinct rows of z.

    The same seed gives the same pairs, so depths are compared on identical pairs.
    """
    n, g = z.size(0), torch.Generator().manual_seed(seed)
    i = torch.randint(n, (n_pairs,), generator=g)
    j = (i + torch.randint(1, n, (n_pairs,), generator=g)) % n  # offset 1..n-1, so j != i
    return F.cosine_similarity(z[i], z[j], dim=1).mean().item()


def depth_sweep(
    data, spec: ModelSpec, cfg: TrainConfig, depths: list[int] = DEPTHS,
    seeds: list[int] = SEEDS, log: ResultsLog | None = None,
) -> pd.DataFrame:
    """Train `spec` at every depth with all other settings fixed; adds a `cosine` column.

    The similarity is measured on the output vectors (logits, before softmax) of all nodes.
    """
    graph = graph_for(spec.model, data)

    @torch.no_grad()
    def cosine(result) -> dict:
        return {"cosine": average_cosine(result.model.eval()(data.x, graph))}

    tables = [run_model(replace(spec, num_layers=L), data, cfg, seeds, log, extra=cosine).table for L in depths]
    return pd.concat(tables, ignore_index=True)


def resample_train_mask(data, k: int, seed: int) -> Tensor:
    """k random nodes per class, drawn only from nodes outside the validation and test sets.

    For one seed the sets are nested (the k=1 nodes are among the k=2 nodes, and so on), and
    the MLP and the GCN get the same nodes, so comparisons across k and models are paired.
    """
    g = torch.Generator().manual_seed(seed)
    eligible = ~(data.val_mask | data.test_mask)
    mask = torch.zeros(data.num_nodes, dtype=torch.bool)
    for c in range(int(data.y.max()) + 1):
        nodes = (eligible & (data.y == c)).nonzero().squeeze(1)
        if len(nodes) < k:
            raise ValueError(f"class {c} has only {len(nodes)} eligible nodes, need {k}")
        mask[nodes[torch.randperm(len(nodes), generator=g)[:k]]] = True
    return mask


def label_sweep(
    data, spec: ModelSpec, cfg: TrainConfig, mlp_cfg: MLPConfig, ks: list[int] = LABELS_PER_CLASS,
    seeds: list[int] = SEEDS, gnn_log: ResultsLog | None = None, mlp_log: ResultsLog | None = None,
) -> pd.DataFrame:
    """MLP and GNN test accuracy with k labels per class. Hyperparameters are not retuned per k."""
    tables = []
    for k in ks:
        def mask_fn(seed: int, k: int = k) -> Tensor:
            return resample_train_mask(data, k, seed)

        tables.append(run_mlp(data, mlp_cfg, seeds, mlp_log, tag={"k": k}, train_mask_fn=mask_fn).table)
        tables.append(run_model(spec, data, cfg, seeds, gnn_log, tag={"k": k}, train_mask_fn=mask_fn).table)
    columns = ["model", "k", "seed", "val_acc", "test_acc"]
    return pd.concat([t[columns] for t in tables], ignore_index=True)


def summarise(table: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Mean and std test accuracy in % per setting, plus mean cosine similarity when present."""
    grouped = table.groupby(by, sort=False)
    out = pd.DataFrame({
        "test_mean": grouped["test_acc"].agg(lambda v: mean_std(v)[0]),
        "test_std": grouped["test_acc"].agg(lambda v: mean_std(v)[1]),
    })
    if "cosine" in table:
        out["cosine"] = grouped["cosine"].mean()
    return out.reset_index()
