#!/usr/bin/env python
"""Empirically scaled simulation with CLR, SparCC-like, MB-like and GLasso."""

from __future__ import annotations

import importlib.util
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Lasso


ROOT = Path(r"D:\CodexWork\mic-re")
SIM_SOURCE = ROOT / "scripts" / "simulate_broker_role_transport.py"
MANIFEST = (
    ROOT
    / "论文6-broker预测"
    / "分析输出"
    / "taxon_study_role_primary_manifest_full_all.csv"
)
OUT = ROOT / "论文6-broker预测" / "分析输出" / "revision_20261113" / "simulation"

GRAPHS_PER_SCENARIO = 1
STUDIES_PER_GRAPH = 6
MIN_COMMON = 10
RANDOM_SEED = 20261113


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def empirical_scenarios(manifest: pd.DataFrame) -> dict[str, dict[str, float]]:
    eligible = manifest[manifest["status"] == "ok"].drop_duplicates("project")
    samples = eligible["n_samples"].astype(float)
    nodes = eligible["n_nodes"].astype(float)
    scenarios = {}
    for name, quantile in (
        ("empirical_q25", 0.25),
        ("empirical_median", 0.50),
        ("empirical_q75", 0.75),
        ("empirical_q95", 0.95),
    ):
        n_nodes = int(round(nodes.quantile(quantile)))
        n_samples = int(round(samples.quantile(quantile)))
        scenarios[name] = {
            "n_nodes": n_nodes,
            "samples": n_samples,
            "project_sd": 0.4,
            "edge_probability": min(0.08, 5.0 / max(n_nodes - 1, 1)),
        }
    return scenarios


def mb_like_score(counts: np.ndarray, alpha: float = 0.08) -> np.ndarray:
    depth = counts.sum(axis=1, keepdims=True)
    probability = (counts + 0.5) / (depth + 0.5 * counts.shape[1])
    transformed = np.log(probability)
    transformed -= transformed.mean(axis=1, keepdims=True)
    n_nodes = transformed.shape[1]
    score = np.zeros((n_nodes, n_nodes), dtype=float)
    for target in range(n_nodes):
        predictors = np.delete(transformed, target, axis=1)
        model = Lasso(alpha=alpha, fit_intercept=True, max_iter=5000)
        model.fit(predictors, transformed[:, target])
        score[np.arange(n_nodes) != target, target] = np.abs(model.coef_)
    score = np.maximum(score, score.T)
    np.fill_diagonal(score, 0)
    return score


def role_correlation(x: pd.Series, y: pd.Series) -> float:
    if len(x) < MIN_COMMON or x.nunique() < 2 or y.nunique() < 2:
        return float("nan")
    return float(spearmanr(x, y).statistic)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    source = load_module(SIM_SOURCE, "broker_simulation_source")
    p4 = source.load_network_module()
    manifest = pd.read_csv(MANIFEST)
    scenarios = empirical_scenarios(manifest)

    methods = {
        "clr_spearman": p4.METHODS["clr_spearman"],
        "sparcc_like": p4.METHODS["sparcc_like"],
        "mb_like": mb_like_score,
        "graphical_lasso": p4.METHODS["graphical_lasso"],
    }
    pair_rows = []
    role_rows = []
    for scenario_index, (scenario, settings) in enumerate(scenarios.items()):
        for graph_index in range(GRAPHS_PER_SCENARIO):
            graph_seed = RANDOM_SEED + scenario_index * 1000 + graph_index
            adjacency = p4.make_graph(
                settings["n_nodes"],
                settings["edge_probability"],
                graph_seed,
            )
            covariance = p4.graph_covariance(adjacency, graph_seed + 17)
            rng = np.random.default_rng(graph_seed + 31)
            baseline = rng.normal(0, 0.6, size=settings["n_nodes"])
            estimated: dict[str, dict[str, pd.DataFrame]] = {
                method: {} for method in methods
            }
            for study_index in range(STUDIES_PER_GRAPH):
                counts = source.simulate_study(
                    covariance,
                    baseline,
                    settings["samples"],
                    settings["project_sd"],
                    seed=graph_seed * 100 + study_index,
                )
                study = f"G{graph_index}_S{study_index}"
                for method, estimator in methods.items():
                    try:
                        score = estimator(counts)
                        network = source.top_density_adjacency(score, density=0.10)
                        roles = source.estimate_roles(network)
                    except Exception:
                        roles = None
                    if roles is None:
                        continue
                    roles.insert(0, "study", study)
                    roles.insert(0, "graph", graph_index)
                    roles.insert(0, "scenario", scenario)
                    roles.insert(0, "method", method)
                    role_rows.append(roles)
                    estimated[method][study] = roles.set_index("node")
            for method in methods:
                for study_a, study_b in itertools.combinations(
                    sorted(estimated[method]), 2
                ):
                    table_a = estimated[method][study_a]
                    table_b = estimated[method][study_b]
                    common = table_a.index.intersection(table_b.index)
                    if len(common) < MIN_COMMON:
                        continue
                    row = {
                        "scenario": scenario,
                        "graph": graph_index,
                        "method": method,
                        "study_a": study_a,
                        "study_b": study_b,
                        "n_common": len(common),
                    }
                    for role, column in (
                        ("degree", "degree_z"),
                        ("eigenvector", "eigen_z"),
                        ("betweenness", "betweenness_z"),
                    ):
                        row[f"{role}_rho"] = role_correlation(
                            table_a.loc[common, column],
                            table_b.loc[common, column],
                        )
                    pair_rows.append(row)
        print(f"finished {scenario}")

    roles = pd.concat(role_rows, ignore_index=True)
    pairs = pd.DataFrame(pair_rows)
    roles.to_csv(OUT / "simulation_roles_empirical_scaled.csv", index=False)
    pairs.to_csv(OUT / "simulation_pairs_empirical_scaled.csv", index=False)
    summary = (
        pairs.groupby(["scenario", "method"])
        .agg(
            pairs=("study_a", "size"),
            degree_mean=("degree_rho", "mean"),
            degree_q05=("degree_rho", lambda x: x.quantile(0.05)),
            degree_q95=("degree_rho", lambda x: x.quantile(0.95)),
            eigenvector_mean=("eigenvector_rho", "mean"),
            betweenness_mean=("betweenness_rho", "mean"),
            betweenness_q05=("betweenness_rho", lambda x: x.quantile(0.05)),
            betweenness_q95=("betweenness_rho", lambda x: x.quantile(0.95)),
        )
        .reset_index()
    )
    summary.to_csv(OUT / "simulation_summary_empirical_scaled.csv", index=False)
    eligible_studies = manifest.loc[
        manifest["status"] == "ok", ["project", "n_samples", "n_nodes"]
    ].drop_duplicates("project")
    metadata = {
        "scenarios": scenarios,
        "graphs_per_scenario": GRAPHS_PER_SCENARIO,
        "studies_per_graph": STUDIES_PER_GRAPH,
        "methods": list(methods),
        "empirical_source": "development network manifest",
        "empirical_n_samples": eligible_studies["n_samples"]
        .describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95])
        .to_dict(),
        "empirical_n_nodes": eligible_studies["n_nodes"]
        .describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95])
        .to_dict(),
    }
    (OUT / "simulation_design.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
