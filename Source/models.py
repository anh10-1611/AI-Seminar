"""Model registry: our GCN plus the PyTorch Geometric models it is compared with (spec 2.4).

    spec = ModelSpec("gcnconv", hidden=16, dropout=0.5)
    runs = run_model(spec, data, TrainConfig(), log=ResultsLog(paths.results / "Cora" / "final.csv"))

Names: "gcn" (ours, from scratch), "gcnconv", "gat", "sage". All share one constructor,
one call signature model(x, graph) and one training protocol; only the layer changes.
run_model() picks the graph input and logs every hyperparameter, so a changed setting
can never reuse an old row.
"""
from __future__ import annotations

from dataclasses import dataclass

import torch.nn.functional as F
from torch import Tensor, nn
from torch_geometric.nn import GATConv, GCNConv, SAGEConv

from gcn import GCN, InputDropout, normalized_adjacency
from train import ResultsLog, RunResult, SeedRuns, TrainConfig, run_seeds, train_run
from workspace import SEEDS

GAT_HEADS = 8


class LibraryGNN(nn.Module):
    """Same shape as gcn.GCN with the propagation done by a library layer."""

    activation = staticmethod(F.relu)

    def __init__(self, in_dim: int, hidden_dim: int, out_dim: int, num_layers: int = 2, dropout: float = 0.5) -> None:
        super().__init__()
        if num_layers < 1:
            raise ValueError("num_layers must be >= 1")
        dims = [in_dim] + [hidden_dim] * (num_layers - 1) + [out_dim]
        self.dropout = dropout
        self.input_dropout = InputDropout(dropout)
        self.layers = nn.ModuleList(
            self.make_layer(dims[i], dims[i + 1], last=i == num_layers - 1) for i in range(num_layers)
        )

    def make_layer(self, in_dim: int, out_dim: int, last: bool) -> nn.Module:
        raise NotImplementedError

    def forward(self, x: Tensor, edge_index: Tensor) -> Tensor:
        return self.representations(x, edge_index)[-1]

    def representations(self, x: Tensor, edge_index: Tensor) -> list[Tensor]:
        """Output of every layer: hidden layers after the activation, then the final logits."""
        outputs, h = [], x
        for i, layer in enumerate(self.layers):
            h = self.input_dropout(h) if i == 0 else F.dropout(h, p=self.dropout, training=self.training)
            h = layer(h, edge_index)
            if i < len(self.layers) - 1:
                h = self.activation(h)
            outputs.append(h)
        return outputs

    param_groups = GCN.param_groups  # identical weight-decay rule for every model


class GCNConvNet(LibraryGNN):
    def make_layer(self, in_dim, out_dim, last):
        return GCNConv(in_dim, out_dim)


class SAGENet(LibraryGNN):
    """GraphSAGE with mean aggregation over all neighbours (no sampling: the graphs fit in memory)."""

    def make_layer(self, in_dim, out_dim, last):
        return SAGEConv(in_dim, out_dim)


class GATNet(LibraryGNN):
    """GAT with 8 attention heads; `hidden_dim` is the total width, split across the heads.

    As in Velickovic et al.: ELU activation, dropout on the attention weights too,
    and a single averaged head for the output layer.
    """

    activation = staticmethod(F.elu)

    def make_layer(self, in_dim, out_dim, last):
        if last:
            return GATConv(in_dim, out_dim, heads=1, concat=False, dropout=self.dropout)
        if out_dim % GAT_HEADS:
            raise ValueError(f"GAT hidden units must be divisible by {GAT_HEADS}")
        return GATConv(in_dim, out_dim // GAT_HEADS, heads=GAT_HEADS, dropout=self.dropout)


MODELS = {"gcn": GCN, "gcnconv": GCNConvNet, "gat": GATNet, "sage": SAGENet}


@dataclass(frozen=True)
class ModelSpec:
    model: str = "gcn"
    hidden: int = 16
    dropout: float = 0.5
    num_layers: int = 2

    def __post_init__(self) -> None:
        if self.model not in MODELS:
            raise ValueError(f"unknown model {self.model!r}; choose from {sorted(MODELS)}")

    def build(self, in_dim: int, out_dim: int) -> nn.Module:
        return MODELS[self.model](in_dim, self.hidden, out_dim, num_layers=self.num_layers, dropout=self.dropout)

    def tag(self) -> dict:
        return {"model": self.model, "hidden": self.hidden, "dropout": self.dropout, "num_layers": self.num_layers}


def graph_for(model: str, data) -> Tensor:
    """Second argument of model(x, graph): the sparse Â for our GCN, edge_index for library layers."""
    return normalized_adjacency(data.edge_index, data.num_nodes) if model == "gcn" else data.edge_index


def _factory(spec: ModelSpec, data):
    out_dim = int(data.y.max()) + 1
    return lambda: spec.build(data.num_features, out_dim)


def run_model(
    spec: ModelSpec, data, cfg: TrainConfig = TrainConfig(), seeds: list[int] = SEEDS,
    log: ResultsLog | None = None, tag: dict | None = None, **kwargs,
) -> SeedRuns:
    """train.run_seeds for a ModelSpec. `tag` adds columns (e.g. k); kwargs go to run_seeds."""
    return run_seeds(
        _factory(spec, data), data, graph_for(spec.model, data), cfg, seeds, log, {**spec.tag(), **(tag or {})}, **kwargs
    )


def retrain(spec: ModelSpec, data, cfg: TrainConfig, seed: int, **kwargs) -> RunResult:
    """Rebuild the trained model of one logged seed, e.g. retrain(spec, data, cfg, runs.best_seed())."""
    return train_run(_factory(spec, data), data, graph_for(spec.model, data), cfg, seed=seed, **kwargs)
