"""Graph Convolutional Network implemented from scratch (Kipf & Welling, ICLR 2017).

Spec 2.3: only plain tensors, nn.Parameter, nn.Linear, autograd and torch.optim.
Nothing from torch_geometric.nn or any other GNN library is imported here.

    a_hat = normalized_adjacency(data.edge_index, data.num_nodes)   # sparse, built once
    model = GCN(dataset.num_features, 16, dataset.num_classes)        # 2 layers by default
    logits = model(data.x, a_hat)                                     # softmax is in the loss

Design choices, made to match torch_geometric.nn.GCNConv so the two implementations
can be compared fairly (spec 2.4):
  * Glorot (Xavier) uniform weight initialisation, zero bias;
  * the bias is added after propagation:  H' = Â (H W) + b;
  * X W is computed before multiplying by Â, which is cheaper when out_dim < in_dim.
"""
from __future__ import annotations

import torch
import torch.nn.functional as F
from torch import Tensor, nn

FLOAT32_BYTES = 4
INT64_BYTES = 8


# ---------------------------------------------------------------------------
# Normalized adjacency
# ---------------------------------------------------------------------------
def normalized_adjacency(edge_index: Tensor, num_nodes: int) -> Tensor:
    """Â = D̃^{-1/2} (A + I) D̃^{-1/2} as a coalesced sparse COO float32 tensor.

    The graph is treated as undirected with binary weights, as in the spec:
    existing self-loops are dropped (then added back exactly once), every edge is
    made symmetric, and duplicate edges are merged. For the Planetoid graphs,
    which are already symmetric and loop-free, this changes nothing.
    """
    row, col = edge_index[0], edge_index[1]
    keep = row != col
    row, col = row[keep], col[keep]

    # Symmetrise, then merge duplicates: coalesce sums repeated entries, so only
    # the resulting indices are kept and every edge weight is reset to 1.
    sym = torch.stack([torch.cat([row, col]), torch.cat([col, row])])
    a = torch.sparse_coo_tensor(sym, torch.ones(sym.size(1)), (num_nodes, num_nodes), check_invariants=True).coalesce()

    loops = torch.arange(num_nodes).repeat(2, 1)
    index = torch.cat([a.indices(), loops], dim=1)

    deg = torch.zeros(num_nodes).scatter_add_(0, index[0], torch.ones(index.size(1)))  # d̃_i = |N(i)| + 1 ≥ 1
    deg_inv_sqrt = deg.pow(-0.5)
    values = deg_inv_sqrt[index[0]] * deg_inv_sqrt[index[1]]

    return torch.sparse_coo_tensor(index, values, (num_nodes, num_nodes), check_invariants=True).coalesce()


def adjacency_memory(num_nodes: int, nnz: int) -> dict[str, float]:
    """Bytes for a dense float32 Â versus the sparse COO form (2 int64 indices + 1 float32 per non-zero).

    For the report's 1.5 GB explanation: a dense n × n float32 matrix needs 4·n² bytes.
    """
    dense = num_nodes**2 * FLOAT32_BYTES
    sparse = nnz * (2 * INT64_BYTES + FLOAT32_BYTES)
    return {
        "nodes": num_nodes,
        "nnz": nnz,
        "dense_GB": dense / 1e9,
        "sparse_MB": sparse / 1e6,
        "ratio": dense / sparse,
    }


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
class GCNLayer(nn.Module):
    """One graph convolution: H' = Â (H W) + b."""

    def __init__(self, in_dim: int, out_dim: int, bias: bool = True) -> None:
        super().__init__()
        self.linear = nn.Linear(in_dim, out_dim, bias=False)
        self.bias = nn.Parameter(torch.empty(out_dim)) if bias else None
        self.reset_parameters()

    def reset_parameters(self) -> None:
        nn.init.xavier_uniform_(self.linear.weight)
        if self.bias is not None:
            nn.init.zeros_(self.bias)

    def forward(self, x: Tensor, a_hat: Tensor) -> Tensor:
        out = torch.sparse.mm(a_hat, self.linear(x))
        return out if self.bias is None else out + self.bias


class InputDropout(nn.Module):
    """Dropout for the sparse-in-content, dense-in-storage feature matrix X.

    Same distribution as F.dropout (dropping a zero changes nothing), but random numbers
    are drawn only for the non-zero entries: Cora's X is 98.7 % zeros, and plain dropout
    on it took about 80 % of the training time. X must not be modified in place.
    """

    def __init__(self, p: float) -> None:
        super().__init__()
        self.p = p
        self._x: Tensor | None = None
        self._nonzero: Tensor | None = None

    def forward(self, x: Tensor) -> Tensor:
        if not self.training or self.p == 0:
            return x
        if self._x is not x:
            self._x, self._nonzero = x, x.reshape(-1).nonzero().squeeze(1)
        out = torch.zeros(x.numel(), dtype=x.dtype, device=x.device)
        out[self._nonzero] = F.dropout(x.reshape(-1)[self._nonzero], p=self.p, training=True)
        return out.view_as(x)


class GCN(nn.Module):
    """L-layer GCN returning logits (apply softmax / cross-entropy outside).

    num_layers=2 is the model of spec 1.2:  Z = softmax(Â ReLU(Â X W0) W1).
    num_layers=1 is softmax(Â X W), with no hidden layer (Experiment 1).
    Dropout is applied to the input of every layer, as in Kipf & Welling.
    """

    def __init__(
        self,
        in_dim: int,
        hidden_dim: int,
        out_dim: int,
        num_layers: int = 2,
        dropout: float = 0.5,
    ) -> None:
        super().__init__()
        if num_layers < 1:
            raise ValueError("num_layers must be >= 1")
        dims = [in_dim] + [hidden_dim] * (num_layers - 1) + [out_dim]
        self.layers = nn.ModuleList(GCNLayer(d_in, d_out) for d_in, d_out in zip(dims[:-1], dims[1:]))
        self.dropout = dropout
        self.input_dropout = InputDropout(dropout)

    def reset_parameters(self) -> None:
        for layer in self.layers:
            layer.reset_parameters()

    def forward(self, x: Tensor, a_hat: Tensor) -> Tensor:
        return self.representations(x, a_hat)[-1]

    def representations(self, x: Tensor, a_hat: Tensor) -> list[Tensor]:
        """Output of every layer: hidden layers after ReLU, then the final logits.

        [0] is the first-layer output used for t-SNE (spec 2.6);
        [-1] is the output vector used for the over-smoothing cosine similarity (spec 2.5).
        """
        outputs = []
        h = x
        for i, layer in enumerate(self.layers):
            h = self.input_dropout(h) if i == 0 else F.dropout(h, p=self.dropout, training=self.training)
            h = layer(h, a_hat)
            if i < len(self.layers) - 1:
                h = F.relu(h)
            outputs.append(h)
        return outputs

    def param_groups(self, weight_decay: float, first_layer_only: bool = True) -> list[dict]:
        """Optimizer parameter groups. Kipf & Welling apply weight decay to the first layer only.

            torch.optim.Adam(model.param_groups(5e-4), lr=0.01)
        """
        first = list(self.layers[0].parameters())
        rest = [p for layer in self.layers[1:] for p in layer.parameters()]
        if not first_layer_only:
            return [{"params": first + rest, "weight_decay": weight_decay}]
        return [
            {"params": first, "weight_decay": weight_decay},
            {"params": rest, "weight_decay": 0.0},
        ]


# ---------------------------------------------------------------------------
# Sanity check (spec 2.3): Â for a 4-node graph, computed by hand
# ---------------------------------------------------------------------------
# Graph: a triangle 0-1-2 plus a tail 2-3.
#   Ã = A + I                      degrees with self-loop d̃ = (3, 3, 4, 2)
#   Â_ij = Ã_ij / sqrt(d̃_i d̃_j):
#     row 0:  1/3      1/3      1/√12   0
#     row 1:  1/3      1/3      1/√12   0
#     row 2:  1/√12    1/√12    1/4     1/√8
#     row 3:  0        0        1/√8    1/2
SANITY_EDGES = torch.tensor([[0, 1], [0, 2], [1, 2], [2, 3]]).t()


def sanity_expected() -> Tensor:
    s12, s8 = 12 ** -0.5, 8 ** -0.5
    return torch.tensor(
        [
            [1 / 3, 1 / 3, s12, 0.0],
            [1 / 3, 1 / 3, s12, 0.0],
            [s12, s12, 1 / 4, s8],
            [0.0, 0.0, s8, 1 / 2],
        ]
    )


def sanity_check(atol: float = 1e-6) -> tuple[Tensor, Tensor, bool]:
    """(computed Â, hand-computed Â, match) for the 4-node example graph; edges given one way only."""
    computed = normalized_adjacency(SANITY_EDGES, 4).to_dense()
    expected = sanity_expected()
    return computed, expected, bool(torch.allclose(computed, expected, atol=atol))
