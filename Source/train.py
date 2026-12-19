"""Training, evaluation and the 10-seed runner for every PyTorch model (spec 2.3–2.6).

    from train import TrainConfig, ResultsLog, run_seeds
    make = lambda: GCN(data.num_features, 16, dataset.num_classes, dropout=0.5)
    runs = run_seeds(make, data, a_hat, TrainConfig(),
                     log=ResultsLog(paths.results / "Cora" / "gcn_default.csv"),
                     tag={"model": "gcn"})
    print(runs.summary())        # e.g. "81.6 ± 1.0 % (10 seeds)"

A model is any nn.Module called as model(data.x, graph): for our GCN `graph` is the
sparse Â, for PyTorch Geometric layers it is data.edge_index.

Selection rule, the same everywhere: train for cfg.epochs (or until `patience` epochs pass
without improvement), keep the weights of the epoch with the best validation accuracy
(ties: lower validation loss). Test accuracy is computed once, after training, on those
weights. Nothing in the training loop reads the test mask, and tuning passes
evaluate_test=False so that test accuracy is not even computed there.
"""
from __future__ import annotations

import copy
import csv
import math
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable

import pandas as pd
import torch
import torch.nn.functional as F
from torch import Tensor, nn

from workspace import SEEDS, set_seed

ModelFn = Callable[[], nn.Module]


@dataclass(frozen=True)
class TrainConfig:
    """Optimisation settings; model shape (hidden units, dropout, depth) lives in the model factory.

    Defaults are the spec's starting configuration (Kipf & Welling).
    """

    lr: float = 0.01
    weight_decay: float = 5e-4
    epochs: int = 200
    patience: int | None = None  # None: run all epochs, still restoring the best-validation epoch
    wd_first_layer_only: bool = True  # only used by models that define param_groups()


@dataclass
class RunResult:
    seed: int
    best_epoch: int
    epochs_run: int
    train_acc: float
    val_acc: float
    test_acc: float | None  # None when evaluate_test=False (tuning)
    seconds: float
    history: pd.DataFrame = field(repr=False)  # per epoch: train_loss, train_acc, val_loss, val_acc
    model: nn.Module = field(repr=False)  # weights of the best-validation epoch, in eval mode

    def row(self) -> dict:
        row = {
            "seed": self.seed,
            "best_epoch": self.best_epoch,
            "epochs_run": self.epochs_run,
            "train_acc": self.train_acc,
            "val_acc": self.val_acc,
        }
        if self.test_acc is not None:
            row["test_acc"] = self.test_acc
        return {**row, "seconds": round(self.seconds, 3)}


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------
def accuracy(logits: Tensor, y: Tensor, mask: Tensor) -> float:
    return (logits[mask].argmax(dim=1) == y[mask]).float().mean().item()


@torch.no_grad()
def predict(model: nn.Module, data, graph) -> tuple[Tensor, Tensor]:
    """(predicted labels, class probabilities) for every node, in eval mode."""
    model.eval()
    prob = F.softmax(model(data.x, graph), dim=1)
    return prob.argmax(dim=1), prob


@torch.no_grad()
def _loss_acc(model: nn.Module, data, graph, masks: dict[str, Tensor]) -> dict[str, float]:
    model.eval()
    logits = model(data.x, graph)
    out = {}
    for name, mask in masks.items():
        out[f"{name}_loss"] = F.cross_entropy(logits[mask], data.y[mask]).item()
        out[f"{name}_acc"] = accuracy(logits, data.y, mask)
    return out


# ---------------------------------------------------------------------------
# One run
# ---------------------------------------------------------------------------
def _optimizer(model: nn.Module, cfg: TrainConfig) -> torch.optim.Optimizer:
    if hasattr(model, "param_groups"):
        groups = model.param_groups(cfg.weight_decay, first_layer_only=cfg.wd_first_layer_only)
    else:
        groups = [{"params": list(model.parameters()), "weight_decay": cfg.weight_decay}]
    return torch.optim.Adam(groups, lr=cfg.lr)


def train_run(
    model_fn: ModelFn,
    data,
    graph,
    cfg: TrainConfig = TrainConfig(),
    seed: int = 0,
    train_mask: Tensor | None = None,
    evaluate_test: bool = True,
) -> RunResult:
    """Train one model from scratch with one seed. `train_mask` overrides data.train_mask (Experiment 2).

    History: `train_loss` is the loss being optimised (with dropout); the accuracies and
    `val_loss` come from an eval-mode pass after each update.
    """
    set_seed(seed)
    model = model_fn()  # built after seeding, so initial weights depend on the seed
    train_mask = data.train_mask if train_mask is None else train_mask
    opt = _optimizer(model, cfg)

    best_val, best_val_loss = -1.0, math.inf
    best_state, best_epoch, since_best = None, 0, 0
    history = []
    start = time.perf_counter()

    for epoch in range(1, cfg.epochs + 1):
        model.train()
        opt.zero_grad()
        loss = F.cross_entropy(model(data.x, graph)[train_mask], data.y[train_mask])
        loss.backward()
        opt.step()

        m = _loss_acc(model, data, graph, {"train": train_mask, "val": data.val_mask})
        history.append({"epoch": epoch, "train_loss": loss.item(), "train_acc": m["train_acc"],
                        "val_loss": m["val_loss"], "val_acc": m["val_acc"]})

        improved = m["val_acc"] > best_val or (m["val_acc"] == best_val and m["val_loss"] < best_val_loss)
        if improved:
            best_val, best_val_loss, best_epoch, since_best = m["val_acc"], m["val_loss"], epoch, 0
            best_state = copy.deepcopy(model.state_dict())
        else:
            since_best += 1
            if cfg.patience is not None and since_best >= cfg.patience:
                break

    seconds = time.perf_counter() - start
    model.load_state_dict(best_state)
    masks = {"train": train_mask, "val": data.val_mask}
    if evaluate_test:
        masks["test"] = data.test_mask
    final = _loss_acc(model, data, graph, masks)
    return RunResult(
        seed=seed,
        best_epoch=best_epoch,
        epochs_run=len(history),
        train_acc=final["train_acc"],
        val_acc=final["val_acc"],
        test_acc=final.get("test_acc"),
        seconds=seconds,
        history=pd.DataFrame(history),
        model=model,
    )


# ---------------------------------------------------------------------------
# Resumable results log (shared by run_seeds, tuning and experiments)
# ---------------------------------------------------------------------------
def _cell(value) -> str:
    """Text of a value exactly as csv.DictWriter stores it."""
    return "" if value is None else str(value)


class ResultsLog:
    """Append-only CSV: one row per finished run, written immediately, so a Colab
    disconnect loses at most the run in progress. Rows are matched on their key columns
    by string value, which survives the CSV round trip exactly.
    """

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.is_file() and self.path.stat().st_size > 0:
            self._text = pd.read_csv(self.path, dtype=str, keep_default_na=False)
            self._typed = pd.read_csv(self.path)
        else:
            self._text, self._typed = pd.DataFrame(), pd.DataFrame()

    def __len__(self) -> int:
        return len(self._typed)

    def _match(self, key: dict) -> pd.Series:
        if self._text.empty or any(k not in self._text.columns for k in key):
            return pd.Series(False, index=self._text.index)
        hit = pd.Series(True, index=self._text.index)
        for k, v in key.items():
            hit &= self._text[k] == _cell(v)
        return hit

    def has(self, key: dict) -> bool:
        return bool(self._match(key).any())

    def get(self, key: dict) -> dict:
        rows = self._typed[self._match(key).to_numpy()]
        if rows.empty:
            raise KeyError(key)
        return rows.iloc[-1].to_dict()

    def append(self, row: dict) -> None:
        new_file = self._typed.empty
        fields = list(row) if new_file else list(self._typed.columns)
        if set(row) != set(fields):
            raise ValueError(f"{self.path.name}: row columns {sorted(row)} != file columns {sorted(fields)}")
        with self.path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            if new_file:
                writer.writeheader()
            writer.writerow(row)
        self._text = pd.concat([self._text, pd.DataFrame([{k: _cell(row[k]) for k in fields}])], ignore_index=True)
        self._typed = pd.concat([self._typed, pd.DataFrame([row])], ignore_index=True)

    def frame(self) -> pd.DataFrame:
        return self._typed.copy()


# ---------------------------------------------------------------------------
# 10-seed runner
# ---------------------------------------------------------------------------
def mean_std(values) -> tuple[float, float]:
    """Mean and sample standard deviation (ddof=1), in percent, of accuracies stored as fractions."""
    s = pd.Series(values, dtype=float) * 100
    return float(s.mean()), float(s.std(ddof=1)) if len(s) > 1 else 0.0


def format_acc(values) -> str:
    mean, std = mean_std(values)
    return f"{mean:.1f} ± {std:.1f} % ({len(values)} seeds)"


@dataclass
class SeedRuns:
    table: pd.DataFrame  # one row per seed: key columns + RunResult.row()
    runs: dict  # seed -> result; only the seeds trained in this call; logged seeds are not retrained

    def summary(self, column: str = "test_acc") -> str:
        return format_acc(self.table[column])

    def best_seed(self) -> int:
        """Seed of the best run by **validation** accuracy (spec 2.6 'best run'); ties: lowest seed."""
        t = self.table.sort_values(["val_acc", "seed"], ascending=[False, True])
        return int(t.iloc[0]["seed"])


def run_seeds(
    model_fn: ModelFn,
    data,
    graph,
    cfg: TrainConfig = TrainConfig(),
    seeds: list[int] = SEEDS,
    log: ResultsLog | None = None,
    tag: dict | None = None,
    train_mask_fn: Callable[[int], Tensor] | None = None,
    evaluate_test: bool = True,
    extra: Callable[[RunResult], dict] | None = None,
) -> SeedRuns:
    """Train once per seed; rows already in `log` with the same `tag`, `cfg` and seed are reused.

    `tag` must describe everything `cfg` does not: model name, hidden units, dropout, depth, k.
    Prefer models.run_model(), which builds the tag from the model itself.
    `train_mask_fn(seed)` supplies a resampled training mask (Experiment 2).
    `extra(result)` returns additional columns computed from the trained model.
    To inspect a reused seed's model, retrain it with train_run(...) and the same seed.
    """
    cfg_columns = asdict(cfg)
    clash = set(tag or {}) & (set(cfg_columns) | {"seed"})
    if clash:
        raise ValueError(f"{sorted(clash)} already recorded from cfg/seed; remove from tag")

    def run_one(seed: int) -> RunResult:
        mask = train_mask_fn(seed) if train_mask_fn is not None else None
        return train_run(model_fn, data, graph, cfg, seed=seed, train_mask=mask, evaluate_test=evaluate_test)

    return seed_loop(run_one, {**(tag or {}), **cfg_columns}, seeds, log, evaluate_test, extra)


def seed_loop(run_one, tag: dict, seeds, log: ResultsLog | None, evaluate_test: bool = True, extra=None) -> SeedRuns:
    """Call run_one(seed) for every seed not yet in `log`. run_one returns an object with a row() dict."""
    if log is not None and "model" not in tag:
        raise ValueError("a logged run needs a tag with at least a 'model' entry")
    rows, runs = [], {}
    for seed in seeds:
        key = {**tag, "seed": seed}
        if log is not None and log.has(key):
            row = log.get(key)
            if evaluate_test and "test_acc" not in row:
                raise ValueError(f"{log.path.name} is a tuning log without test accuracy; use another file")
            rows.append(row)
            continue
        result = run_one(seed)
        row = {**tag, **result.row(), **(extra(result) if extra is not None else {})}
        if log is not None:
            log.append(row)
        rows.append(row)
        runs[seed] = result
    return SeedRuns(table=pd.DataFrame(rows), runs=runs)


def rank_configs(table: pd.DataFrame, config_columns: list[str]) -> pd.DataFrame:
    """One row per configuration: mean and std validation accuracy in %, best first.

    Uses validation accuracy only. Ties keep the order in which configurations were run,
    so list the simpler configuration first in a grid.
    """
    grouped = table.groupby(config_columns, sort=False, dropna=False)["val_acc"]
    out = grouped.agg(val_mean=lambda v: mean_std(v)[0], val_std=lambda v: mean_std(v)[1], seeds="size")
    return out.reset_index().sort_values("val_mean", ascending=False, kind="stable", ignore_index=True)
