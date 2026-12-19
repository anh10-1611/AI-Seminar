import pytest
import torch

from baseline import MLPConfig
from experiments import average_cosine, depth_sweep, label_sweep, resample_train_mask, summarise
from models import ModelSpec
from toy import toy_data
from train import ResultsLog, TrainConfig

FAST = TrainConfig(epochs=10)


def test_average_cosine_known_values():
    assert average_cosine(torch.ones(50, 4)) == pytest.approx(1.0)
    assert average_cosine(torch.eye(50)) == pytest.approx(0.0)  # would be > 0 if i == j were allowed
    z = torch.randn(40, 5, generator=torch.Generator().manual_seed(0))
    unit = z / z.norm(dim=1, keepdim=True)
    exact = ((unit @ unit.t()).sum() - 40) / (40 * 39)
    assert average_cosine(z, 200_000) == pytest.approx(exact.item(), abs=0.01)


def test_resampled_masks_follow_the_spec():
    data = toy_data()
    public = data.train_mask.clone()
    masks = {k: resample_train_mask(data, k, seed=3) for k in (1, 2, 3)}
    for k, m in masks.items():
        assert torch.bincount(data.y[m], minlength=3).tolist() == [k] * 3
        assert not (m & (data.val_mask | data.test_mask)).any()
    assert (masks[1] <= masks[2]).all() and (masks[2] <= masks[3]).all()  # nested
    assert torch.equal(masks[2], resample_train_mask(data, 2, seed=3))
    assert any(not torch.equal(masks[2], resample_train_mask(data, 2, seed=s)) for s in range(5))
    assert torch.equal(data.train_mask, public)  # public split untouched
    with pytest.raises(ValueError, match="eligible"):
        resample_train_mask(data, 50, seed=0)


def test_depth_sweep_logs_accuracy_and_cosine(tmp_path):
    data, path = toy_data(), tmp_path / "depth.csv"
    table = depth_sweep(data, ModelSpec("gcn", hidden=8), FAST, [1, 2, 4], [0, 1], ResultsLog(path))
    assert table["num_layers"].tolist() == [1, 1, 2, 2, 4, 4]
    assert table["cosine"].between(-1, 1).all()
    size = path.stat().st_size
    again = depth_sweep(data, ModelSpec("gcn", hidden=8), FAST, [1, 2, 4], [0, 1], ResultsLog(path))
    assert path.stat().st_size == size and again["cosine"].tolist() == pytest.approx(table["cosine"].tolist())
    s = summarise(table, ["num_layers"])
    assert s["num_layers"].tolist() == [1, 2, 4]
    assert s["test_mean"][0] == pytest.approx(100 * table["test_acc"][:2].mean())


def test_label_sweep_covers_both_models_and_every_k(tmp_path):
    table = label_sweep(
        toy_data(), ModelSpec("gcn", hidden=8), FAST, MLPConfig(hidden=8, max_iter=20), [1, 2], [0, 1],
        ResultsLog(tmp_path / "gnn.csv"), ResultsLog(tmp_path / "mlp.csv"),
    )
    assert len(table) == 8
    assert set(zip(table["model"], table["k"])) == {("mlp", 1), ("mlp", 2), ("gcn", 1), ("gcn", 2)}
