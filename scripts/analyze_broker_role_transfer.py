#!/usr/bin/env python
"""Stage 1: test whether taxon roles transfer across studies.

The primary role is the within-study percentile of degree-preserving-null
betweenness z. Degree z and eigenvector-null z are secondary roles. For every
study pair, correlations are computed on taxa that are estimable in both
networks. Abundance-adjusted partial Spearman correlations are reported as a
composition-control sensitivity analysis.
"""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROLE_FILE = (
    ROOT
    / "out_analysis"
    / "broker_transfer"
    / "taxon_study_role_primary_long_fast_all.csv"
)
FEATURE_MATRIX = ROOT / "out_analysis" / "feature_matrix.csv"
ROLE_COLUMNS = {
    "degree": "degree_z",
    "eigenvector": "eig_null_z",
    "betweenness": "btw_null_z",
}


def partial_spearman(
    x: np.ndarray,
    y: np.ndarray,
    covariates: list[np.ndarray],
) -> float:
    rx = rankdata(x)
    ry = rankdata(y)
    design = np.column_stack(
        [np.ones(len(x))]
        + [rankdata(covariate) for covariate in covariates]
    )
    beta_x = np.linalg.lstsq(design, rx, rcond=None)[0]
    beta_y = np.linalg.lstsq(design, ry, rcond=None)[0]
    residual_x = rx - design @ beta_x
    residual_y = ry - design @ beta_y
    if np.std(residual_x) == 0 or np.std(residual_y) == 0:
        return float("nan")
    return float(np.corrcoef(residual_x, residual_y)[0, 1])


def safe_spearman(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) < 10 or np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(spearmanr(x, y).statistic)


def load_project_abundance() -> pd.DataFrame:
    frame = pd.read_csv(FEATURE_MATRIX)
    frame = frame.loc[frame["all_reads"] >= 5000].copy()
    genus_features = [c for c in frame.columns if c.startswith("g__")]
    records = []
    for project, part in frame.groupby("project"):
        counts = part[genus_features].to_numpy(dtype=float)
        abundance = counts.mean(axis=0)
        total = abundance.sum()
        if total > 0:
            abundance = abundance / total
        records.append(
            pd.Series(
                abundance,
                index=genus_features,
                name=project,
            )
        )
    return pd.DataFrame(records)


def pair_class(cluster_a: str, cluster_b: str, crop_a: str, crop_b: str) -> str:
    if cluster_a == cluster_b:
        return "same_platform"
    if crop_a == crop_b:
        return "same_crop"
    return "cross_crop"


def permutation_p(
    x: np.ndarray,
    y: np.ndarray,
    observed: float,
    n_permutations: int = 199,
    seed: int = 20261104,
) -> float:
    if not np.isfinite(observed):
        return float("nan")
    rng = np.random.default_rng(seed)
    rx = rankdata(x)
    ry = rankdata(y)
    rx = (rx - rx.mean()) / rx.std()
    ry = (ry - ry.mean()) / ry.std()
    exceedances = 0
    for _ in range(n_permutations):
        value = float(np.mean(rx * rng.permutation(ry)))
        if abs(value) >= abs(observed):
            exceedances += 1
    return float((exceedances + 1) / (n_permutations + 1))


def subset_mean_p_value(
    reference: np.ndarray,
    observed_mean: float,
    subset_size: int,
    seed: int,
    n_random: int = 10000,
) -> float:
    values = reference[np.isfinite(reference)]
    if len(values) < subset_size or not np.isfinite(observed_mean):
        return float("nan")
    rng = np.random.default_rng(seed)
    random_means = np.array(
        [
            rng.choice(values, size=subset_size, replace=False).mean()
            for _ in range(n_random)
        ]
    )
    return float((1 + np.sum(random_means >= observed_mean)) / (n_random + 1))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--role-file", type=Path, default=DEFAULT_ROLE_FILE)
    parser.add_argument("--prefix", default="role_transfer")
    args = parser.parse_args()
    output_dir = ROOT / "out_analysis" / "broker_transfer"
    pair_out = output_dir / f"{args.prefix}_pairs.csv"
    summary_out = output_dir / f"{args.prefix}_summary.csv"
    json_out = output_dir / f"{args.prefix}_summary.json"
    md_out = output_dir / f"{args.prefix}_report.md"

    roles = pd.read_csv(args.role_file)
    roles = roles.loc[roles["n_null"] >= 5].copy()
    roles["btw_percentile"] = roles.groupby(["project", "estimator"])[
        "btw_null_z"
    ].rank(pct=True)
    roles["broker_top20"] = roles["btw_percentile"] >= 0.80

    abundance = load_project_abundance()
    project_info = (
        roles.groupby("project")
        .agg(crop=("crop", "first"), cluster=("cluster", "first"))
        .to_dict(orient="index")
    )
    projects = sorted(project_info)
    pair_rows = []

    for estimator, estimator_roles in roles.groupby("estimator"):
        role_wide = {}
        for role_name, role_column in {
            "degree": "degree_z",
            "eigenvector": "eig_null_z",
            "betweenness": "btw_percentile",
        }.items():
            role_wide[role_name] = estimator_roles.pivot(
                index="feature", columns="project", values=role_column
            )
        for project_a, project_b in itertools.combinations(projects, 2):
            if project_a not in role_wide["degree"].columns:
                continue
            if project_b not in role_wide["degree"].columns:
                continue
            common = role_wide["degree"].index[
                role_wide["degree"][project_a].notna()
                & role_wide["degree"][project_b].notna()
            ]
            common = common.intersection(
                role_wide["betweenness"].index[
                    role_wide["betweenness"][project_a].notna()
                    & role_wide["betweenness"][project_b].notna()
                ]
            )
            if len(common) < 20:
                continue

            abundance_a = abundance.loc[project_a].reindex(common).to_numpy()
            abundance_b = abundance.loc[project_b].reindex(common).to_numpy()
            composition_rho = safe_spearman(abundance_a, abundance_b)
            info_a = project_info[project_a]
            info_b = project_info[project_b]
            row = {
                "estimator": estimator,
                "project_a": project_a,
                "project_b": project_b,
                "crop_a": info_a["crop"],
                "crop_b": info_b["crop"],
                "cluster_a": info_a["cluster"],
                "cluster_b": info_b["cluster"],
                "pair_class": pair_class(
                    info_a["cluster"],
                    info_b["cluster"],
                    info_a["crop"],
                    info_b["crop"],
                ),
                "n_common_taxa": len(common),
                "composition_rho": composition_rho,
            }
            for role_name in ("degree", "eigenvector", "betweenness"):
                values_a = role_wide[role_name].loc[common, project_a].to_numpy()
                values_b = role_wide[role_name].loc[common, project_b].to_numpy()
                rho = safe_spearman(values_a, values_b)
                row[f"{role_name}_rho"] = rho
                row[f"{role_name}_partial_rho"] = partial_spearman(
                    values_a,
                    values_b,
                    [abundance_a, abundance_b],
                )
                if role_name == "betweenness":
                    top_a = set(common[values_a >= np.quantile(values_a, 0.80)])
                    top_b = set(common[values_b >= np.quantile(values_b, 0.80)])
                    row["broker_top20_jaccard"] = (
                        len(top_a & top_b) / max(len(top_a | top_b), 1)
                    )
                    row["betweenness_permutation_p"] = permutation_p(
                        values_a,
                        values_b,
                        rho,
                        seed=20261104 + len(pair_rows),
                    )
            pair_rows.append(row)

    pairs = pd.DataFrame(pair_rows)
    pairs.to_csv(pair_out, index=False, encoding="utf-8-sig")

    summary_rows = []
    for estimator, part in pairs.groupby("estimator"):
        for pair_name, pair_part in part.groupby("pair_class"):
            for role_name in ("degree", "eigenvector", "betweenness"):
                values = pair_part[f"{role_name}_rho"].dropna()
                partial_values = pair_part[
                    f"{role_name}_partial_rho"
                ].dropna()
                summary_rows.append(
                    {
                        "estimator": estimator,
                        "pair_class": pair_name,
                        "role": role_name,
                        "n_pairs": int(len(values)),
                        "mean_rho": float(values.mean()),
                        "median_rho": float(values.median()),
                        "q05_rho": float(values.quantile(0.05)),
                        "q95_rho": float(values.quantile(0.95)),
                        "mean_partial_rho": float(partial_values.mean()),
                        "median_partial_rho": float(partial_values.median()),
                    }
                )
    summary = pd.DataFrame(summary_rows)
    summary.to_csv(summary_out, index=False, encoding="utf-8-sig")

    class_tests = {}
    for estimator, role in itertools.product(
        pairs["estimator"].unique(),
        ("degree", "eigenvector", "betweenness"),
    ):
        part = pairs.loc[pairs["estimator"] == estimator]
        same_platform = part.loc[
            part["pair_class"] == "same_platform", f"{role}_rho"
        ].dropna()
        same_crop = part.loc[
            part["pair_class"] == "same_crop", f"{role}_rho"
        ].dropna()
        cross_crop = part.loc[
            part["pair_class"] == "cross_crop", f"{role}_rho"
        ].dropna()
        class_tests[f"{estimator}:{role}"] = {
            "same_platform_mean": float(same_platform.mean()),
            "same_crop_mean": float(same_crop.mean()),
            "cross_crop_mean": float(cross_crop.mean()),
            "same_platform_vs_same_crop_p": subset_mean_p_value(
                same_crop.to_numpy(),
                float(same_platform.mean()),
                len(same_platform),
                seed=20261104,
            ),
            "same_crop_minus_cross_crop": float(
                same_crop.mean() - cross_crop.mean()
            ),
        }

    result = {
        "data": {
            "studies": int(roles["project"].nunique()),
            "taxa": int(roles["feature"].nunique()),
            "role_rows": int(len(roles)),
            "pairs_by_estimator_class": {
                f"{estimator}:{pair_class_name}": int(count)
                for (estimator, pair_class_name), count in (
                    pairs.groupby(["estimator", "pair_class"]).size().items()
                )
            },
        },
        "class_tests": class_tests,
        "overall_mediation": {
            "composition_vs_betweenness_rho": float(
                pairs[["composition_rho", "betweenness_rho"]]
                .dropna()
                .corr(method="spearman")
                .iloc[0, 1]
            )
        },
    }
    json_out.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    lines = [
        "# Cross-study transfer of taxon network roles",
        "",
        "## Data",
        "",
        f"- Studies: {result['data']['studies']}",
        f"- Taxa with at least one estimable role: {result['data']['taxa']}",
        f"- Estimator-specific role rows: {result['data']['role_rows']}",
        "- Primary role: within-study percentile of degree-preserving-null "
        "betweenness z.",
        "",
        "## Role transfer by pair class",
        "",
        "| Estimator | Pair class | Role | Pairs | Mean rho | Median rho | Mean partial rho |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for row in summary.itertuples(index=False):
        lines.append(
            f"| {row.estimator} | {row.pair_class} | {row.role} | "
            f"{row.n_pairs} | {row.mean_rho:.4f} | {row.median_rho:.4f} | "
            f"{row.mean_partial_rho:.4f} |"
        )
    lines.extend(
        [
            "",
            "## Preliminary class tests",
            "",
            "| Estimator | Role | Same platform | Same crop | Cross crop | "
            "Same-platform subset p |",
            "| --- | --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for key, values in class_tests.items():
        estimator, role = key.split(":", 1)
        lines.append(
            f"| {estimator} | {role} | {values['same_platform_mean']:.4f} | "
            f"{values['same_crop_mean']:.4f} | {values['cross_crop_mean']:.4f} | "
            f"{values['same_platform_vs_same_crop_p']:.4f} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation guardrails",
            "",
            "- Pair rows are not independent; class p-values are preliminary "
            "subset tests and require project-level permutation/bootstrap.",
            "- Composition adjustment uses both projects' taxon abundance ranks.",
            "- A positive same-platform value alone does not establish transfer; "
            "the same-crop and cross-crop contrasts are primary.",
            "- This analysis is a gate: do not tune a GNN unless role transfer "
            "exceeds the taxon-label null and survives composition adjustment.",
        ]
    )
    md_out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {pair_out}")
    print(f"wrote {summary_out}")
    print(f"wrote {json_out}")
    print(f"wrote {md_out}")


if __name__ == "__main__":
    main()
