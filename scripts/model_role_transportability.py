#!/usr/bin/env python
"""Predict whether taxon-role ranks transport between two studies.

The model excludes every pair containing the held-out platform cluster from
training. Features contain study design, network estimability and composition
similarity, but never any target-study role correlation or centrality.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "out_analysis" / "broker_transfer"
PAIRS = BASE / "role_transfer_full_pairs.csv"
ROLES = BASE / "taxon_study_role_primary_long_full_all.csv"
DESIGN = ROOT / "论文3-core_hub" / "数据" / "45_project_design_covariates.csv"
COVARIATES = ROOT / "论文3-core_hub" / "数据" / "45_project_covariates.csv"
OUT_PAIR = BASE / "role_transportability_pair_features.csv"
OUT_OOF = BASE / "role_transportability_oof_predictions.csv"
OUT_METRICS = BASE / "role_transportability_model_metrics.csv"
OUT_REPORT = BASE / "role_transportability_model_report.md"
OUT_JSON = BASE / "role_transportability_model_summary.json"

ROLE_TARGETS = {
    "degree": "degree_rho",
    "eigenvector": "eigenvector_rho",
    "betweenness": "betweenness_rho",
}


def country_name(value: str) -> str:
    value = str(value or "")
    if value.startswith("China"):
        return "China"
    if value.startswith("USA"):
        return "USA"
    if value.startswith("United Kingdom"):
        return "United Kingdom"
    return value.split(":", 1)[0].split(" (", 1)[0]


def safe_spearman(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(spearmanr(x, y).statistic)


def build_features() -> tuple[pd.DataFrame, list[str]]:
    pairs = pd.read_csv(PAIRS)
    roles = pd.read_csv(ROLES)
    design = pd.read_csv(DESIGN)
    covariates = pd.read_csv(COVARIATES)

    study_network = (
        roles.groupby(["project", "estimator"], as_index=False)
        .agg(
            n_samples=("n_samples", "max"),
            n_nodes=("n_nodes", "max"),
            mean_lcc_fraction=("lcc_frac", "mean"),
            min_lcc_fraction=("lcc_frac", "min"),
        )
    )
    study = (
        covariates[
            [
                "project",
                "crop",
                "centre",
                "country",
                "lat",
                "lon",
                "system_group",
                "paper_year",
            ]
        ]
        .merge(
            design[
                [
                    "project",
                    "primer_pair",
                    "region",
                    "asv_len_mode",
                    "log10_depth",
                ]
            ],
            on="project",
            how="left",
        )
        .copy()
    )
    study["country_clean"] = study["country"].map(country_name)
    study = study.rename(
        columns={
            "centre": "centre",
            "country_clean": "country_clean",
            "lat": "lat",
            "lon": "lon",
            "system_group": "system_group",
            "paper_year": "paper_year",
            "primer_pair": "primer_pair",
            "region": "region",
            "asv_len_mode": "asv_len_mode",
            "log10_depth": "log10_depth",
        }
    )

    enriched = pairs.copy()
    for side in ("a", "b"):
        enriched = enriched.merge(
            study.add_prefix(f"{side}_"),
            left_on=f"project_{side}",
            right_on=f"{side}_project",
            how="left",
        )
        enriched = enriched.merge(
            study_network.add_prefix(f"{side}_"),
            left_on=[f"project_{side}", "estimator"],
            right_on=[f"{side}_project", f"{side}_estimator"],
            how="left",
        )

    enriched["same_crop"] = enriched["crop_a"].eq(enriched["crop_b"]).astype(int)
    enriched["same_platform"] = enriched["cluster_a"].eq(
        enriched["cluster_b"]
    ).astype(int)
    enriched["same_centre"] = enriched["a_centre"].eq(
        enriched["b_centre"]
    ).astype(int)
    enriched["same_country"] = enriched["a_country_clean"].eq(
        enriched["b_country_clean"]
    ).astype(int)
    enriched["same_system"] = enriched["a_system_group"].eq(
        enriched["b_system_group"]
    ).astype(int)
    enriched["same_primer_pair"] = enriched["a_primer_pair"].eq(
        enriched["b_primer_pair"]
    ).astype(int)
    enriched["same_region"] = enriched["a_region"].eq(
        enriched["b_region"]
    ).astype(int)
    enriched["min_samples"] = enriched[["a_n_samples", "b_n_samples"]].min(axis=1)
    enriched["max_samples"] = enriched[["a_n_samples", "b_n_samples"]].max(axis=1)
    enriched["sample_ratio"] = enriched["min_samples"] / enriched["max_samples"]
    enriched["min_nodes"] = enriched[["a_n_nodes", "b_n_nodes"]].min(axis=1)
    enriched["max_nodes"] = enriched[["a_n_nodes", "b_n_nodes"]].max(axis=1)
    enriched["node_ratio"] = enriched["min_nodes"] / enriched["max_nodes"]
    enriched["samples_per_node_a"] = (
        enriched["a_n_samples"] / enriched["a_n_nodes"]
    )
    enriched["samples_per_node_b"] = (
        enriched["b_n_samples"] / enriched["b_n_nodes"]
    )
    enriched["mean_lcc_fraction"] = enriched[
        ["a_mean_lcc_fraction", "b_mean_lcc_fraction"]
    ].mean(axis=1)
    enriched["year_gap"] = (
        pd.to_numeric(enriched["a_paper_year"], errors="coerce")
        - pd.to_numeric(enriched["b_paper_year"], errors="coerce")
    ).abs()
    lat_a = pd.to_numeric(enriched["a_lat"], errors="coerce")
    lon_a = pd.to_numeric(enriched["a_lon"], errors="coerce")
    lat_b = pd.to_numeric(enriched["b_lat"], errors="coerce")
    lon_b = pd.to_numeric(enriched["b_lon"], errors="coerce")
    enriched["coordinate_distance"] = np.sqrt(
        ((lat_a - lat_b) * 111.0) ** 2
        + ((lon_a - lon_b) * 111.0 * np.cos(np.deg2rad((lat_a + lat_b) / 2))) ** 2
    )
    enriched["n_common_log"] = np.log1p(enriched["n_common_taxa"])
    enriched["composition_abs"] = enriched["composition_rho"].abs()

    estimator_dummies = pd.get_dummies(
        enriched["estimator"], prefix="estimator", dtype=int
    )
    enriched = pd.concat([enriched, estimator_dummies], axis=1)
    feature_columns = [
        "n_common_log",
        "composition_rho",
        "composition_abs",
        "same_crop",
        "same_platform",
        "same_centre",
        "same_country",
        "same_system",
        "same_primer_pair",
        "same_region",
        "min_samples",
        "max_samples",
        "sample_ratio",
        "min_nodes",
        "max_nodes",
        "node_ratio",
        "samples_per_node_a",
        "samples_per_node_b",
        "mean_lcc_fraction",
        "year_gap",
        "coordinate_distance",
    ] + sorted(estimator_dummies.columns)
    enriched.to_csv(OUT_PAIR, index=False, encoding="utf-8-sig")
    return enriched, feature_columns


def leave_cluster_out(
    frame: pd.DataFrame,
    feature_columns: list[str],
    target: str,
    estimator_name: str,
) -> pd.DataFrame:
    usable = frame.loc[frame[target].notna()].copy()
    clusters = sorted(set(usable["cluster_a"]).union(usable["cluster_b"]))
    prediction_rows = []
    for cluster in clusters:
        test = usable.loc[
            usable["cluster_a"].eq(cluster) | usable["cluster_b"].eq(cluster)
        ].copy()
        train = usable.loc[
            ~usable["cluster_a"].eq(cluster)
            & ~usable["cluster_b"].eq(cluster)
        ].copy()
        if len(test) == 0 or len(train) < 40:
            continue
        if estimator_name == "ridge":
            model = Pipeline(
                [
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scale", StandardScaler()),
                    ("model", RidgeCV(alphas=np.logspace(-2, 3, 20))),
                ]
            )
        else:
            model = Pipeline(
                [
                    ("imputer", SimpleImputer(strategy="median")),
                    (
                        "model",
                        RandomForestRegressor(
                            n_estimators=400,
                            min_samples_leaf=8,
                            max_features=0.7,
                            random_state=20261104,
                            n_jobs=-1,
                        ),
                    ),
                ]
            )
        model.fit(train[feature_columns], train[target])
        test["prediction"] = model.predict(test[feature_columns])
        test["heldout_cluster"] = cluster
        prediction_rows.append(
            test[
                [
                    "estimator",
                    "project_a",
                    "project_b",
                    "cluster_a",
                    "cluster_b",
                    "pair_class",
                    target,
                    "prediction",
                    "heldout_cluster",
                ]
            ]
        )
    if not prediction_rows:
        return pd.DataFrame()
    predictions = pd.concat(prediction_rows, ignore_index=True)
    # Each pair can be tested once from either endpoint. Average those
    # predictions without using the observed target.
    predictions = (
        predictions.groupby(
            ["estimator", "project_a", "project_b", "pair_class"],
            as_index=False,
        )
        .agg(
            observed=(target, "first"),
            prediction=("prediction", "mean"),
            n_heldout_folds=("prediction", "size"),
        )
    )
    predictions["model"] = estimator_name
    predictions["role"] = target.removesuffix("_rho")
    return predictions


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prefix", default="role_transportability")
    args = parser.parse_args()
    frame, feature_columns = build_features()
    oof_frames = []
    metrics = []
    for role_name, target in ROLE_TARGETS.items():
        for model_name in ("ridge", "random_forest"):
            predictions = leave_cluster_out(
                frame,
                feature_columns,
                target,
                model_name,
            )
            if predictions.empty:
                continue
            oof_frames.append(predictions)
            metrics.append(
                {
                    "role": role_name,
                    "model": model_name,
                    "n_predictions": len(predictions),
                    "r2": float(
                        r2_score(predictions["observed"], predictions["prediction"])
                    ),
                    "mae": float(
                        mean_absolute_error(
                            predictions["observed"], predictions["prediction"]
                        )
                    ),
                    "spearman": safe_spearman(
                        predictions["observed"].to_numpy(),
                        predictions["prediction"].to_numpy(),
                    ),
                }
            )
    oof = pd.concat(oof_frames, ignore_index=True)
    metrics_frame = pd.DataFrame(metrics)
    oof.to_csv(OUT_OOF, index=False, encoding="utf-8-sig")
    metrics_frame.to_csv(OUT_METRICS, index=False, encoding="utf-8-sig")

    lines = [
        "# Role-transportability model",
        "",
        "The response is the observed taxon-rank transfer correlation. All "
        "predictors are available before inspecting the target-study role. "
        "Every platform cluster is held out together with every pair touching "
        "that cluster.",
        "",
        "| Role | Model | Predictions | R2 | MAE | Spearman |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for row in metrics_frame.itertuples(index=False):
        lines.append(
            f"| {row.role} | {row.model} | {row.n_predictions} | "
            f"{row.r2:.4f} | {row.mae:.4f} | {row.spearman:.4f} |"
        )
    lines.extend(
        [
            "",
            "## Decision rule",
            "",
            "A practically useful comparability score requires positive OOF "
            "R2 and a positive predicted-versus-observed rank correlation. "
            "A score that predicts no role transfer cannot justify a new "
            "broker candidate ranking.",
        ]
    )
    OUT_REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    OUT_JSON.write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(metrics_frame.to_string(index=False))
    print(f"wrote {OUT_REPORT}")


if __name__ == "__main__":
    main()
