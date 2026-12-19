import pytest

import tuning
from toy import toy_data
from train import ResultsLog
from tuning import DEFAULT_GRID, tune_model

GRID = {"hidden": [8, 16], "dropout": [0.5], "lr": [0.01, 0.05], "weight_decay": [5e-4]}


def test_grid_is_complete_resumable_and_free_of_test_accuracy(tmp_path, monkeypatch):
    data, path = toy_data(), tmp_path / "tuning.csv"
    args = dict(grid=GRID, seeds=[0, 1], epochs=10, verbose=False)

    # Simulate a disconnect after two configurations.
    real, calls = tuning.run_model, {"n": 0}

    def flaky(*a, **k):
        calls["n"] += 1
        if calls["n"] == 3:
            raise ConnectionError
        return real(*a, **k)

    monkeypatch.setattr(tuning, "run_model", flaky)
    with pytest.raises(ConnectionError):
        tune_model("gcn", data, log=ResultsLog(path), **args)
    partial = path.read_text(encoding="utf-8")
    assert len(ResultsLog(path)) == 4

    monkeypatch.setattr(tuning, "run_model", real)
    ranking, spec, cfg = tune_model("gcn", data, log=ResultsLog(path), **args)
    text = path.read_text(encoding="utf-8")
    assert text.startswith(partial) and len(ResultsLog(path)) == 8  # finished rows kept, not rerun
    assert len(ranking) == 4 and (ranking["seeds"] == 2).all()
    assert ranking["val_mean"].is_monotonic_decreasing
    assert (spec.hidden, cfg.lr) == (ranking.iloc[0]["hidden"], ranking.iloc[0]["lr"])
    assert "test" not in text and not any("test" in c for c in ranking.columns)


def test_default_grid_covers_the_required_hyperparameters_and_starts_at_the_spec_config():
    assert {k: v[0] for k, v in DEFAULT_GRID.items()} == {"hidden": 16, "dropout": 0.5, "lr": 0.01, "weight_decay": 5e-4}


def test_incomplete_grid_is_rejected():
    with pytest.raises(ValueError):
        tune_model("gcn", toy_data(), grid={"hidden": [8]})
