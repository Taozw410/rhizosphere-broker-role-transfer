#!/usr/bin/env python
"""Equivalence, precision and pair-diagnostic analyses for reviewer revision."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import hypergeom


ROOT = Path(r"D:\CodexWork\mic-re")
DEV = ROOT / "论文6-broker预测" / "分析输出"
EXT = ROOT / "论文6-broker预测" / "路线C外部队列" / "08_external_validation"
OUT = DEV / "revision_20261113"

ROLES = ("degree", "eigenvector", "betweenness")
SESOI_RHO = 0.10
N_BOOT = 4000
RANDOM_SEED = 20261113


def weighted_bootstrap(
    frame: pd.DataFrame,
    value_column: str,
    rng: np.random.Generator,
) -> dict[str, float]:
    projects = sorted(
        set(frame["project_a"].astype(str)) | set(frame["project_b"].astype(str))
    )
    values = frame[value_column].to_numpy(float)
    weights_a = frame["project_a"].astype(str).to_numpy()
    weights_b = frame["project_b"].astype(str).to_numpy()
    estimates = []
    for _ in range(N_BOOT):
        sample = rng.choice(projects, size=len(projects), replace=True)
        counts = pd.Series(sample).value_counts().to_dict()
        pair_weights = np.array(
            [counts.get(a, 0) * counts.get(b, 0) for a, b in zip(weights_a, weights_b)],
            dtype=float,
        )
        okay = np.isfinite(values) & (pair_weights > 0)
        if okay.any():
            estimates.append(
                float(np.average(values[okay], weights=pair_weights[okay]))
            )
    estimates = np.asarray(estimates, dtype=float)
    return {
        "bootstrap_n": len(estimates),
        "bootstrap_sd": float(np.std(estimates, ddof=1)),
        "ci90_low": float(np.quantile(estimates, 0.05)),
        "ci90_high": float(np.quantile(estimates, 0.95)),
        "ci95_low": float(np.quantile(estimates, 0.025)),
        "ci95_high": float(np.quantile(estimates, 0.975)),
    }


def random_jaccard_moments(n_items: int, fraction: float = 0.20) -> tuple[float, float]:
    subset_size = max(2, int(round(n_items * fraction)))
    if subset_size >= n_items:
        return 1.0, 0.0
    intersection_low = max(0, 2 * subset_size - n_items)
    intersection_high = subset_size
    probabilities = hypergeom.pmf(
        np.arange(intersection_low, intersection_high + 1),
        n_items,
        subset_size,
        subset_size,
    )
    intersections = np.arange(intersection_low, intersection_high + 1)
    jaccard = intersections / (2 * subset_size - intersections)
    mean = float(np.dot(probabilities, jaccard))
    variance = float(np.dot(probabilities, (jaccard - mean) ** 2))
    return mean, variance


def summarize_frame(
    frame: pd.DataFrame,
    cohort: str,
    group_column: str,
    rng: np.random.Generator,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    correlation_rows = []
    taxa_rows = []
    jaccard_rows = []
    for (group, estimator), part in frame.groupby([group_column, "estimator"]):
        taxa_rows.append(
            {
                "cohort": cohort,
                "group": group,
                "estimator": estimator,
                "pairs": len(part),
                "common_taxa_mean": part["n_common_taxa"].mean(),
                "common_taxa_q05": part["n_common_taxa"].quantile(0.05),
                "common_taxa_median": part["n_common_taxa"].median(),
                "common_taxa_q95": part["n_common_taxa"].quantile(0.95),
            }
        )
        for role in ROLES:
            value_column = f"{role}_rho"
            if value_column not in part:
                continue
            values = part[value_column].dropna()
            weights = part.loc[values.index, "n_common_taxa"].to_numpy(float)
            bootstrap = weighted_bootstrap(part, value_column, rng)
            precision_mde = 2.8 * bootstrap["bootstrap_sd"]
            equivalent = (
                bootstrap["ci90_low"] > -SESOI_RHO
                and bootstrap["ci90_high"] < SESOI_RHO
            )
            correlation_rows.append(
                {
                    "cohort": cohort,
                    "group": group,
                    "estimator": estimator,
                    "role": role,
                    "pairs": len(values),
                    "unweighted_mean_rho": float(values.mean()),
                    "common_taxa_weighted_mean_rho": float(
                        np.average(values.to_numpy(float), weights=weights)
                    ),
                    "mean_partial_rho": float(
                        part[f"{role}_partial_rho"].dropna().mean()
                    ),
                    "sesoi_rho": SESOI_RHO,
                    "tost_equivalent": equivalent,
                    "equivalence_interpretation": (
                        "equivalent within +/-0.10"
                        if equivalent
                        else "inconclusive at +/-0.10"
                    ),
                    "mde80_abs_rho": precision_mde,
                    **bootstrap,
                }
            )
        if "broker_top20_jaccard" in part:
            expected = []
            variance = []
            for n_items in part["n_common_taxa"].astype(int):
                mean, var = random_jaccard_moments(int(n_items))
                expected.append(mean)
                variance.append(var)
            observed = part["broker_top20_jaccard"].dropna()
            jaccard_rows.append(
                {
                    "cohort": cohort,
                    "group": group,
                    "estimator": estimator,
                    "pairs": len(observed),
                    "observed_mean_jaccard": float(observed.mean()),
                    "finite_n_expected_jaccard": float(np.mean(expected)),
                    "finite_n_null_sd": float(np.sqrt(np.mean(variance))),
                    "observed_minus_expected": float(
                        observed.mean() - np.mean(expected)
                    ),
                }
            )
    return (
        pd.DataFrame(correlation_rows),
        pd.DataFrame(taxa_rows),
        pd.DataFrame(jaccard_rows),
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(RANDOM_SEED)

    dev_pairs = pd.read_csv(DEV / "role_transfer_full_pairs.csv")
    ext_pairs = pd.read_csv(EXT / "routeC_role_transfer_pairs.csv")
    consensus = pd.read_csv(DEV / "role_transfer_consensus_pairs.csv")

    dev_corr, dev_taxa, dev_jaccard = summarize_frame(
        dev_pairs,
        cohort="development",
        group_column="pair_class",
        rng=rng,
    )
    ext_corr, ext_taxa, ext_jaccard = summarize_frame(
        ext_pairs,
        cohort="external",
        group_column="group_type",
        rng=rng,
    )
    con_corr, con_taxa, con_jaccard = summarize_frame(
        consensus,
        cohort="development_consensus",
        group_column="pair_class",
        rng=rng,
    )

    correlations = pd.concat([dev_corr, ext_corr, con_corr], ignore_index=True)
    taxa = pd.concat([dev_taxa, ext_taxa, con_taxa], ignore_index=True)
    jaccard = pd.concat([dev_jaccard, ext_jaccard, con_jaccard], ignore_index=True)
    correlations.to_csv(OUT / "equivalence_precision_all.csv", index=False)
    taxa.to_csv(OUT / "common_taxa_distribution.csv", index=False)
    jaccard.to_csv(OUT / "top20_jaccard_null.csv", index=False)

    permutation = json.loads(
        (DEV / "project_label_permutation.json").read_text(encoding="utf-8")
    )
    min_p_rows = []
    for result in permutation:
        if result["contrast"] != "same_platform_minus_same_crop":
            continue
        min_p_rows.append(
            {
                "estimator": result["estimator"],
                "role": result["role"],
                "p_one_sided": result["permutation_p_one_sided"],
                "n_permutations": result["n_permutations"],
                "minimum_attainable_p": 1 / (result["n_permutations"] + 1),
            }
        )
    pd.DataFrame(min_p_rows).to_csv(OUT / "permutation_resolution.csv", index=False)

    summary = {
        "sesoi_rho": SESOI_RHO,
        "bootstrap_resamples": N_BOOT,
        "equivalence_rule": (
            "TOST-style equivalence declared only when the 90% project-block "
            "bootstrap interval lies entirely inside [-0.10, 0.10]."
        ),
        "precision_rule": (
            "Approximate 80% power to detect a nonzero mean rho = 2.8 * "
            "project-block bootstrap SD."
        ),
        "files": {
            "equivalence_precision": "equivalence_precision_all.csv",
            "common_taxa": "common_taxa_distribution.csv",
            "jaccard_null": "top20_jaccard_null.csv",
            "permutation_resolution": "permutation_resolution.csv",
        },
    }
    (OUT / "revision_statistics_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
