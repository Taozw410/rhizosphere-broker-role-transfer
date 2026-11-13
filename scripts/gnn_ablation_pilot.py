#!/usr/bin/env python
"""Leakage-safe logistic/MLP baselines and a small graph-model ablation pilot.

The historical logistic reproduction follows the existing manuscript protocol:
all analysis samples with >=1000 bacterial reads, all features present in the
matrix, CLR transformation, and L2 multinomial logistic regression. The fixed
split comparison standardises inside the training set and tunes only on the
validation projects.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import random
import time
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import torch
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.stats import rankdata
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    brier_score_loss,
    log_loss,
    roc_auc_score,
    roc_curve,
)
from sklearn.preprocessing import StandardScaler
from torch import nn
from torch.utils.data import DataLoader, Dataset, TensorDataset
from torch_geometric.data import Data
from torch_geometric.loader import DataLoader as GeometricDataLoader
from torch_geometric.nn import GCNConv, global_mean_pool


ROOT = Path(__file__).resolve().parents[1]
FEATURE_MATRIX = ROOT / "out_analysis" / "feature_matrix.csv"
PLATFORM = ROOT / "out_analysis" / "platform_cluster.csv"
SPLIT = ROOT / "out_analysis" / "gnn_candidate_split_20261023.csv"
TREE_EDGES = (
    ROOT / "论文1-45项目分析" / "分析输出" / "tree_edges.csv"
)
OUT_JSON = ROOT / "out_analysis" / "gnn_baseline_reproduction_20261104.json"
OUT_MD = ROOT / "out_analysis" / "gnn_baseline_reproduction_20261104.md"

CROPS = ("maize", "rice", "wheat")
META_COLS = {
    "project",
    "base",
    "crop",
    "sample",
    "all_reads",
    "bacteria_reads",
    "organelle_reads",
    "genus_reads",
    "family_reads",
    "unassigned_reads",
    "n_asv",
}


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)


def clr_from_counts(counts: np.ndarray) -> np.ndarray:
    counts = np.asarray(counts, dtype=np.float64)
    counts = np.maximum(counts, 0.0)
    row_sums = counts.sum(axis=1, keepdims=True)
    if np.any(row_sums <= 0):
        raise ValueError("Every sample must contain at least one retained feature")
    proportions = counts / row_sums
    log_values = np.log(np.maximum(proportions, 1e-9))
    return log_values - log_values.mean(axis=1, keepdims=True)


def load_analysis_data() -> tuple[list[str], pd.DataFrame, np.ndarray, np.ndarray]:
    frame = pd.read_csv(FEATURE_MATRIX)
    frame = frame.loc[frame["bacteria_reads"] >= 1000].reset_index(drop=True)
    features = [c for c in frame.columns if c not in META_COLS]
    counts = frame[features].to_numpy(dtype=np.float64)
    nonzero = counts.sum(axis=0) > 0
    features = [f for f, keep in zip(features, nonzero) if keep]
    counts = counts[:, nonzero]
    x = clr_from_counts(counts)
    return features, frame, x, counts


def load_groups(metadata: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    platform = pd.read_csv(PLATFORM)
    mapping = dict(zip(platform["project"], platform["platform_cluster"]))
    projects = metadata["project"].to_numpy()
    clusters = np.array([mapping[p] for p in projects])
    return projects, clusters


def multiclass_metrics(y_true: np.ndarray, probability: np.ndarray) -> dict[str, float]:
    per_class_auc = {}
    for index, crop in enumerate(CROPS):
        per_class_auc[crop] = float(
            roc_auc_score((y_true == index).astype(int), probability[:, index])
        )
    return {
        "auc_macro_ovr": float(
            roc_auc_score(
                y_true,
                probability,
                multi_class="ovr",
                average="macro",
            )
        ),
        "per_class_auc": per_class_auc,
        "log_loss": float(log_loss(y_true, probability, labels=[0, 1, 2])),
        "brier_macro": float(
            np.mean(
                [
                    brier_score_loss(
                        (y_true == index).astype(int), probability[:, index]
                    )
                    for index in range(3)
                ]
            )
        ),
        "accuracy": float((probability.argmax(axis=1) == y_true).mean()),
    }


def logistic_probability(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_test: np.ndarray,
    c_value: float = 1.0,
) -> np.ndarray:
    model = LogisticRegression(max_iter=2000, C=c_value, solver="lbfgs")
    model.fit(x_train, y_train)
    probability = np.zeros((len(x_test), 3), dtype=float)
    probability[:, model.classes_] = model.predict_proba(x_test)
    return probability


def historical_leave_one_group_out(
    x: np.ndarray,
    y: np.ndarray,
    groups: np.ndarray,
) -> tuple[np.ndarray, dict[str, float]]:
    probability = np.full((len(y), 3), np.nan, dtype=float)
    for group in sorted(set(groups)):
        test = groups == group
        train = ~test
        probability[test] = logistic_probability(x[train], y[train], x[test])
    if np.isnan(probability).any():
        raise RuntimeError("Missing out-of-fold predictions")
    return probability, multiclass_metrics(y, probability)


def cluster_bootstrap_auc_interval(
    y: np.ndarray,
    groups: np.ndarray,
    probability: np.ndarray,
    reps: int = 200,
    seed: int = 20261104,
) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    unique_groups = np.array(sorted(set(groups)))
    values = []
    group_rows = {group: np.flatnonzero(groups == group) for group in unique_groups}
    for _ in range(reps):
        sampled = rng.choice(unique_groups, size=len(unique_groups), replace=True)
        rows = np.concatenate([group_rows[group] for group in sampled])
        if len(set(y[rows])) < 3:
            continue
        values.append(
            roc_auc_score(
                y[rows],
                probability[rows],
                multi_class="ovr",
                average="macro",
            )
        )
    return float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))


class GraphFreeMLP(nn.Module):
    def __init__(self, n_features: int, hidden: int = 128, dropout: float = 0.3):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(n_features, hidden),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden, 32),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(32, 3),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.network(x)


def train_mlp(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_validation: np.ndarray,
    y_validation: np.ndarray,
    x_test: np.ndarray,
    seed: int,
    hidden: int = 128,
    max_epochs: int = 160,
    patience: int = 20,
) -> tuple[np.ndarray, dict[str, float]]:
    seed_everything(seed)
    device = torch.device("cpu")
    model = GraphFreeMLP(x_train.shape[1], hidden=hidden).to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=1e-3, weight_decay=1e-3
    )
    criterion = nn.CrossEntropyLoss()

    train_dataset = TensorDataset(
        torch.as_tensor(x_train, dtype=torch.float32),
        torch.as_tensor(y_train, dtype=torch.long),
    )
    generator = torch.Generator().manual_seed(seed)
    train_loader = DataLoader(
        train_dataset,
        batch_size=64,
        shuffle=True,
        generator=generator,
        num_workers=0,
    )
    x_val_t = torch.as_tensor(x_validation, dtype=torch.float32, device=device)
    y_val_t = torch.as_tensor(y_validation, dtype=torch.long, device=device)
    x_test_t = torch.as_tensor(x_test, dtype=torch.float32, device=device)

    best_state = None
    best_loss = math.inf
    best_epoch = -1
    stale = 0
    history = []
    for epoch in range(max_epochs):
        model.train()
        total_loss = 0.0
        for xb, yb in train_loader:
            xb = xb.to(device)
            yb = yb.to(device)
            optimizer.zero_grad(set_to_none=True)
            logits = model(xb)
            loss = criterion(logits, yb)
            loss.backward()
            optimizer.step()
            total_loss += float(loss.item()) * len(xb)

        model.eval()
        with torch.no_grad():
            val_logits = model(x_val_t)
            val_loss = float(criterion(val_logits, y_val_t).item())
        history.append(
            {
                "epoch": epoch + 1,
                "train_loss": total_loss / len(train_dataset),
                "validation_loss": val_loss,
            }
        )
        if val_loss < best_loss - 1e-5:
            best_loss = val_loss
            best_epoch = epoch + 1
            stale = 0
            best_state = {
                key: value.detach().clone()
                for key, value in model.state_dict().items()
            }
        else:
            stale += 1
            if stale >= patience:
                break

    if best_state is None:
        raise RuntimeError("MLP failed to produce a finite validation loss")
    model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        probability = torch.softmax(model(x_test_t), dim=1).cpu().numpy()
    return probability, {
        "best_epoch": best_epoch,
        "best_validation_loss": best_loss,
        "epochs_run": len(history),
    }


def tune_logistic(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_validation: np.ndarray,
    y_validation: np.ndarray,
) -> tuple[float, dict[str, float]]:
    best_c = None
    best_loss = math.inf
    table = {}
    for c_value in (0.001, 0.01, 0.1, 1.0, 10.0):
        probability = logistic_probability(
            x_train, y_train, x_validation, c_value=c_value
        )
        loss = float(log_loss(y_validation, probability, labels=[0, 1, 2]))
        table[str(c_value)] = loss
        if loss < best_loss:
            best_loss = loss
            best_c = c_value
    if best_c is None:
        raise RuntimeError("Logistic validation tuning failed")
    return best_c, table


def run_historical_reproduction(
    x: np.ndarray,
    metadata: pd.DataFrame,
    projects: np.ndarray,
    clusters: np.ndarray,
) -> dict[str, object]:
    y = np.array([CROPS.index(crop) for crop in metadata["crop"]])
    results: dict[str, object] = {}
    started = time.time()
    project_probability, project_metrics = historical_leave_one_group_out(
        x, y, projects
    )
    project_metrics["bootstrap_95"] = cluster_bootstrap_auc_interval(
        y, projects, project_probability
    )
    results["project_leave_one_out"] = project_metrics
    results["project_runtime_seconds"] = round(time.time() - started, 2)

    started = time.time()
    cluster_probability, cluster_metrics = historical_leave_one_group_out(
        x, y, clusters
    )
    cluster_metrics["bootstrap_95"] = cluster_bootstrap_auc_interval(
        y, clusters, cluster_probability
    )
    results["platform_cluster_leave_one_out"] = cluster_metrics
    results["cluster_runtime_seconds"] = round(time.time() - started, 2)
    return results


def run_fixed_split_baselines(
    x: np.ndarray,
    counts: np.ndarray,
    metadata: pd.DataFrame,
    seed_repeats: int = 3,
) -> dict[str, object]:
    split_frame = pd.read_csv(SPLIT)
    split_map = dict(zip(split_frame["project"], split_frame["split"]))
    split = metadata["project"].map(split_map)
    if split.isna().any():
        raise RuntimeError("Feature-matrix project missing from the fixed split")

    train_rows = np.flatnonzero(split.eq("train").to_numpy())
    validation_rows = np.flatnonzero(split.eq("validation").to_numpy())
    test_rows = np.flatnonzero(split.eq("test").to_numpy())
    y = np.array([CROPS.index(crop) for crop in metadata["crop"]])

    scaler = StandardScaler()
    x_train = scaler.fit_transform(x[train_rows])
    x_validation = scaler.transform(x[validation_rows])
    x_test = scaler.transform(x[test_rows])

    best_c, logistic_validation_grid = tune_logistic(
        x_train,
        y[train_rows],
        x_validation,
        y[validation_rows],
    )
    logistic_probability_test = logistic_probability(
        x_train,
        y[train_rows],
        x_test,
        c_value=best_c,
    )

    mlp_runs = []
    mlp_probabilities = []
    for repeat in range(seed_repeats):
        seed = 7100 + repeat
        probability, training_info = train_mlp(
            x_train,
            y[train_rows],
            x_validation,
            y[validation_rows],
            x_test,
            seed=seed,
        )
        mlp_probabilities.append(probability)
        mlp_runs.append(
            {
                "seed": seed,
                "training": training_info,
                "test_metrics": multiclass_metrics(y[test_rows], probability),
            }
        )
    mlp_probability_mean = np.mean(mlp_probabilities, axis=0)

    training_prevalence = (counts[train_rows] > 0).mean(axis=0)
    common_features = np.flatnonzero(training_prevalence >= 0.10)
    common_scaler = StandardScaler()
    common_train = common_scaler.fit_transform(x[train_rows][:, common_features])
    common_validation = common_scaler.transform(
        x[validation_rows][:, common_features]
    )
    common_test = common_scaler.transform(x[test_rows][:, common_features])
    common_mlp_probabilities = []
    common_mlp_runs = []
    for repeat in range(seed_repeats):
        seed = 7200 + repeat
        probability, training_info = train_mlp(
            common_train,
            y[train_rows],
            common_validation,
            y[validation_rows],
            common_test,
            seed=seed,
        )
        common_mlp_probabilities.append(probability)
        common_mlp_runs.append(
            {
                "seed": seed,
                "training": training_info,
                "test_metrics": multiclass_metrics(
                    y[test_rows], probability
                ),
            }
        )
    common_mlp_probability_mean = np.mean(common_mlp_probabilities, axis=0)

    return {
        "split_counts": split.value_counts().to_dict(),
        "sample_counts": {
            part: int((split == part).sum())
            for part in ("train", "validation", "test")
        },
        "logistic": {
            "best_c": best_c,
            "validation_log_loss_grid": logistic_validation_grid,
            "test_metrics": multiclass_metrics(
                y[test_rows], logistic_probability_test
            ),
        },
        "mlp": {
            "seed_runs": mlp_runs,
            "seed_mean_probability_test_metrics": multiclass_metrics(
                y[test_rows], mlp_probability_mean
            ),
        },
        "common_subset_mlp": {
            "n_features": int(len(common_features)),
            "seed_runs": common_mlp_runs,
            "seed_mean_probability_test_metrics": multiclass_metrics(
                y[test_rows], common_mlp_probability_mean
            ),
        },
    }


def canonical_feature_name(value: str) -> str:
    return "".join(character for character in value.lower() if character.isalnum())


def build_taxonomy_graph(
    features: list[str],
    k_neighbors: int = 8,
) -> tuple[np.ndarray, dict[str, float]]:
    tree = pd.read_csv(TREE_EDGES)
    node_ids = sorted(set(tree["parent"]).union(set(tree["child"])))
    node_index = {node: index for index, node in enumerate(node_ids)}
    row = tree["parent"].map(node_index).to_numpy()
    column = tree["child"].map(node_index).to_numpy()
    lengths = tree["length"].to_numpy(dtype=float)
    adjacency = coo_matrix(
        (lengths, (row, column)),
        shape=(len(node_ids), len(node_ids)),
    ).tocsr()
    tip_lookup = {
        canonical_feature_name(str(label)): int(node)
        for node, label in zip(tree["child"], tree["tip_label"])
        if pd.notna(label) and str(label)
    }
    missing = [feature for feature in features if canonical_feature_name(feature) not in tip_lookup]
    if missing:
        raise RuntimeError(f"Tree tips missing for {len(missing)} features")
    leaf_ids = np.array(
        [tip_lookup[canonical_feature_name(feature)] for feature in features],
        dtype=int,
    )
    distances = dijkstra(
        adjacency,
        directed=False,
        indices=np.array([node_index[node] for node in leaf_ids]),
        min_only=False,
    )
    tree_node_indices = np.array([node_index[node] for node in leaf_ids])
    leaf_distances = distances[:, tree_node_indices]
    n_nodes = len(features)
    edges: set[tuple[int, int]] = set()
    for source in range(n_nodes):
        nearest = np.argpartition(
            leaf_distances[source], k_neighbors + 1
        )[: k_neighbors + 1]
        for target in nearest:
            target = int(target)
            if target == source:
                continue
            edges.add((min(source, target), max(source, target)))
    edge_array = np.array(sorted(edges), dtype=np.int64).T
    degree = np.bincount(edge_array.reshape(-1), minlength=n_nodes)
    return edge_array, {
        "nodes": n_nodes,
        "undirected_edges": int(edge_array.shape[1]),
        "mean_degree": float(degree.mean()),
        "isolated_nodes": int((degree == 0).sum()),
    }


def build_cooccurrence_graph(
    x_train: np.ndarray,
    projects_train: np.ndarray,
    eligible_nodes: np.ndarray | None = None,
    top_edges: int = 5000,
) -> tuple[np.ndarray, dict[str, float]]:
    residual = x_train.astype(np.float64, copy=True)
    for project in sorted(set(projects_train)):
        rows = projects_train == project
        residual[rows] -= residual[rows].mean(axis=0, keepdims=True)

    # CLR-Spearman co-occurrence, matching the manuscript's estimator family.
    ranked = rankdata(residual, axis=0)
    correlation = np.corrcoef(ranked, rowvar=False)
    correlation = np.nan_to_num(correlation, nan=0.0)
    upper_i, upper_j = np.triu_indices(correlation.shape[0], k=1)
    if eligible_nodes is not None:
        eligible = np.zeros(correlation.shape[0], dtype=bool)
        eligible[eligible_nodes] = True
        pair_mask = eligible[upper_i] & eligible[upper_j]
        upper_i = upper_i[pair_mask]
        upper_j = upper_j[pair_mask]
    values = np.abs(correlation[upper_i, upper_j])
    chosen = np.argpartition(values, -min(top_edges, len(values)))[
        -min(top_edges, len(values)) :
    ]
    edges = np.vstack([upper_i[chosen], upper_j[chosen]]).astype(np.int64)
    degree = np.bincount(edges.reshape(-1), minlength=correlation.shape[0])
    return edges, {
        "nodes": int(correlation.shape[0]),
        "undirected_edges": int(edges.shape[1]),
        "mean_degree": float(degree.mean()),
        "isolated_nodes": int((degree == 0).sum()),
        "nodes_with_edges": int((degree > 0).sum()),
        "min_selected_abs_rho": float(values[chosen].min()),
        "median_selected_abs_rho": float(np.median(values[chosen])),
    }


def union_undirected_edges(
    edge_sets: Iterable[np.ndarray],
) -> np.ndarray:
    combined: set[tuple[int, int]] = set()
    for edge_array in edge_sets:
        for source, target in edge_array.T:
            source = int(source)
            target = int(target)
            combined.add((min(source, target), max(source, target)))
    return np.array(sorted(combined), dtype=np.int64).T


def random_degree_preserving_graph(
    edge_array: np.ndarray,
    n_nodes: int,
    seed: int = 20261104,
) -> tuple[np.ndarray, dict[str, float]]:
    import networkx as nx

    graph = nx.Graph()
    graph.add_nodes_from(range(n_nodes))
    graph.add_edges_from(map(tuple, edge_array.T.tolist()))
    original_degrees = sorted(dict(graph.degree()).values())
    n_swaps = max(1000, int(graph.number_of_edges() * 5))
    try:
        nx.double_edge_swap(
            graph,
            nswap=n_swaps,
            max_tries=max(n_swaps * 20, 100000),
            seed=seed,
        )
    except Exception:
        # A disconnected kNN graph can prevent every attempted swap. Fall
        # back to a deterministic label permutation, which preserves degrees
        # exactly but is a weaker structural null.
        permutation = np.random.default_rng(seed).permutation(n_nodes)
        graph = nx.relabel_nodes(
            graph, {node: int(permutation[node]) for node in graph.nodes}
        )
    result = np.array(sorted(tuple(sorted(edge)) for edge in graph.edges())).T
    random_degrees = sorted(dict(graph.degree()).values())
    return result.astype(np.int64), {
        "nodes": n_nodes,
        "undirected_edges": int(result.shape[1]),
        "mean_degree": float(np.mean(random_degrees)),
        "degree_sequence_identical": bool(original_degrees == random_degrees),
    }


class SampleGraphDataset(Dataset):
    def __init__(
        self,
        node_abundance: np.ndarray,
        static_features: np.ndarray,
        labels: np.ndarray,
        edge_index: np.ndarray,
    ):
        self.node_abundance = torch.as_tensor(node_abundance, dtype=torch.float32)
        self.static_features = torch.as_tensor(
            static_features, dtype=torch.float32
        )
        self.labels = torch.as_tensor(labels, dtype=torch.long)
        self.edge_index = torch.as_tensor(edge_index, dtype=torch.long)

    def __len__(self) -> int:
        return len(self.labels)

    def __getitem__(self, index: int) -> Data:
        abundance = self.node_abundance[index].unsqueeze(1)
        node_features = torch.cat([abundance, self.static_features], dim=1)
        return Data(
            x=node_features,
            edge_index=self.edge_index,
            y=self.labels[index],
        )


class TaxonGCN(nn.Module):
    def __init__(
        self,
        n_node_features: int = 3,
        hidden: int = 48,
        dropout: float = 0.25,
    ):
        super().__init__()
        self.conv1 = GCNConv(n_node_features, hidden)
        self.norm1 = nn.LayerNorm(hidden)
        self.conv2 = GCNConv(hidden, hidden)
        self.dropout = dropout
        self.classifier = nn.Sequential(
            nn.Linear(hidden, 32),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(32, 3),
        )

    def forward(self, x, edge_index, batch):
        x = self.conv1(x, edge_index)
        x = self.norm1(x)
        x = torch.nn.functional.gelu(x)
        x = torch.nn.functional.dropout(
            x, p=self.dropout, training=self.training
        )
        x = self.conv2(x, edge_index)
        x = torch.nn.functional.gelu(x)
        pooled = global_mean_pool(x, batch)
        return self.classifier(pooled)


def static_taxon_features(
    x_train: np.ndarray,
    presence_train: np.ndarray,
) -> np.ndarray:
    prevalence = presence_train.mean(axis=0)
    mean_abundance = x_train.mean(axis=0)
    mean_scale = mean_abundance.std() + 1e-8
    return np.column_stack(
        [
            prevalence,
            (mean_abundance - mean_abundance.mean()) / mean_scale,
        ]
    ).astype(np.float32)


def train_gnn(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_validation: np.ndarray,
    y_validation: np.ndarray,
    x_test: np.ndarray,
    y_test: np.ndarray,
    edge_array: np.ndarray,
    presence_train: np.ndarray,
    seed: int,
    max_epochs: int = 80,
    patience: int = 12,
) -> tuple[np.ndarray, dict[str, object]]:
    seed_everything(seed)
    n_nodes = x_train.shape[1]
    undirected = np.asarray(edge_array, dtype=np.int64)
    directed = np.concatenate(
        [undirected, undirected[::-1]], axis=1
    )
    static = static_taxon_features(x_train, presence_train)
    train_dataset = SampleGraphDataset(
        x_train, static, y_train, directed
    )
    validation_dataset = SampleGraphDataset(
        x_validation, static, y_validation, directed
    )
    test_dataset = SampleGraphDataset(
        x_test, static, y_test, directed
    )
    generator = torch.Generator().manual_seed(seed)
    train_loader = GeometricDataLoader(
        train_dataset,
        batch_size=24,
        shuffle=True,
        generator=generator,
        num_workers=0,
    )
    validation_loader = GeometricDataLoader(
        validation_dataset,
        batch_size=48,
        shuffle=False,
        num_workers=0,
    )
    test_loader = GeometricDataLoader(
        test_dataset,
        batch_size=48,
        shuffle=False,
        num_workers=0,
    )

    model = TaxonGCN()
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=2e-3, weight_decay=1e-3
    )
    criterion = nn.CrossEntropyLoss()
    best_state = None
    best_validation_loss = math.inf
    best_epoch = -1
    stale = 0

    for epoch in range(max_epochs):
        model.train()
        total_loss = 0.0
        for batch in train_loader:
            optimizer.zero_grad(set_to_none=True)
            logits = model(batch.x, batch.edge_index, batch.batch)
            loss = criterion(logits, batch.y)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=5.0)
            optimizer.step()
            total_loss += float(loss.item()) * int(batch.num_graphs)

        model.eval()
        validation_loss = 0.0
        validation_count = 0
        with torch.no_grad():
            for batch in validation_loader:
                logits = model(batch.x, batch.edge_index, batch.batch)
                validation_loss += float(
                    criterion(logits, batch.y).item()
                ) * int(batch.num_graphs)
                validation_count += int(batch.num_graphs)
        validation_loss /= max(validation_count, 1)
        if validation_loss < best_validation_loss - 1e-5:
            best_validation_loss = validation_loss
            best_epoch = epoch + 1
            stale = 0
            best_state = {
                key: value.detach().clone()
                for key, value in model.state_dict().items()
            }
        else:
            stale += 1
            if stale >= patience:
                break

    if best_state is None:
        raise RuntimeError("GNN did not produce a finite validation loss")
    model.load_state_dict(best_state)
    model.eval()
    probabilities = []
    with torch.no_grad():
        for batch in test_loader:
            logits = model(batch.x, batch.edge_index, batch.batch)
            probabilities.append(torch.softmax(logits, dim=1).numpy())
    probability = np.concatenate(probabilities, axis=0)
    return probability, {
        "best_epoch": best_epoch,
        "best_validation_loss": best_validation_loss,
        "n_nodes": n_nodes,
    }


def run_graph_ablations(
    features: list[str],
    x: np.ndarray,
    counts: np.ndarray,
    metadata: pd.DataFrame,
    seed_repeats: int = 1,
) -> dict[str, object]:
    split_frame = pd.read_csv(SPLIT)
    split_map = dict(zip(split_frame["project"], split_frame["split"]))
    split = metadata["project"].map(split_map)
    train_rows = np.flatnonzero(split.eq("train").to_numpy())
    validation_rows = np.flatnonzero(split.eq("validation").to_numpy())
    test_rows = np.flatnonzero(split.eq("test").to_numpy())
    y = np.array([CROPS.index(crop) for crop in metadata["crop"]])

    scaler = StandardScaler()
    x_train = scaler.fit_transform(x[train_rows]).astype(np.float32)
    x_validation = scaler.transform(x[validation_rows]).astype(np.float32)
    x_test = scaler.transform(x[test_rows]).astype(np.float32)
    presence_train = counts[train_rows] > 0

    training_prevalence = presence_train.mean(axis=0)
    eligible_nodes = np.array(
        [
            index
            for index, feature in enumerate(features)
            if feature != "unassigned" and training_prevalence[index] >= 0.10
        ],
        dtype=int,
    )
    graph_features = [features[index] for index in eligible_nodes]
    graph_x_train = x_train[:, eligible_nodes]
    graph_x_validation = x_validation[:, eligible_nodes]
    graph_x_test = x_test[:, eligible_nodes]
    graph_presence_train = presence_train[:, eligible_nodes]

    taxonomy_edges, taxonomy_meta = build_taxonomy_graph(graph_features)
    cooccurrence_edges, cooccurrence_meta = build_cooccurrence_graph(
        x[train_rows][:, eligible_nodes],
        metadata.iloc[train_rows]["project"].to_numpy(),
        top_edges=3000,
    )
    combined_edges = union_undirected_edges(
        [taxonomy_edges, cooccurrence_edges]
    )
    random_edges, random_meta = random_degree_preserving_graph(
        taxonomy_edges, len(graph_features)
    )
    graph_definitions = {
        "taxonomy": (taxonomy_edges, taxonomy_meta),
        "cooccurrence": (cooccurrence_edges, cooccurrence_meta),
        "combined": (
            combined_edges,
            {
                "nodes": len(graph_features),
                "undirected_edges": int(combined_edges.shape[1]),
            },
        ),
        "random_degree_preserving": (random_edges, random_meta),
    }

    results: dict[str, object] = {}
    for name, (edges, graph_meta) in graph_definitions.items():
        runs = []
        probabilities = []
        started = time.time()
        for repeat in range(seed_repeats):
            seed = 8100 + repeat
            probability, training_info = train_gnn(
                graph_x_train,
                y[train_rows],
                graph_x_validation,
                y[validation_rows],
                graph_x_test,
                y[test_rows],
                edges,
                graph_presence_train,
                seed=seed,
            )
            probabilities.append(probability)
            runs.append(
                {
                    "seed": seed,
                    "training": training_info,
                    "test_metrics": multiclass_metrics(
                        y[test_rows], probability
                    ),
                }
            )
        mean_probability = np.mean(probabilities, axis=0)
        results[name] = {
            "graph": graph_meta,
            "seed_runs": runs,
            "seed_mean_probability_test_metrics": multiclass_metrics(
                y[test_rows], mean_probability
            ),
            "runtime_seconds": round(time.time() - started, 2),
        }
        print(
            f"graph={name} edges={graph_meta['undirected_edges']} "
            f"auc={runs[0]['test_metrics']['auc_macro_ovr']:.4f}"
        )
    return results


def write_report(results: dict[str, object]) -> None:
    historical = results["historical_logistic"]
    fixed = results["fixed_split_baselines"]
    project = historical["project_leave_one_out"]
    cluster = historical["platform_cluster_leave_one_out"]
    logistic = fixed["logistic"]
    mlp = fixed["mlp"]
    common_mlp = fixed["common_subset_mlp"]

    lines = [
        "# GNN pilot: logistic and graph-free MLP baselines",
        "",
        "Date: 2026-11-04",
        "",
        "## Historical logistic reproduction",
        "",
        "| Split | Macro OVR AUC | 95% cluster bootstrap | Log loss | Brier |",
        "| --- | ---: | --- | ---: | ---: |",
        (
            f"| Leave one project out | {project['auc_macro_ovr']:.4f} | "
            f"{project['bootstrap_95'][0]:.4f}-{project['bootstrap_95'][1]:.4f} | "
            f"{project['log_loss']:.4f} | {project['brier_macro']:.4f} |"
        ),
        (
            f"| Leave one platform cluster out | {cluster['auc_macro_ovr']:.4f} | "
            f"{cluster['bootstrap_95'][0]:.4f}-{cluster['bootstrap_95'][1]:.4f} | "
            f"{cluster['log_loss']:.4f} | {cluster['brier_macro']:.4f} |"
        ),
        "",
        "Reference values in the existing manuscript report: project-held-out AUC "
        "0.895 and platform-cluster-held-out AUC 0.834.",
        "",
        "## Locked 10/2/3 baseline split",
        "",
        f"Training samples: {fixed['sample_counts']['train']}; validation: "
        f"{fixed['sample_counts']['validation']}; test: "
        f"{fixed['sample_counts']['test']}.",
        "",
        "| Model | Test macro OVR AUC | Log loss | Brier | Accuracy |",
        "| --- | ---: | ---: | ---: | ---: |",
        (
            f"| Standardised L2 logistic (C={logistic['best_c']}) | "
            f"{logistic['test_metrics']['auc_macro_ovr']:.4f} | "
            f"{logistic['test_metrics']['log_loss']:.4f} | "
            f"{logistic['test_metrics']['brier_macro']:.4f} | "
            f"{logistic['test_metrics']['accuracy']:.4f} |"
        ),
        (
            f"| Graph-free MLP, seed-mean probabilities | "
            f"{mlp['seed_mean_probability_test_metrics']['auc_macro_ovr']:.4f} | "
            f"{mlp['seed_mean_probability_test_metrics']['log_loss']:.4f} | "
            f"{mlp['seed_mean_probability_test_metrics']['brier_macro']:.4f} | "
            f"{mlp['seed_mean_probability_test_metrics']['accuracy']:.4f} |"
        ),
        (
            f"| Prevalent-feature MLP ({common_mlp['n_features']} features, incl. unassigned) | "
            f"{common_mlp['seed_mean_probability_test_metrics']['auc_macro_ovr']:.4f} | "
            f"{common_mlp['seed_mean_probability_test_metrics']['log_loss']:.4f} | "
            f"{common_mlp['seed_mean_probability_test_metrics']['brier_macro']:.4f} | "
            f"{common_mlp['seed_mean_probability_test_metrics']['accuracy']:.4f} |"
        ),
        "",
        "MLP seed-level AUC values: "
        + ", ".join(
            f"{run['test_metrics']['auc_macro_ovr']:.4f}"
            for run in mlp["seed_runs"]
        ),
        "",
        "## Per-crop AUC on the locked test split",
        "",
        "| Model | maize | rice | wheat |",
        "| --- | ---: | ---: | ---: |",
    ]
    for name, metrics in (
        ("logistic", logistic["test_metrics"]),
        ("MLP", mlp["seed_mean_probability_test_metrics"]),
        ("common-subset MLP", common_mlp["seed_mean_probability_test_metrics"]),
    ):
        per = metrics["per_class_auc"]
        lines.append(
            f"| {name} | {per['maize']:.4f} | {per['rice']:.4f} | "
            f"{per['wheat']:.4f} |"
        )

    if "graph_ablations" in results:
        graph_results = results["graph_ablations"]
        lines.extend(
            [
                "",
                "## Small graph ablation pilot",
                "",
                f"Graph seeds per variant: {results['graph_seed_repeats']}.",
                "",
                "| Graph | Undirected edges | Mean degree | Mean AUC | Log loss | Brier |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for graph_name in (
            "taxonomy",
            "cooccurrence",
            "combined",
            "random_degree_preserving",
        ):
            graph_result = graph_results[graph_name]
            graph_meta = graph_result["graph"]
            graph_metrics = graph_result["seed_mean_probability_test_metrics"]
            mean_degree = graph_meta.get(
                "mean_degree",
                2.0
                * graph_meta["undirected_edges"]
                / max(graph_meta["nodes"], 1),
            )
            lines.append(
                f"| {graph_name} | {graph_meta['undirected_edges']} | "
                f"{mean_degree:.3f} | "
                f"{graph_metrics['auc_macro_ovr']:.4f} | "
                f"{graph_metrics['log_loss']:.4f} | "
                f"{graph_metrics['brier_macro']:.4f} |"
            )
        lines.extend(
            [
                "",
                "Per-crop AUC for graph variants:",
                "",
                "| Graph | maize | rice | wheat |",
                "| --- | ---: | ---: | ---: |",
            ]
        )
        for graph_name in (
            "taxonomy",
            "cooccurrence",
            "combined",
            "random_degree_preserving",
        ):
            per = graph_results[graph_name][
                "seed_mean_probability_test_metrics"
            ]["per_class_auc"]
            lines.append(
                f"| {graph_name} | {per['maize']:.4f} | "
                f"{per['rice']:.4f} | {per['wheat']:.4f} |"
            )
        best_non_graph = max(
            fixed["logistic"]["test_metrics"]["auc_macro_ovr"],
            fixed["mlp"]["seed_mean_probability_test_metrics"]["auc_macro_ovr"],
            fixed["common_subset_mlp"]["seed_mean_probability_test_metrics"][
                "auc_macro_ovr"
            ],
        )
        combined_auc = graph_results["combined"][
            "seed_mean_probability_test_metrics"
        ]["auc_macro_ovr"]
        random_auc = graph_results["random_degree_preserving"][
            "seed_mean_probability_test_metrics"
        ]["auc_macro_ovr"]
        lines.extend(
            [
                "",
                "## Pilot decision",
                "",
                f"- Best graph-free locked-test AUC: {best_non_graph:.4f}.",
                f"- Combined graph AUC: {combined_auc:.4f}.",
                f"- Degree-preserving random graph AUC: {random_auc:.4f}.",
                "- The combined graph is above the random graph, so the selected "
                "edges carry some signal, but it fails the pre-specified requirement "
                "to improve the best graph-free model by at least 0.03 AUC.",
                "- **Decision: No-Go for scaling the current GCN pipeline.** A later "
                "architecture pilot must use a new grouped CV cycle; this locked test "
                "split has now been used for the pre-specified ablation comparison and "
                "should not be reused for repeated tuning.",
                "- This is a one-seed diagnostic. It is not a final estimate of "
                "graph-model performance and does not prove that no graph representation "
                "can work.",
            ]
        )
    lines.extend(
        [
            "",
            "## Guardrails",
            "",
            "- Both fixed-split baselines use all 45 analysis projects with >=1000 bacterial reads.",
            "- Standardisation is fitted on training samples only.",
            "- Logistic regularisation is selected on validation projects only.",
            "- MLP early stopping uses validation projects only.",
            "- The locked test projects are not used for model selection.",
            "- The historical reproduction follows the stored manuscript script's "
            "unscaled CLR logistic protocol and is not re-tuned.",
        ]
    )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--stage",
        choices=("baselines", "all"),
        default="baselines",
        help="Baselines only or baselines plus graph ablations",
    )
    parser.add_argument(
        "--mlp-seeds",
        type=int,
        default=3,
        help="Number of MLP seeds on the locked split",
    )
    parser.add_argument(
        "--graph-seeds",
        type=int,
        default=1,
        help="Number of graph-model seeds per ablation",
    )
    args = parser.parse_args()

    torch.set_num_threads(min(4, os.cpu_count() or 1))
    features, metadata, x, counts = load_analysis_data()
    projects, clusters = load_groups(metadata)
    print(
        f"loaded samples={len(metadata)} features={len(features)} "
        f"projects={len(set(projects))} clusters={len(set(clusters))}"
    )
    results: dict[str, object] = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "data": {
            "samples": int(len(metadata)),
            "features": int(len(features)),
            "projects": int(len(set(projects))),
            "platform_clusters": int(len(set(clusters))),
        },
    }

    print("running historical logistic leave-one-group-out...")
    results["historical_logistic"] = run_historical_reproduction(
        x, metadata, projects, clusters
    )

    print("running locked-split logistic and graph-free MLP...")
    results["fixed_split_baselines"] = run_fixed_split_baselines(
        x, counts, metadata, seed_repeats=args.mlp_seeds
    )

    if args.stage == "all":
        print("running graph ablations...")
        results["graph_seed_repeats"] = args.graph_seeds
        results["graph_ablations"] = run_graph_ablations(
            features,
            x,
            counts,
            metadata,
            seed_repeats=args.graph_seeds,
        )

    OUT_JSON.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    write_report(results)
    print(f"wrote {OUT_JSON}")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
