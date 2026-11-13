#!/usr/bin/env python
"""Project-block bootstrap and sensitivity analysis for role transfer."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "out_analysis" / "broker_transfer"
STABLE = ROOT / "论文3-core_hub" / "分析输出" / "stable_broker_taxa.csv"

ROLE_NAMES = ("degree", "eigenvector", "betweenness")


def project_bootstrap_means(
    pairs: pd.DataFrame,
    projects: list[str],
    role_column: str,
    n_boot: int = 2000,
    seed: int = 20261104,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    project_index = {project: index for index, project in enumerate(projects)}
    class_values = {}
    for pair_class in ("same_platform", "same_crop", "cross_crop"):
        subset = pairs.loc[
            (pairs["pair_class"] == pair_class)
            & pairs[role_column].notna()
        ]
        if subset.empty:
            class_values[pair_class] = np.array([])
            continue
        a = subset["project_a"].map(project_index).to_numpy()
        b = subset["project_b"].map(project_index).to_numpy()
        values = subset[role_column].to_numpy()
        replicates = np.empty(n_boot)
        for repeat in range(n_boot):
            counts = rng.multinomial(
                len(projects), np.full(len(projects), 1 / len(projects))
            )
            weights = counts[a] * counts[b]
            if weights.sum() > 0:
                replicates[repeat] = np.average(values, weights=weights)
            else:
                replicates[repeat] = np.nan
        class_values[pair_class] = replicates

    records = []
    observed_means = pairs.groupby("pair_class")[role_column].mean()
    for pair_class, replicates in class_values.items():
        finite = replicates[np.isfinite(replicates)]
        if not len(finite):
            continue
        records.append(
            {
                "pair_class": pair_class,
                "observed_mean": float(observed_means.get(pair_class, np.nan)),
                "bootstrap_ci_low": float(np.percentile(finite, 2.5)),
                "bootstrap_ci_high": float(np.percentile(finite, 97.5)),
                "bootstrap_n": int(len(finite)),
            }
        )
    return pd.DataFrame(records)


def weighted_class_differences(
    pairs: pd.DataFrame,
    projects: list[str],
    role_column: str,
    n_boot: int = 2000,
    seed: int = 20261105,
) -> dict[str, tuple[float, float, float]]:
    rng = np.random.default_rng(seed)
    project_index = {project: index for index, project in enumerate(projects)}
    usable = pairs.loc[pairs[role_column].notna()].copy()
    a = usable["project_a"].map(project_index).to_numpy()
    b = usable["project_b"].map(project_index).to_numpy()
    class_code = usable["pair_class"].map(
        {"same_platform": 0, "same_crop": 1, "cross_crop": 2}
    ).to_numpy()
    values = usable[role_column].to_numpy()
    observed = {
        code: values[class_code == code].mean()
        for code in (0, 1, 2)
    }
    contrasts = {
        "same_platform_minus_same_crop": (
            observed[0] - observed[1],
            np.empty(n_boot),
        ),
        "same_crop_minus_cross_crop": (observed[1] - observed[2], np.empty(n_boot)),
    }
    for repeat in range(n_boot):
        counts = rng.multinomial(
            len(projects), np.full(len(projects), 1 / len(projects))
        )
        weights = counts[a] * counts[b]
        means = {}
        for code in (0, 1, 2):
            mask = class_code == code
            means[code] = (
                np.average(values[mask], weights=weights[mask])
                if weights[mask].sum() > 0
                else np.nan
            )
        contrasts["same_platform_minus_same_crop"][1][repeat] = (
            means[0] - means[1]
        )
        contrasts["same_crop_minus_cross_crop"][1][repeat] = (
            means[1] - means[2]
        )
    output = {}
    for name, (estimate, replicates) in contrasts.items():
        finite = replicates[np.isfinite(replicates)]
        output[name] = (
            float(estimate),
            float(np.percentile(finite, 2.5)),
            float(np.percentile(finite, 97.5)),
        )
    return output


def random_subset_p(
    reference: np.ndarray,
    observed: float,
    subset_size: int,
    n_random: int = 20000,
    seed: int = 20261106,
) -> float:
    rng = np.random.default_rng(seed)
    reference = reference[np.isfinite(reference)]
    if not len(reference) or subset_size > len(reference):
        return float("nan")
    means = np.array(
        [
            rng.choice(reference, subset_size, replace=False).mean()
            for _ in range(n_random)
        ]
    )
    return float((1 + np.sum(means >= observed)) / (n_random + 1))


def candidate_enrichment(
    roles_path: Path,
    output_path: Path,
) -> tuple[pd.DataFrame, dict[str, float]]:
    roles = pd.read_csv(roles_path)
    stable = pd.read_csv(STABLE)
    candidates = set(
        stable.loc[
            stable["candidate_stable_broker"].astype(str).str.upper() == "TRUE",
            "feature",
        ]
    )
    roles["btw_percentile"] = roles.groupby(["project", "estimator"])[
        "btw_null_z"
    ].rank(pct=True)
    roles["candidate"] = roles["feature"].isin(candidates)
    records = []
    rng = np.random.default_rng(20261107)
    for (project, estimator), part in roles.groupby(["project", "estimator"]):
        candidate_values = part.loc[part["candidate"], "btw_percentile"]
        if candidate_values.empty:
            continue
        records.append(
            {
                "project": project,
                "estimator": estimator,
                "n_candidate_taxa": int(len(candidate_values)),
                "candidate_mean_percentile": float(candidate_values.mean()),
                "noncandidate_mean_percentile": float(
                    part.loc[~part["candidate"], "btw_percentile"].mean()
                ),
                "difference": float(
                    candidate_values.mean()
                    - part.loc[~part["candidate"], "btw_percentile"].mean()
                ),
            }
        )
    table = pd.DataFrame(records)
    table.to_csv(output_path, index=False, encoding="utf-8-sig")
    # Block bootstrap by project.
    per_project = table.groupby("project")["difference"].mean()
    values = per_project.to_numpy()
    replicates = np.array(
        [
            rng.choice(values, len(values), replace=True).mean()
            for _ in range(2000)
        ]
    )
    summary = {
        "n_project_estimator_observations": int(len(table)),
        "shared_project_observations": int(len(per_project)),
        "mean_difference": float(values.mean()),
        "project_bootstrap_ci_low": float(np.percentile(replicates, 2.5)),
        "project_bootstrap_ci_high": float(np.percentile(replicates, 97.5)),
    }
    return table, summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--pairs",
        type=Path,
        default=BASE / "role_transfer_pairs.csv",
    )
    parser.add_argument(
        "--roles",
        type=Path,
        default=BASE / "taxon_study_role_primary_long_fast_all.csv",
    )
    parser.add_argument("--prefix", default="role_transfer")
    args = parser.parse_args()
    boot_out = BASE / f"{args.prefix}_project_bootstrap.csv"
    contrast_out = BASE / f"{args.prefix}_class_contrasts.csv"
    leave_out = BASE / f"{args.prefix}_leave_one_platform_pair.csv"
    candidate_out = BASE / f"stable_broker_heldout_enrichment_{args.prefix}.csv"
    summary_out = BASE / f"{args.prefix}_uncertainty_summary.json"
    report_out = BASE / f"{args.prefix}_uncertainty_report.md"

    pairs = pd.read_csv(args.pairs)
    projects = sorted(
        set(pairs["project_a"]).union(set(pairs["project_b"]))
    )

    boot_rows = []
    contrast_rows = []
    leave_rows = []
    primary_tests = []

    for estimator in sorted(pairs["estimator"].unique()):
        estimator_pairs = pairs.loc[pairs["estimator"] == estimator].copy()
        for role_name in ROLE_NAMES:
            role_column = f"{role_name}_rho"
            bootstrap = project_bootstrap_means(
                estimator_pairs,
                projects,
                role_column,
                seed=20261104,
            )
            bootstrap.insert(0, "role", role_name)
            bootstrap.insert(0, "estimator", estimator)
            boot_rows.append(bootstrap)

            differences = weighted_class_differences(
                estimator_pairs,
                projects,
                role_column,
                seed=20261105,
            )
            for contrast, (estimate, ci_low, ci_high) in differences.items():
                contrast_rows.append(
                    {
                        "estimator": estimator,
                        "role": role_name,
                        "contrast": contrast,
                        "estimate": estimate,
                        "project_bootstrap_ci_low": ci_low,
                        "project_bootstrap_ci_high": ci_high,
                    }
                )
            same_platform = estimator_pairs.loc[
                estimator_pairs["pair_class"] == "same_platform",
                role_column,
            ].dropna()
            same_crop = estimator_pairs.loc[
                estimator_pairs["pair_class"] == "same_crop",
                role_column,
            ].dropna()
            subset_p = random_subset_p(
                same_crop.to_numpy(),
                float(same_platform.mean()),
                len(same_platform),
                seed=20261106,
            )
            primary_tests.append(
                {
                    "estimator": estimator,
                    "role": role_name,
                    "same_platform_mean": float(same_platform.mean()),
                    "same_crop_mean": float(same_crop.mean()),
                    "same_platform_vs_same_crop_subset_p": subset_p,
                }
            )

            platform_pairs = estimator_pairs.loc[
                estimator_pairs["pair_class"] == "same_platform"
            ].reset_index(drop=True)
            for index, row in platform_pairs.iterrows():
                remaining = platform_pairs.drop(index=index)
                leave_rows.append(
                    {
                        "estimator": estimator,
                        "role": role_name,
                        "excluded_pair": (
                            f"{row['project_a']}__{row['project_b']}"
                        ),
                        "remaining_mean": float(
                            remaining[role_column].mean()
                        ),
                    }
                )

    bootstrap_frame = pd.concat(boot_rows, ignore_index=True)
    bootstrap_frame.to_csv(boot_out, index=False, encoding="utf-8-sig")
    contrast_frame = pd.DataFrame(contrast_rows)
    contrast_frame.to_csv(contrast_out, index=False, encoding="utf-8-sig")
    leave_frame = pd.DataFrame(leave_rows)
    leave_frame.to_csv(leave_out, index=False, encoding="utf-8-sig")
    candidate_frame, candidate_summary = candidate_enrichment(
        args.roles, candidate_out
    )

    top20 = (
        pairs.groupby(["estimator", "pair_class"])["broker_top20_jaccard"]
        .agg(["count", "mean", "median"])
        .reset_index()
    )
    summary = {
        "n_pairs": int(len(pairs)),
        "n_projects": int(len(projects)),
        "primary_tests": primary_tests,
        "candidate_enrichment": candidate_summary,
        "top20_broker_jaccard": top20.to_dict(orient="records"),
    }
    summary_out.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    lines = [
        "# Project-block uncertainty analysis for role transfer",
        "",
        "## Class means with project-block bootstrap",
        "",
        "| Estimator | Role | Pair class | Mean | 95% CI |",
        "| --- | --- | --- | ---: | --- |",
    ]
    for row in bootstrap_frame.itertuples(index=False):
        lines.append(
            f"| {row.estimator} | {row.role} | {row.pair_class} | "
            f"{row.observed_mean:.4f} | "
            f"{row.bootstrap_ci_low:.4f}-{row.bootstrap_ci_high:.4f} |"
        )
    lines.extend(
        [
            "",
            "## Class contrasts",
            "",
            "| Estimator | Role | Contrast | Estimate | 95% CI |",
            "| --- | --- | --- | ---: | --- |",
        ]
    )
    for row in contrast_frame.itertuples(index=False):
        lines.append(
            f"| {row.estimator} | {row.role} | {row.contrast} | "
            f"{row.estimate:.4f} | "
            f"{row.project_bootstrap_ci_low:.4f}-"
            f"{row.project_bootstrap_ci_high:.4f} |"
        )
    lines.extend(
        [
            "",
            "## Top-20% broker overlap",
            "",
            "| Estimator | Pair class | Pairs | Mean Jaccard | Median |",
            "| --- | --- | ---: | ---: | ---: |",
        ]
    )
    for row in top20.itertuples(index=False):
        lines.append(
            f"| {row.estimator} | {row.pair_class} | {row.count} | "
            f"{row.mean:.4f} | {row.median:.4f} |"
        )
    lines.extend(
        [
            "",
            "## Candidate stable-broker enrichment",
            "",
            f"- Project-estimator observations: "
            f"{candidate_summary['n_project_estimator_observations']}",
            f"- Mean candidate minus noncandidate percentile: "
            f"{candidate_summary['mean_difference']:.4f}",
            f"- Project-bootstrap 95% CI: "
            f"{candidate_summary['project_bootstrap_ci_low']:.4f}-"
            f"{candidate_summary['project_bootstrap_ci_high']:.4f}",
            "",
            "Pair rows are resampled through project weights, so studies shared "
            "by multiple pairs remain the independent block. These intervals "
            "quantify precision; they do not turn pair reuse into independent "
            "replicates.",
        ]
    )
    report_out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {boot_out}")
    print(f"wrote {contrast_out}")
    print(f"wrote {leave_out}")
    print(f"wrote {candidate_out}")
    print(f"wrote {report_out}")


if __name__ == "__main__":
    main()
