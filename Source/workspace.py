"""Shared-workspace hook: find the team's Google Drive folder, or fall back to local folders.

Every notebook does:

    from workspace import get_paths, load_dataset, set_seed, SEEDS
    paths = get_paths()            # mounts Drive in Colab; finds Drive for desktop locally
    dataset = load_dataset("Cora", paths)

The Drive root is resolved in this order:
  1. the P2_DRIVE_ROOT environment variable, if set;
  2. in Colab: /content/drive/MyDrive/<DRIVE_FOLDER> (mounting Drive first),
     then /content/drive/Shareddrives/<DRIVE_FOLDER>;
  3. Google Drive for desktop: <letter>:/My Drive/<DRIVE_FOLDER> on Windows,
     ~/Library/CloudStorage/GoogleDrive-*/My Drive/<DRIVE_FOLDER> on macOS;
  4. otherwise the current working directory (./data, ./results, ...).

Step 4 is what a grader gets: the submitted notebooks must run top to bottom after
`pip install -r requirements.txt`, with no Drive. Planetoid then downloads into ./data,
which is the layout the assignment's own example uses.
"""
from __future__ import annotations

import os
import random
import sys
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

# Raised inside PyTorch Geometric's own imports; nothing in this project uses torch.jit.
warnings.filterwarnings("ignore", message=".*torch.jit.*", category=FutureWarning)

DRIVE_FOLDER = "CS420-Project2-GNN"
ENV_VAR = "P2_DRIVE_ROOT"

# The 10 seeds every reported mean ± std uses. Do not change after results exist.
SEEDS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]


@dataclass(frozen=True)
class Paths:
    root: Path
    data: Path
    results: Path  # CSV / JSON tables (tuning grids, per-seed accuracies)
    figures: Path  # exported PNGs, if the report needs them
    checkpoints: Path  # saved model weights
    on_drive: bool

    def __str__(self) -> str:
        # The local path is not printed: it contains the user name, and notebook outputs are public.
        return f"Workspace: {self.root} [Google Drive]" if self.on_drive else "Workspace: current folder (no Drive)"


def in_colab() -> bool:
    return "google.colab" in sys.modules


def _drive_candidates() -> Iterator[Path]:
    env = os.environ.get(ENV_VAR)
    if env:
        yield Path(env).expanduser()

    if in_colab():
        mydrive = Path("/content/drive/MyDrive")
        if not mydrive.exists():
            from google.colab import drive  # type: ignore[import-not-found]

            drive.mount("/content/drive")
        yield mydrive / DRIVE_FOLDER
        yield Path("/content/drive/Shareddrives") / DRIVE_FOLDER

    if os.name == "nt":
        for letter in "GHIJKLMNOPQRSTUVWXYZ":
            yield Path(f"{letter}:/My Drive") / DRIVE_FOLDER
    else:
        cloud = Path.home() / "Library" / "CloudStorage"
        if cloud.is_dir():
            for account in sorted(cloud.glob("GoogleDrive-*")):
                yield account / "My Drive" / DRIVE_FOLDER


def get_paths(use_drive: bool = True) -> Paths:
    """Resolve the workspace and create its sub-folders. Pass use_drive=False to force local."""
    root, on_drive = Path.cwd(), False
    if use_drive:
        for candidate in _drive_candidates():
            if candidate.is_dir():
                root, on_drive = candidate, True
                break

    paths = Paths(
        root=root,
        data=root / "data",
        results=root / "results",
        figures=root / "figures",
        checkpoints=root / "checkpoints",
        on_drive=on_drive,
    )
    for folder in (paths.data, paths.results, paths.figures, paths.checkpoints):
        folder.mkdir(parents=True, exist_ok=True)
    print(paths)
    return paths


def load_dataset(name: str, paths: Paths | None = None, normalize: bool = True):
    """Planetoid dataset with the standard public split (masks are not modified).

    Features are row-normalised by default, because every model (the MLP included) must
    use the same preprocessing. Pass normalize=False only to inspect the raw features.
    """
    from torch_geometric.datasets import Planetoid
    from torch_geometric.transforms import NormalizeFeatures

    paths = paths or get_paths()
    transform = NormalizeFeatures() if normalize else None
    return Planetoid(root=str(paths.data), name=name, split="public", transform=transform)


def set_seed(seed: int) -> None:
    """Seed Python, NumPy and PyTorch so one run is reproducible."""
    import numpy as np
    import torch

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
