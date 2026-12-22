import pytest
import torch
from torch_geometric.nn.conv.gcn_conv import gcn_norm

from gcn import normalized_adjacency
from models import MODELS, ModelSpec, graph_for, retrain, run_model
from toy import toy_data
from train import ResultsLog, TrainConfig

FAST = TrainConfig(epochs=15)


def copy_weights(ours, library):
    with torch.no_grad():
        for a, b in zip(ours.layers, library.layers):
            b.lin.weight.copy_(a.linear.weight)
            b.bias.copy_(a.bias)


def test_a_hat_equals_pyg_gcn_norm():
    data = toy_data()
    index, weight = gcn_norm(data.edge_index, num_nodes=data.num_nodes)
    reference = torch.sparse_coo_tensor(index, weight, (data.num_nodes,) * 2).to_dense()
    assert torch.allclose(normalized_adjacency(data.edge_index, data.num_nodes).to_dense(), reference, atol=1e-6)


@pytest.mark.parametrize("num_layers", [1, 2, 4])
def test_our_gcn_equals_gcnconv_given_equal_weights(num_layers):
    data = toy_data()
    ours = ModelSpec("gcn", num_layers=num_layers).build(3, 3).eval()
    library = ModelSpec("gcnconv", num_layers=num_layers).build(3, 3).eval()
    copy_weights(ours, library)
    out, ref = ours(data.x, graph_for("gcn", data)), library(data.x, data.edge_index)
    assert torch.allclose(out, ref, atol=1e-5)
    out.square().sum().backward()
    ref.square().sum().backward()
    for a, b in zip(ours.layers, library.layers):
        assert torch.allclose(a.linear.weight.grad, b.lin.weight.grad, rtol=1e-4, atol=1e-4)


@pytest.mark.parametrize("name", sorted(MODELS))
def test_every_model_trains_and_exposes_layers(name):
    data = toy_data(noise=0.3)
    spec = ModelSpec(name, hidden=16)
    r = run_model(spec, data, TrainConfig(epochs=60), seeds=[0]).runs[0]
    assert r.test_acc > 0.8
    reps = r.model.representations(data.x, graph_for(name, data))
    assert [tuple(h.shape) for h in reps] == [(60, 16), (60, 3)]
    decayed, free = r.model.param_groups(5e-4)
    assert len(decayed["params"]) + len(free["params"]) == len(list(r.model.parameters()))


def test_retrain_reproduces_a_logged_seed(tmp_path):
    data, spec = toy_data(), ModelSpec("gat", hidden=8)
    runs = run_model(spec, data, FAST, seeds=[0, 1], log=ResultsLog(tmp_path / "m.csv"))
    best = runs.best_seed()
    logged = runs.table.set_index("seed").loc[best]
    again = retrain(spec, data, FAST, best)
    assert (again.val_acc, again.test_acc, again.best_epoch) == (logged.val_acc, logged.test_acc, logged.best_epoch)


def test_changed_hyperparameters_are_not_served_from_the_log(tmp_path):
    data, path = toy_data(), tmp_path / "m.csv"
    run_model(ModelSpec("gcn", dropout=0.5), data, FAST, seeds=[0], log=ResultsLog(path))
    assert run_model(ModelSpec("gcn", dropout=0.2), data, FAST, seeds=[0], log=ResultsLog(path)).runs
    assert not run_model(ModelSpec("gcn", dropout=0.5), data, FAST, seeds=[0], log=ResultsLog(path)).runs


def test_invalid_specs_are_rejected():
    with pytest.raises(ValueError):
        ModelSpec("gnn")
    with pytest.raises(ValueError, match="divisible"):
        ModelSpec("gat", hidden=20).build(3, 3)
