import matplotlib

matplotlib.use("Agg")

import networkx as nx
import numpy as np
import pandas as pd
import pytest
import torch
from torch_geometric.data import Data
from torch_geometric.utils import homophily

import analysis
from toy import toy_data


def hand_graph() -> Data:
    """Triangle 0-1-2, tail 2-3, separate edge 4-5, isolated 6. Labels 0 0 0 1 1 1 0."""
    e = torch.tensor([[0, 1], [0, 2], [1, 2], [2, 3], [4, 5]]).t()
    all_nodes = torch.ones(7, dtype=torch.bool)
    return Data(x=torch.eye(7), y=torch.tensor([0, 0, 0, 1, 1, 1, 0]), edge_index=torch.cat([e, e.flip(0)], 1),
                train_mask=~all_nodes, val_mask=~all_nodes, test_mask=all_nodes)


def test_graph_stats_by_hand():
    s = analysis.graph_stats(hand_graph())
    assert s["Undirected edges"] == 5 and s["Average degree"] == pytest.approx(10 / 7)
    assert (s["Connected components"], s["Largest component (nodes)"], s["Isolated nodes"]) == (3, 4, 1)
    assert s["Edge homophily ratio"] == pytest.approx(4 / 5)


def test_stats_agree_with_networkx_and_pyg():
    data = toy_data()
    g = nx.Graph(data.edge_index.t().tolist())
    g.add_nodes_from(range(data.num_nodes))
    s = analysis.graph_stats(data)
    assert s["Undirected edges"] == g.number_of_edges()
    assert s["Connected components"] == nx.number_connected_components(g)
    assert analysis.degrees(data).tolist() == [g.degree(v) for v in range(data.num_nodes)]
    assert s["Edge homophily ratio"] == pytest.approx(homophily(data.edge_index, data.y, method="edge"))


def test_neighbour_agreement_by_hand():
    a = analysis.neighbour_agreement(hand_graph())
    assert a[:6].tolist() == pytest.approx([1, 1, 2 / 3, 0, 1, 1]) and a[6].isnan()


def test_breakdowns_partition_the_test_set():
    data = hand_graph()
    preds = {"mlp": torch.zeros(7, dtype=torch.long), "gcn": data.y.clone()}
    by_degree, by_agreement = analysis.accuracy_by_degree(data, preds), analysis.accuracy_by_agreement(data, preds)
    by_class = analysis.accuracy_by_class(data, preds)
    for table in (by_degree, by_agreement, by_class):
        assert table["test nodes"].sum() == 7
        assert (table["GCN (ours)"] == 100).all()
    assert by_agreement.loc["0 %", "MLP"] == 0 and by_agreement.loc["0 %", "gain (pp)"] == 100
    assert by_class["MLP"].tolist() == [100, 0]


def test_two_hop_neighbourhood():
    assert set(analysis.two_hop_subgraph(hand_graph(), 3)) == {0, 1, 2, 3}


def test_every_plot_saves_a_file(tmp_path):
    data = toy_data()
    preds = {"mlp": data.y.roll(1), "gcn": data.y}
    history = pd.DataFrame({"epoch": [1, 2], "train_loss": [1.0, 0.5], "train_acc": [0.3, 0.9], "val_acc": [0.3, 0.6]})
    depth = pd.DataFrame({"num_layers": [1, 2, 4], "test_mean": [70, 80, 60], "test_std": [1, 1, 5], "cosine": [0.1, 0.4, 0.9]})
    labels = pd.DataFrame({"model": ["mlp"] * 2 + ["gcn"] * 2, "k": [1, 20] * 2, "test_mean": [30, 58, 50, 81], "test_std": [4, 1, 5, 1]})
    f = {n: tmp_path / f"{n}.png" for n in "abcdefgh"}
    analysis.plot_class_distribution(data, "Toy", save=f["a"])
    analysis.plot_degree_distribution(data, "Toy", save=f["b"])
    assert 0 <= analysis.plot_two_hop(data, "Toy", size=(3, 10), save=f["c"]) < data.num_nodes
    analysis.plot_history(history, "Toy", best_epoch=2, save=f["d"])
    analysis.plot_depth(depth, "Toy", save=f["e"])
    analysis.plot_labels(labels, "Toy", save=f["f"])
    analysis.plot_confusion(data, preds, "Toy", save=f["g"])
    analysis.plot_tsne({"x": data.x.numpy(), "2x": 2 * data.x.numpy()}, data.y, "Toy", max_nodes=50, save=f["h"])
    assert all(p.stat().st_size > 5_000 for p in f.values())
    assert isinstance(analysis.test_report(data, data.y), str) and np.isfinite(preds["gcn"].numpy()).all()
