import ast
from pathlib import Path

import pytest
import torch

import gcn
from gcn import GCN, InputDropout, adjacency_memory, normalized_adjacency, sanity_check


# --- Â -----------------------------------------------------------------------
def test_hand_computed_4_node_graph():
    computed, expected, ok = sanity_check()
    assert ok, f"\ncomputed:\n{computed}\nexpected:\n{expected}"


def test_a_hat_is_sparse_symmetric_float32():
    a = normalized_adjacency(gcn.SANITY_EDGES, 4)
    assert a.layout == torch.sparse_coo and a.is_coalesced()
    assert a.dtype == torch.float32
    dense = a.to_dense()
    assert torch.allclose(dense, dense.t())


def test_nnz_is_two_per_edge_plus_self_loops():
    a = normalized_adjacency(gcn.SANITY_EDGES, 4)
    assert a._nnz() == 2 * 4 + 4


def test_duplicates_reverse_edges_and_existing_loops_do_not_change_a_hat():
    messy = torch.tensor([[0, 1], [1, 0], [0, 1], [0, 2], [1, 2], [2, 3], [3, 3], [2, 2]]).t()
    assert torch.allclose(normalized_adjacency(messy, 4).to_dense(), gcn.sanity_expected(), atol=1e-6)


def test_isolated_node_keeps_only_its_self_loop():
    a = normalized_adjacency(torch.tensor([[0], [1]]), 3).to_dense()
    assert a[2, 2] == pytest.approx(1.0)
    assert a[2, :2].abs().sum() == 0 and a[:2, 2].abs().sum() == 0


def test_dense_pubmed_memory_matches_spec():
    mem = adjacency_memory(19_717, nnz=1)
    assert mem["dense_GB"] == pytest.approx(1.555, abs=1e-3)


# --- model -------------------------------------------------------------------
def _toy():
    torch.manual_seed(0)
    x = torch.randn(4, 5)
    return x, normalized_adjacency(gcn.SANITY_EDGES, 4)


@pytest.mark.parametrize("num_layers", [1, 2, 4, 16])
def test_output_shape_for_every_depth(num_layers):
    x, a = _toy()
    model = GCN(5, 8, 3, num_layers=num_layers)
    reps = model.representations(x, a)
    assert len(reps) == num_layers
    assert reps[-1].shape == (4, 3)
    if num_layers > 1:
        assert reps[0].shape == (4, 8) and (reps[0] >= 0).all()  # first layer after ReLU


def test_identity_adjacency_makes_gcn_an_mlp():
    """Spec 1.2: replacing Â by I turns the GCN into a plain MLP."""
    x, _ = _toy()
    model = GCN(5, 8, 3).eval()
    eye = torch.eye(4).to_sparse()
    l0, l1 = model.layers
    mlp = l1.linear(torch.relu(l0.linear(x) + l0.bias)) + l1.bias
    assert torch.allclose(model(x, eye), mlp, atol=1e-6)


def test_eval_is_deterministic_and_train_uses_dropout():
    x, a = _toy()
    model = GCN(5, 8, 3, dropout=0.5)
    model.eval()
    assert torch.equal(model(x, a), model(x, a))
    model.train()
    torch.manual_seed(1)
    out1 = model(x, a)
    torch.manual_seed(2)
    assert not torch.equal(out1, model(x, a))


def test_input_dropout_behaves_like_dropout():
    torch.manual_seed(0)
    x = (torch.rand(400, 300) < 0.1).float() * 2.0
    drop = InputDropout(0.4)
    out = drop(x)
    assert (out[x == 0] == 0).all()
    kept = out[x != 0] != 0
    assert kept.float().mean() == pytest.approx(0.6, abs=0.02)
    assert torch.allclose(out[x != 0][kept], torch.tensor(2.0 / 0.6))  # rescaled by 1 / (1 - p)
    assert not torch.equal(out, drop(x))  # fresh mask every call
    other = torch.ones(3, 2)
    assert drop(other).shape == (3, 2)  # a different X is re-indexed, not served from the cache
    assert drop.eval()(x) is x


def test_gradients_reach_every_parameter():
    x, a = _toy()
    model = GCN(5, 8, 3)
    torch.nn.functional.cross_entropy(model(x, a), torch.tensor([0, 1, 2, 0])).backward()
    assert all(p.grad is not None and p.grad.abs().sum() > 0 for p in model.parameters())


def test_weight_decay_on_first_layer_only():
    model = GCN(5, 8, 3)
    groups = model.param_groups(5e-4)
    assert groups[0]["weight_decay"] == 5e-4 and groups[1]["weight_decay"] == 0.0
    n_params = sum(p.numel() for g in groups for p in g["params"])
    assert n_params == sum(p.numel() for p in model.parameters())


# --- spec 2.3 compliance -----------------------------------------------------
def test_no_gnn_library_imported():
    tree = ast.parse(Path(gcn.__file__).read_text(encoding="utf-8"))
    imported = {
        name
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for name in ([a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""])
    }
    banned = ("torch_geometric", "dgl", "torch_sparse", "torch_scatter", "spektral")
    assert not [m for m in imported if m.startswith(banned)], imported
