#!/usr/bin/env python
"""Exact project-label permutation for taxon-role transfer contrasts.

Role profiles are permuted among projects within each crop. This preserves:
- each crop's marginal role distribution;
- the observed study-pair graph;
- pair inclusion and class sizes.

It destroys the correspondence between a taxon's role in its original study
and its role in another study. The resulting null is therefore specific to
project-level transport rather than to a simple i.i.d. taxon shuffle.
"""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "out_analysis" / "broker_transfer"
ROLES = BASE / "taxon_study_role_primary_long_full_all.csv"
PAIRS = BASE / "role_transfer_full_pairs.csv"
OUT_JSON = BASE / "project_label_permutation.json"
OUT_CSV = BASE / "project_label_permutation_null.csv"
OUT_MD = BASE / "project_label_permutation.md"

ROLE_COLUMNS = {
    "degree": "degree_z",
    "eigenvector": "eig_null_z",
    "betweenness": "btw_null_z",
}


def fast_correlation(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) < 20 or np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--roles", type=Path, default=ROLES)
    parser.add_argument("--pairs", type=Path, default=PAIRS)
    parser.add_argument("--permutations", type=int, default=199)
    parser.add_argument("--seed", type=int, default=20261108)
    args = parser.parse_args()

    roles = pd.read_csv(args.roles)
    roles["betweenness_pct"] = roles.groupby(["project", "estimator"])[
        "btw_null_z"
    ].rank(pct=True)
    observed_pairs = pd.read_csv(args.pairs)
    project_info = (
        roles.groupby("project")
        .agg(crop=("crop", "first"), cluster=("cluster", "first"))
        .to_dict(orient="index")
    )
    pair_records = list(
        observed_pairs[
            ["estimator", "project_a", "project_b", "pair_class"]
        ].itertuples(index=False, name=None)
    )
    rng = np.random.default_rng(args.seed)
    null_rows = []

    for estimator, role_name in itertools.product(
        sorted(roles["estimator"].unique()),
        ROLE_COLUMNS,
    ):
        role_column = (
            "betweenness_pct"
            if role_name == "betweenness"
            else ROLE_COLUMNS[role_name]
        )
        matrix_frame = roles.loc[roles["estimator"] == estimator].pivot(
            index="feature", columns="project", values=role_column
        )
        matrix_frame = matrix_frame.rank(axis=0, method="average")
        matrix_frame = (
            matrix_frame - matrix_frame.mean(axis=0, skipna=True)
        ) / matrix_frame.std(axis=0, skipna=True)
        project_columns = [str(project) for project in matrix_frame.columns]
        project_index = {
            project: index for index, project in enumerate(project_columns)
        }
        matrix = matrix_frame.to_numpy(dtype=float)
        projects_by_crop: dict[str, list[int]] = {}
        for column_index, project in enumerate(project_columns):
            crop = project_info[project]["crop"]
            projects_by_crop.setdefault(crop, []).append(column_index)
        observed = observed_pairs.loc[
            observed_pairs["estimator"] == estimator
        ]
        pair_specs = []
        for row in observed.itertuples(index=False):
            project_a = str(row.project_a)
            project_b = str(row.project_b)
            column_a = project_index[project_a]
            column_b = project_index[project_b]
            common_rows = np.flatnonzero(
                np.isfinite(matrix[:, column_a])
                & np.isfinite(matrix[:, column_b])
            )
            if len(common_rows) < 20:
                continue
            pair_specs.append(
                (
                    row.pair_class,
                    column_a,
                    column_b,
                    common_rows,
                )
            )

        def calculate_means(donor: np.ndarray) -> dict[str, float]:
            class_values = {
                "same_platform": [],
                "same_crop": [],
                "cross_crop": [],
            }
            for pair_class_name, column_a, column_b, common_rows in pair_specs:
                values_a = matrix[common_rows, donor[column_a]]
                values_b = matrix[common_rows, donor[column_b]]
                valid = np.isfinite(values_a) & np.isfinite(values_b)
                rho = fast_correlation(values_a[valid], values_b[valid])
                if np.isfinite(rho):
                    class_values[pair_class_name].append(rho)
            return {
                pair_class: (
                    float(np.mean(values)) if values else float("nan")
                )
                for pair_class, values in class_values.items()
            }

        observed_means = calculate_means(
            np.arange(len(project_columns))
        )
        for permutation in range(args.permutations):
            donor = np.arange(len(project_columns))
            for columns in projects_by_crop.values():
                donor[np.asarray(columns)] = rng.permutation(columns)
            means = calculate_means(donor)
            null_rows.append(
                {
                    "estimator": estimator,
                    "role": role_name,
                    "permutation": permutation + 1,
                    "same_platform_mean": means["same_platform"],
                    "same_crop_mean": means["same_crop"],
                    "cross_crop_mean": means["cross_crop"],
                    "same_platform_minus_same_crop": (
                        means["same_platform"] - means["same_crop"]
                    ),
                    "same_crop_minus_cross_crop": (
                        means["same_crop"] - means["cross_crop"]
                    ),
                }
            )
        print(f"completed permutations: {estimator} / {role_name}")

    null = pd.DataFrame(null_rows)
    null.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    records = []
    for (estimator, role_name), part in null.groupby(["estimator", "role"]):
        observed_rows = observed_pairs.loc[
            observed_pairs["estimator"] == estimator
        ]
        observed_means = {
            pair_class: float(
                observed_rows.loc[
                    observed_rows["pair_class"] == pair_class,
                    f"{role_name}_rho",
                ].mean()
            )
            for pair_class in ("same_platform", "same_crop", "cross_crop")
        }
        observed_contrasts = {
            "same_platform_minus_same_crop": (
                observed_means["same_platform"]
                - observed_means["same_crop"]
            ),
            "same_crop_minus_cross_crop": (
                observed_means["same_crop"]
                - observed_means["cross_crop"]
            ),
        }
        for contrast, observed_value in observed_contrasts.items():
            null_values = part[contrast].dropna().to_numpy()
            p_value = float(
                (1 + np.sum(null_values >= observed_value))
                / (len(null_values) + 1)
            )
            records.append(
                {
                    "estimator": estimator,
                    "role": role_name,
                    "contrast": contrast,
                    "observed": observed_value,
                    "null_mean": float(np.mean(null_values)),
                    "null_q95": float(np.quantile(null_values, 0.95)),
                    "permutation_p_one_sided": p_value,
                    "n_permutations": int(len(null_values)),
                }
            )
    tests = pd.DataFrame(records)
    OUT_JSON.write_text(
        json.dumps(tests.to_dict(orient="records"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    lines = [
        "# Project-label permutation for role transfer",
        "",
        "Role profiles were permuted among projects within crop while retaining "
        "the observed study-pair graph and class sizes.",
        "",
        "| Estimator | Role | Contrast | Observed | Null mean | Null q95 | One-sided p |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for row in tests.itertuples(index=False):
        lines.append(
            f"| {row.estimator} | {row.role} | {row.contrast} | "
            f"{row.observed:.4f} | {row.null_mean:.4f} | {row.null_q95:.4f} | "
            f"{row.permutation_p_one_sided:.4f} |"
        )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT_CSV}")
    print(f"wrote {OUT_JSON}")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
