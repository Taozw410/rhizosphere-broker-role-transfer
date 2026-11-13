#!/usr/bin/env python
"""Known-truth simulation for cross-study transport of network roles.

The same true graph is sampled repeatedly as independent studies. This asks
whether node roles are transportable when the underlying graph is identical,
before introducing any true biological difference between studies.
"""

from __future__ import annotations

import argparse
import importlib.util
import itertools
import math
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.covariance import LedoitWolf, graphical_lasso


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "out_analysis" / "broker_transfer"
SIM_DIR = BASE / "simulation"
MODEL_PATH = (
    ROOT / "论文4-多研究仿真" / "scripts" / "p4_network_benchmark.py"
)

SCENARIOS = {
    "typical_20x60": {
        "n_nodes": 60,
        "samples": 20,
        "project_sd": 0.4,
        "edge_probability": 0.08,
    },
    "higher_depth_50x60": {
        "n_nodes": 60,
        "samples": 50,
        "project_sd": 0.4,
        "edge_probability": 0.08,
    },
    "high_depth_100x60": {
        "n_nodes": 60,
        "samples": 100,
        "project_sd": 0.4,
        "edge_probability": 0.08,
    },
    "project_shift_30x60": {
        "n_nodes": 60,
        "samples": 30,
        "project_sd": 1.0,
        "edge_probability": 0.08,
    },
    "high_dimensional_30x120": {
        "n_nodes": 120,
        "samples": 30,
        "project_sd": 0.4,
        "edge_probability": 0.04,
    },
}


def load_network_module():
    spec = importlib.util.spec_from_file_location(
        "p4_network_benchmark", MODEL_PATH
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not import the Paper 4 network generator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def simulate_study(
    covariance: np.ndarray,
    baseline: np.ndarray,
    n_samples: int,
    project_sd: float,
    seed: int,
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n_nodes = covariance.shape[0]
    project_mean = baseline + rng.normal(0, project_sd, size=n_nodes)
    latent = rng.multivariate_normal(
        project_mean,
        covariance,
        size=n_samples,
    )
    latent -= latent.max(axis=1, keepdims=True)
    probability = np.exp(latent)
    probability /= probability.sum(axis=1, keepdims=True)
    depths = rng.lognormal(np.log(10000), 0.45, size=n_samples)
    counts = np.empty_like(probability, dtype=np.int64)
    for sample in range(n_samples):
        abundance_rank = probability[sample] / probability[sample].max()
        presence_probability = np.clip(
            0.58 + 0.38 * abundance_rank, 0.05, 0.97
        )
        present = rng.random(n_nodes) < presence_probability
        if not present.any():
            present[np.argmax(probability[sample])] = True
        sample_probability = probability[sample] * present
        sample_probability /= sample_probability.sum()
        counts[sample] = rng.multinomial(
            int(depths[sample]), sample_probability
        )
    return counts


def top_density_adjacency(score: np.ndarray, density: float = 0.10) -> np.ndarray:
    score = np.asarray(score, dtype=float)
    upper = np.triu_indices_from(score, k=1)
    values = score[upper]
    threshold = np.quantile(values, 1 - density)
    adjacency = np.zeros_like(score, dtype=bool)
    selected = values >= threshold
    adjacency[upper[0][selected], upper[1][selected]] = True
    adjacency = adjacency | adjacency.T
    return adjacency


def robust_z(observed: np.ndarray, null_values: np.ndarray) -> np.ndarray:
    median = np.median(null_values, axis=0)
    mad = np.median(np.abs(null_values - median), axis=0)
    scale = 1.4826 * mad
    sd = np.std(null_values, axis=0)
    scale = np.where(scale > 0, scale, sd)
    valid = np.isfinite(scale) & (scale > 0)
    safe_scale = np.where(valid, scale, 1.0)
    z = np.where(valid, (observed - median) / safe_scale, 0.0)
    return np.clip(z, -10, 10)


def safe_glasso_score(counts: np.ndarray, alpha: float = 0.12) -> np.ndarray:
    depth = counts.sum(axis=1, keepdims=True)
    log_probability = np.log(
        (counts + 0.5) / (depth + 0.5 * counts.shape[1])
    )
    transformed = log_probability - log_probability.mean(axis=1, keepdims=True)
    covariance = LedoitWolf().fit(transformed).covariance_
    _, precision = graphical_lasso(
        covariance, alpha=alpha, max_iter=2000
    )
    diagonal = np.diag(precision)
    partial = -precision / np.sqrt(
        np.maximum(diagonal[:, None] * diagonal[None, :], 1e-12)
    )
    score = np.nan_to_num(np.abs(partial))
    np.fill_diagonal(score, 0)
    return score


def estimate_roles(adjacency: np.ndarray) -> pd.DataFrame | None:
    graph = nx.from_numpy_array(adjacency)
    if graph.number_of_edges() == 0:
        return None
    components = sorted(nx.connected_components(graph), key=len, reverse=True)
    lcc_nodes = sorted(components[0])
    if len(lcc_nodes) < 10:
        return None
    graph = graph.subgraph(lcc_nodes).copy()
    degree = dict(graph.degree())
    degree_values = np.array([degree[node] for node in lcc_nodes], dtype=float)
    degree_sd = float(np.std(degree_values))
    degree_z = (
        (degree_values - degree_values.mean()) / degree_sd
        if degree_sd > 0
        else np.zeros_like(degree_values)
    )
    betweenness = nx.betweenness_centrality(
        graph, normalized=True, weight=None
    )
    observed_btw = np.array([betweenness[node] for node in lcc_nodes])
    adjacency_lcc = nx.to_numpy_array(
        graph, nodelist=lcc_nodes, weight=None
    )
    eigen = np.abs(np.linalg.eigh(adjacency_lcc)[1][:, -1])
    eigen = eigen / max(eigen.sum(), 1e-12)

    return pd.DataFrame(
        {
            "node": lcc_nodes,
            "degree_z": degree_z,
            "eigen_z": eigen,
            "betweenness_z": observed_btw,
            "lcc_fraction": len(lcc_nodes) / adjacency.shape[0],
        }
    )


def correlation(x: pd.Series, y: pd.Series) -> float:
    if len(x) < 10 or x.nunique() < 2 or y.nunique() < 2:
        return float("nan")
    return float(spearmanr(x, y).statistic)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--graphs-per-scenario", type=int, default=2)
    parser.add_argument("--studies-per-graph", type=int, default=8)
    parser.add_argument("--include-glasso", action="store_true")
    args = parser.parse_args()
    SIM_DIR.mkdir(parents=True, exist_ok=True)
    p4 = load_network_module()
    methods = {
        "clr_spearman": p4.METHODS["clr_spearman"],
        "clr_pearson": p4.METHODS["clr_pearson"],
        "sparcc_like": p4.METHODS["sparcc_like"],
    }
    if args.include_glasso:
        methods["graphical_lasso"] = safe_glasso_score
    method_names = tuple(methods)
    role_rows = []
    pair_rows = []

    for scenario_index, (scenario_name, settings) in enumerate(
        SCENARIOS.items()
    ):
        for graph_index in range(args.graphs_per_scenario):
            graph_seed = 20261100 + scenario_index * 100 + graph_index
            adjacency = p4.make_graph(
                settings["n_nodes"],
                settings["edge_probability"],
                graph_seed,
            )
            covariance = p4.graph_covariance(adjacency, graph_seed + 17)
            rng = np.random.default_rng(graph_seed + 31)
            baseline = rng.normal(0, 0.6, size=settings["n_nodes"])
            estimated = {
                method: {} for method in method_names
            }
            for study_index in range(args.studies_per_graph):
                counts = simulate_study(
                    covariance,
                    baseline,
                    settings["samples"],
                    settings["project_sd"],
                    seed=graph_seed * 1000 + study_index,
                )
                study_id = f"G{graph_index}_S{study_index}"
                for method in method_names:
                    try:
                        score = methods[method](counts)
                    except (FloatingPointError, ValueError, np.linalg.LinAlgError):
                        continue
                    network = top_density_adjacency(score, density=0.10)
                    roles = estimate_roles(network)
                    if roles is None:
                        continue
                    roles.insert(0, "study", study_id)
                    roles.insert(0, "graph", graph_index)
                    roles.insert(0, "scenario", scenario_name)
                    roles.insert(0, "method", method)
                    role_rows.append(roles)
                    estimated[method][study_id] = roles.set_index("node")
            for method in method_names:
                studies = sorted(estimated[method])
                for study_a, study_b in itertools.combinations(studies, 2):
                    table_a = estimated[method][study_a]
                    table_b = estimated[method][study_b]
                    common = table_a.index.intersection(table_b.index)
                    if len(common) < 10:
                        continue
                    row = {
                        "scenario": scenario_name,
                        "graph": graph_index,
                        "method": method,
                        "study_a": study_a,
                        "study_b": study_b,
                        "n_common": len(common),
                        "same_true_graph": True,
                    }
                    for role_name, column in (
                        ("degree", "degree_z"),
                        ("eigenvector", "eigen_z"),
                        ("betweenness", "betweenness_z"),
                    ):
                        values_a = table_a.loc[common, column]
                        values_b = table_b.loc[common, column]
                        row[f"{role_name}_rho"] = correlation(
                            values_a, values_b
                        )
                    pair_rows.append(row)
            print(
                f"{scenario_name} graph={graph_index} studies="
                f"{len(estimated[method_names[0]])}"
            )

    role_frame = pd.concat(role_rows, ignore_index=True)
    pair_frame = pd.DataFrame(pair_rows)
    role_frame.to_csv(
        SIM_DIR / "simulation_study_roles.csv",
        index=False,
        encoding="utf-8-sig",
    )
    pair_frame.to_csv(
        SIM_DIR / "simulation_transport_pairs.csv",
        index=False,
        encoding="utf-8-sig",
    )
    summary = (
        pair_frame.groupby(["scenario", "method"])
        .agg(
            pairs=("same_true_graph", "size"),
            degree_rho=("degree_rho", "mean"),
            eigenvector_rho=("eigenvector_rho", "mean"),
            betweenness_rho=("betweenness_rho", "mean"),
            betweenness_q05=("betweenness_rho", lambda x: x.quantile(0.05)),
            betweenness_q95=("betweenness_rho", lambda x: x.quantile(0.95)),
        )
        .reset_index()
    )
    summary.to_csv(
        SIM_DIR / "simulation_transport_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
