"""Graph-agnostic baseline: scikit-learn's MLPClassifier on node features only (spec 2.2).

    table, best = tune_mlp(data, log=ResultsLog(paths.results / "Cora" / "mlp_tuning.csv"))
    mlp = run_mlp(data, best, log=ResultsLog(paths.results / "Cora" / "final.csv"))
    print(mlp.summary())

The classifier is fitted on the training nodes only and never sees an edge.
early_stopping stays False: scikit-learn would carve its own validation set out of the
60-140 labelled nodes. Hyperparameters are selected on data.val_mask instead.
"""
from __future__ import annotations

import time
import warnings
from dataclasses import asdict, dataclass, field
from itertools import product
from typing import Callable

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPClassifier
from torch import Tensor

from train import ResultsLog, SeedRuns, rank_configs, seed_loop
from workspace import SEEDS

HIDDEN_GRID = [16, 64, 128]
ALPHA_GRID = [1e-4, 1e-2, 1e-1, 1.0]


@dataclass(frozen=True)
class MLPConfig:
    hidden: int = 16
    alpha: float = 1e-4
    lr: float = 0.01
    max_iter: int = 500


@dataclass
class MLPResult:
    seed: int
    iterations: int
    train_acc: float
    val_acc: float
    test_acc: float | None
    seconds: float
    model: MLPClassifier = field(repr=False)

    def row(self) -> dict:
        row = {"seed": self.seed, "iterations": self.iterations, "train_acc": self.train_acc, "val_acc": self.val_acc}
        if self.test_acc is not None:
            row["test_acc"] = self.test_acc
        return {**row, "seconds": round(self.seconds, 3)}


def fit_mlp(
    data, cfg: MLPConfig = MLPConfig(), seed: int = 0, train_mask: Tensor | None = None, evaluate_test: bool = True
) -> MLPResult:
    """Fit one MLP on the training nodes. `train_mask` overrides data.train_mask (Experiment 2)."""
    x, y = data.x.numpy(), data.y.numpy()
    train = (data.train_mask if train_mask is None else train_mask).numpy()
    clf = MLPClassifier(
        hidden_layer_sizes=(cfg.hidden,), alpha=cfg.alpha, learning_rate_init=cfg.lr,
        max_iter=cfg.max_iter, early_stopping=False, random_state=seed,
    )
    start = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)  # visible as iterations == max_iter
        clf.fit(x[train], y[train])
    seconds = time.perf_counter() - start

    def acc(mask) -> float:
        return float((clf.predict(x[mask]) == y[mask]).mean())

    return MLPResult(
        seed=seed, iterations=clf.n_iter_, train_acc=acc(train), val_acc=acc(data.val_mask.numpy()),
        test_acc=acc(data.test_mask.numpy()) if evaluate_test else None, seconds=seconds, model=clf,
    )


def run_mlp(
    data, cfg: MLPConfig = MLPConfig(), seeds: list[int] = SEEDS, log: ResultsLog | None = None,
    tag: dict | None = None, train_mask_fn: Callable[[int], Tensor] | None = None, evaluate_test: bool = True,
) -> SeedRuns:
    """One MLP per seed (random_state = seed), logged and resumed like train.run_seeds."""

    def run_one(seed: int) -> MLPResult:
        mask = train_mask_fn(seed) if train_mask_fn is not None else None
        return fit_mlp(data, cfg, seed, mask, evaluate_test)

    return seed_loop(run_one, {"model": "mlp", **(tag or {}), **asdict(cfg)}, seeds, log, evaluate_test)


def tune_mlp(
    data, hidden_grid=HIDDEN_GRID, alpha_grid=ALPHA_GRID, seeds: list[int] = SEEDS, log: ResultsLog | None = None
) -> tuple[pd.DataFrame, MLPConfig]:
    """(ranking by mean validation accuracy, best configuration). Test accuracy is never computed."""
    tables = [
        run_mlp(data, MLPConfig(hidden=h, alpha=a), seeds, log, evaluate_test=False).table
        for h, a in product(hidden_grid, alpha_grid)
    ]
    ranking = rank_configs(pd.concat(tables, ignore_index=True), ["hidden", "alpha"])
    top = ranking.iloc[0]
    return ranking, MLPConfig(hidden=int(top["hidden"]), alpha=float(top["alpha"]))


def mlp_hidden(clf: MLPClassifier, x: Tensor) -> np.ndarray:
    """Hidden-layer output relu(X W0 + b0), which MLPClassifier does not expose (for t-SNE, spec 2.6)."""
    return np.maximum(x.numpy() @ clf.coefs_[0] + clf.intercepts_[0], 0)
