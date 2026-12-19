import pandas as pd
import pytest
import torch
from torch_geometric.data import Data

from gcn import GCN, normalized_adjacency
from train import ResultsLog, SeedRuns, TrainConfig, format_acc, mean_std, run_seeds, train_run

FAST = TrainConfig(epochs=30)


def toy_data(n_per_class: int = 20, classes: int = 3, seed: int = 0) -> Data:
    """Homophilous toy graph: nodes of a class are chained together, features are noisy class signals."""
    g = torch.Generator().manual_seed(seed)
    n = n_per_class * classes
    y = torch.arange(classes).repeat_interleave(n_per_class)
    x = torch.nn.functional.one_hot(y, classes).float() + 0.8 * torch.randn(n, classes, generator=g)
    src = torch.arange(n - 1)
    keep = y[src] == y[src + 1]
    edge_index = torch.stack([src[keep], src[keep] + 1])
    edge_index = torch.cat([edge_index, edge_index.flip(0)], dim=1)
    perm = torch.randperm(n, generator=g)
    masks = [torch.zeros(n, dtype=torch.bool) for _ in range(3)]
    masks[0][perm[:15]], masks[1][perm[15:30]], masks[2][perm[30:]] = True, True, True
    return Data(x=x, y=y, edge_index=edge_index, train_mask=masks[0], val_mask=masks[1], test_mask=masks[2])


@pytest.fixture
def setup():
    data = toy_data()
    a_hat = normalized_adjacency(data.edge_index, data.num_nodes)
    return data, a_hat, (lambda: GCN(3, 8, 3, dropout=0.5))


def test_run_learns_and_records_history(setup):
    data, a_hat, make = setup
    r = train_run(make, data, a_hat, FAST, seed=0)
    assert r.epochs_run == 30 and len(r.history) == 30
    assert list(r.history.columns) == ["epoch", "train_loss", "train_acc", "val_loss", "val_acc"]
    assert 1 <= r.best_epoch <= 30
    assert r.val_acc == r.history["val_acc"].max()  # restored weights are the best-validation epoch
    assert r.test_acc > 0.5  # far above chance (1/3) on this easy graph
    assert not r.model.training


def test_same_seed_is_reproducible(setup):
    data, a_hat, make = setup
    a, b = train_run(make, data, a_hat, FAST, seed=3), train_run(make, data, a_hat, FAST, seed=3)
    assert a.row() | {"seconds": 0} == b.row() | {"seconds": 0}
    assert a.history.equals(b.history)


def test_test_labels_never_influence_training_or_selection(setup):
    data, a_hat, make = setup
    before = train_run(make, data, a_hat, FAST, seed=1)
    poisoned = data.clone()
    poisoned.y = data.y.clone()
    poisoned.y[data.test_mask] = (data.y[data.test_mask] + 1) % 3
    after = train_run(make, poisoned, a_hat, FAST, seed=1)
    assert before.best_epoch == after.best_epoch
    assert before.history.equals(after.history)
    for p, q in zip(before.model.parameters(), after.model.parameters()):
        assert torch.equal(p, q)


def test_patience_stops_early(setup):
    data, a_hat, make = setup
    r = train_run(make, data, a_hat, TrainConfig(epochs=200, patience=5), seed=0)
    assert r.epochs_run <= 200 and r.epochs_run - r.best_epoch <= 5


def test_custom_train_mask_is_used(setup):
    data, a_hat, make = setup
    mask = torch.zeros(data.num_nodes, dtype=torch.bool)
    mask[:3] = True  # all class 0
    r = train_run(make, data, a_hat, FAST, seed=0, train_mask=mask)
    assert r.train_acc == 1.0


def test_run_seeds_resumes_from_log(setup, tmp_path):
    data, a_hat, make = setup
    calls = {"n": 0}

    def counted():
        calls["n"] += 1
        return make()

    log_path = tmp_path / "toy" / "gcn.csv"
    tag = {"model": "gcn", "hidden": 8}
    first = run_seeds(counted, data, a_hat, FAST, seeds=[0, 1, 2], log=ResultsLog(log_path), tag=tag)
    assert calls["n"] == 3 and len(first.runs) == 3

    resumed = run_seeds(counted, data, a_hat, FAST, seeds=[0, 1, 2, 3], log=ResultsLog(log_path), tag=tag)
    assert calls["n"] == 4 and list(resumed.runs) == [3]  # only the new seed trained
    cols = ["seed", "val_acc", "test_acc"]
    assert resumed.table[cols].iloc[:3].reset_index(drop=True).equals(first.table[cols].reset_index(drop=True))

    run_seeds(counted, data, a_hat, FAST, seeds=[0], log=ResultsLog(log_path), tag={"model": "gcn", "hidden": 4})
    assert calls["n"] == 5  # different tag, not reused
    run_seeds(counted, data, a_hat, TrainConfig(epochs=31), seeds=[0], log=ResultsLog(log_path), tag=tag)
    assert calls["n"] == 6  # same tag but different training config, not reused
    assert len(ResultsLog(log_path)) == 6


def test_logged_runs_need_an_unambiguous_tag(setup, tmp_path):
    data, a_hat, make = setup
    log = ResultsLog(tmp_path / "x.csv")
    with pytest.raises(ValueError, match="model"):
        run_seeds(make, data, a_hat, FAST, seeds=[0], log=log)
    with pytest.raises(ValueError, match="lr"):
        run_seeds(make, data, a_hat, FAST, seeds=[0], log=log, tag={"model": "gcn", "lr": 0.5})


def test_tuning_mode_never_computes_test_accuracy(setup, tmp_path):
    data, a_hat, make = setup
    log = ResultsLog(tmp_path / "tuning.csv")
    tuned = run_seeds(make, data, a_hat, FAST, seeds=[0], log=log, tag={"model": "gcn"}, evaluate_test=False)
    assert tuned.runs[0].test_acc is None and "test_acc" not in tuned.table
    assert "test_acc" not in log.path.read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="tuning log"):
        run_seeds(make, data, a_hat, FAST, seeds=[0], log=log, tag={"model": "gcn"})


def test_extra_columns_are_logged_and_reused(setup, tmp_path):
    data, a_hat, make = setup
    args = dict(seeds=[0], tag={"model": "gcn"}, extra=lambda r: {"n_layers": len(r.model.layers)})
    run_seeds(make, data, a_hat, FAST, log=ResultsLog(tmp_path / "e.csv"), **args)
    again = run_seeds(make, data, a_hat, FAST, log=ResultsLog(tmp_path / "e.csv"), **args)
    assert not again.runs and again.table["n_layers"].tolist() == [2]


def test_log_rejects_mismatched_columns(tmp_path):
    log = ResultsLog(tmp_path / "x.csv")
    log.append({"a": 1, "b": 2})
    with pytest.raises(ValueError):
        log.append({"a": 1, "c": 2})


def test_best_seed_uses_validation_not_test():
    table = pd.DataFrame({"seed": [0, 1, 2], "val_acc": [0.80, 0.82, 0.82], "test_acc": [0.99, 0.70, 0.71]})
    assert SeedRuns(table=table, runs={}).best_seed() == 1


def test_formatting():
    mean, std = mean_std([0.80, 0.82])
    assert mean == pytest.approx(81.0) and std == pytest.approx(1.4142, abs=1e-3)
    assert format_acc([0.80, 0.82]) == "81.0 ± 1.4 % (2 seeds)"
