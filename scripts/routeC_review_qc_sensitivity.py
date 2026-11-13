#!/usr/bin/env python
"""External role-transfer sensitivity after removing the QC-review study."""

from __future__ import annotations

import numpy as np
import pandas as pd
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re")
PAIRS = (
    ROOT
    / "论文6-broker预测"
    / "路线C外部队列"
    / "08_external_validation"
    / "routeC_role_transfer_pairs.csv"
)
OUT = ROOT / "论文6-broker预测" / "分析输出" / "revision_20261113"
REVIEW_STUDY = "PRJDB19884"
ROLES = ("degree", "eigenvector", "betweenness")
N_BOOT = 2000


def mean_ci(frame: pd.DataFrame, column: str) -> tuple[float, float, float]:
    projects = sorted(
        set(frame["project_a"].astype(str)) | set(frame["project_b"].astype(str))
    )
    values = frame[column].to_numpy(float)
    a = frame["project_a"].astype(str).to_numpy()
    b = frame["project_b"].astype(str).to_numpy()
    rng = np.random.default_rng(20261113)
    draws = []
    for _ in range(N_BOOT):
        sample = rng.choice(projects, size=len(projects), replace=True)
        counts = pd.Series(sample).value_counts().to_dict()
        weights = np.array(
            [counts.get(left, 0) * counts.get(right, 0) for left, right in zip(a, b)]
        )
        okay = np.isfinite(values) & (weights > 0)
        if okay.any():
            draws.append(np.average(values[okay], weights=weights[okay]))
    return (
        float(np.mean(values)),
        float(np.quantile(draws, 0.025)),
        float(np.quantile(draws, 0.975)),
    )


def main() -> None:
    pairs = pd.read_csv(PAIRS)
    rows = []
    for analysis, subset in (
        ("all_external", pairs),
        (
            "exclude_review_study",
            pairs[
                (pairs["project_a"] != REVIEW_STUDY)
                & (pairs["project_b"] != REVIEW_STUDY)
            ],
        ),
    ):
        for (group, estimator), part in subset.groupby(["group_type", "estimator"]):
            for role in ROLES:
                mean, low, high = mean_ci(part, f"{role}_rho")
                rows.append(
                    {
                        "analysis": analysis,
                        "group": group,
                        "estimator": estimator,
                        "role": role,
                        "pairs": int(part[f"{role}_rho"].notna().sum()),
                        "mean_rho": mean,
                        "ci95_low": low,
                        "ci95_high": high,
                        "mean_partial_rho": part[f"{role}_partial_rho"].mean(),
                    }
                )
    result = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT / "routeC_review_qc_sensitivity.csv", index=False)
    print(
        result[
            (result["role"] == "betweenness")
            & (result["group"] == "external_cross_crop")
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
