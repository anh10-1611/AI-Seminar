import numpy as np
import pandas as pd
import pytest
import torch

from baseline import MLPConfig, fit_mlp, mlp_hidden, run_mlp, tune_mlp
from toy import toy_data
from train import ResultsLog, rank_configs


def test_mlp_learns_and_ignores_the_graph():
    data = toy_data(noise=0.15)  # separable features
    r = fit_mlp(data, seed=0)
    assert r.train_acc == 1.0 and r.test_acc > 0.95
    data.edge_index = torch.zeros((2, 0), dtype=torch.long)
    assert fit_mlp(data, seed=0).test_acc == r.test_acc


def test_fit_uses_training_rows_only():
    data = toy_data()
    changed = data.clone()
    changed.x = data.x.clone()
    changed.x[~data.train_mask] += 100.0
    for w, v in zip(fit_mlp(data).model.coefs_, fit_mlp(changed).model.coefs_):
        assert np.array_equal(w, v)


def test_hidden_representation_reproduces_predictions():
    data = toy_data()
    clf = fit_mlp(data).model
    logits = mlp_hidden(clf, data.x) @ clf.coefs_[1] + clf.intercepts_[1]
    assert np.array_equal(logits.argmax(1), clf.predict(data.x.numpy()))


def test_tuning_resumes_and_never_records_test_accuracy(tmp_path):
    data, path = toy_data(), tmp_path / "mlp.csv"
    ranking, best = tune_mlp(data, [4, 8], [1e-4, 1.0], seeds=[0, 1], log=ResultsLog(path))
    assert len(ranking) == 4 and (ranking["seeds"] == 2).all()
    assert (best.hidden, best.alpha) == (ranking.iloc[0]["hidden"], ranking.iloc[0]["alpha"])
    text = path.read_text(encoding="utf-8")
    assert "test_acc" not in text
    again, best_again = tune_mlp(data, [4, 8], [1e-4, 1.0], seeds=[0, 1], log=ResultsLog(path))
    assert path.read_text(encoding="utf-8") == text and best_again == best
    pd.testing.assert_frame_equal(again, ranking, check_dtype=False)


def test_final_runs_report_ten_seeds():
    runs = run_mlp(toy_data(), MLPConfig(hidden=4))
    assert runs.table["seed"].tolist() == list(range(10)) and "(10 seeds)" in runs.summary()


def test_rank_configs_orders_by_validation_and_keeps_run_order_on_ties():
    t = pd.DataFrame({"h": [1, 1, 2, 2, 3, 3], "val_acc": [0.5, 0.7, 0.8, 0.8, 0.8, 0.8], "test_acc": [1, 1, 0, 0, 1, 1]})
    r = rank_configs(t, ["h"])
    assert r["h"].tolist() == [2, 3, 1] and r["val_mean"].tolist() == pytest.approx([80, 80, 60])
