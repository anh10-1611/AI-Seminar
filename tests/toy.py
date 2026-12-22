"""Small synthetic graph shared by the tests; nothing is downloaded."""
import torch
from torch_geometric.data import Data


def toy_data(n_per_class: int = 20, classes: int = 3, seed: int = 0, noise: float = 0.8) -> Data:
    """Homophilous toy graph: nodes of a class are chained together, features are noisy class signals."""
    g = torch.Generator().manual_seed(seed)
    n = n_per_class * classes
    y = torch.arange(classes).repeat_interleave(n_per_class)
    x = torch.nn.functional.one_hot(y, classes).float() + noise * torch.randn(n, classes, generator=g)
    src = torch.arange(n - 1)
    keep = y[src] == y[src + 1]
    edge_index = torch.stack([src[keep], src[keep] + 1])
    edge_index = torch.cat([edge_index, edge_index.flip(0)], dim=1)
    perm = torch.randperm(n, generator=g)
    masks = [torch.zeros(n, dtype=torch.bool) for _ in range(3)]
    masks[0][perm[:15]], masks[1][perm[15:30]], masks[2][perm[30:]] = True, True, True
    return Data(x=x, y=y, edge_index=edge_index, train_mask=masks[0], val_mask=masks[1], test_mask=masks[2])
