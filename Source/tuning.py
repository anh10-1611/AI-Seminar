"""Resumable hyperparameter grid search on the validation set (spec 2.4).

    ranking, spec, cfg = tune_model("gat", data, log=ResultsLog(paths.results / "Cora" / "tuning.csv"))
    final = run_model(spec, data, cfg, log=ResultsLog(paths.results / "Cora" / "final.csv"))

Every configuration is run with all seeds and ranked by mean validation accuracy. Test
accuracy is not computed here; evaluate the selected configuration once with run_model.
Each finished run is written to the log at once, so rerunning the cell after a
disconnect continues where it stopped.
"""
from __future__ import annotations

from itertools import product

import pandas as pd

from models import ModelSpec, run_model
from train import ResultsLog, TrainConfig, rank_configs
from workspace import SEEDS

# The spec's starting configuration comes first, so it wins ties. 16 configurations x 10 seeds.
DEFAULT_GRID = {
    "hidden": [16, 64],
    "dropout": [0.5, 0.8],
    "lr": [0.01, 0.05],
    "weight_decay": [5e-4, 5e-3],
}
GRID_COLUMNS = list(DEFAULT_GRID)


def tune_model(
    model: str, data, grid: dict[str, list] = DEFAULT_GRID, seeds: list[int] = SEEDS,
    log: ResultsLog | None = None, epochs: int = 200, verbose: bool = True,
) -> tuple[pd.DataFrame, ModelSpec, TrainConfig]:
    """(ranking of all configurations, best ModelSpec, best TrainConfig) by mean validation accuracy."""
    if set(grid) != set(GRID_COLUMNS):
        raise ValueError(f"grid must define exactly {GRID_COLUMNS}")
    configs = list(product(*(grid[c] for c in GRID_COLUMNS)))
    tables = []
    for i, (hidden, dropout, lr, weight_decay) in enumerate(configs, 1):
        spec = ModelSpec(model, hidden=hidden, dropout=dropout)
        cfg = TrainConfig(lr=lr, weight_decay=weight_decay, epochs=epochs)
        tables.append(run_model(spec, data, cfg, seeds, log, evaluate_test=False).table)
        if verbose and (i % 4 == 0 or i == len(configs)):
            print(f"{model}: {i}/{len(configs)} configurations done")
    ranking = rank_configs(pd.concat(tables, ignore_index=True), GRID_COLUMNS)
    top = ranking.iloc[0]
    spec = ModelSpec(model, hidden=int(top["hidden"]), dropout=float(top["dropout"]))
    return ranking, spec, TrainConfig(lr=float(top["lr"]), weight_decay=float(top["weight_decay"]), epochs=epochs)
