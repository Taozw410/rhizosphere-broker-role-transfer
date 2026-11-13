#!/usr/bin/env python
"""Descriptive external test of the 18 previously reported candidate brokers."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re")
BASE = ROOT / "论文6-broker预测"
ROLES = (
    BASE
    / "路线C外部队列"
    / "07_networks"
    / "taxon_study_role_primary_long_full_prev025_all.csv"
)
CANDIDATES = BASE / "输入快照" / "stable_broker_taxa.csv"
OUT = BASE / "分析输出" / "revision_20261113"
N_BOOT = 4000
SEED = 20261113


def bootstrap_ci(values: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    estimates = [
        float(np.mean(rng.choice(values, size=len(values), replace=True)))
        for _ in range(N_BOOT)
    ]
    return (
        float(np.quantile(estimates, 0.025)),
        float(np.quantile(estimates, 0.975)),
    )


def main() -> None:
    roles = pd.read_csv(ROLES)
    candidates = pd.read_csv(CANDIDATES)
    candidate_features = set(
        candidates.loc[
            candidates["candidate_stable_broker"].astype(bool), "feature"
        ]
    )
    roles = roles.loc[roles["n_null"] >= 5].copy()
    roles["betweenness_percentile"] = roles.groupby(["project", "estimator"])[
        "btw_null_z"
    ].rank(pct=True)
    rows = []
    for (project, estimator), part in roles.groupby(["project", "estimator"]):
        candidate_values = part.loc[
            part["feature"].isin(candidate_features), "betweenness_percentile"
        ]
        other_values = part.loc[
            ~part["feature"].isin(candidate_features), "betweenness_percentile"
        ]
        if candidate_values.empty or other_values.empty:
            continue
        rows.append(
            {
                "project": project,
                "estimator": estimator,
                "n_candidates": len(candidate_values),
                "candidate_mean_percentile": candidate_values.mean(),
                "noncandidate_mean_percentile": other_values.mean(),
                "difference": candidate_values.mean() - other_values.mean(),
                "candidate_top20_fraction": (candidate_values >= 0.80).mean(),
                "noncandidate_top20_fraction": (other_values >= 0.80).mean(),
            }
        )
    project_estimator = pd.DataFrame(rows)
    rng = np.random.default_rng(SEED)
    summary_rows = []
    for estimator, part in project_estimator.groupby("estimator"):
        for metric in (
            "difference",
            "candidate_top20_fraction",
            "noncandidate_top20_fraction",
        ):
            low, high = bootstrap_ci(part[metric].to_numpy(float), rng)
            summary_rows.append(
                {
                    "estimator": estimator,
                    "metric": metric,
                    "projects": len(part),
                    "mean": part[metric].mean(),
                    "median": part[metric].median(),
                    "bootstrap_ci_low": low,
                    "bootstrap_ci_high": high,
                }
            )
    summary = pd.DataFrame(summary_rows)
    project_estimator.to_csv(
        OUT / "external_candidate_enrichment_project_estimator.csv", index=False
    )
    summary.to_csv(
        OUT / "external_candidate_enrichment_summary.csv", index=False
    )
    metadata = {
        "candidate_count": len(candidate_features),
        "projects": int(project_estimator["project"].nunique()),
        "project_estimator_rows": len(project_estimator),
        "bootstrap_resamples": N_BOOT,
        "interpretation": (
            "Descriptive external evaluation of candidates derived from the "
            "development corpus; not independent discovery."
        ),
    }
    (OUT / "external_candidate_enrichment_summary.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
