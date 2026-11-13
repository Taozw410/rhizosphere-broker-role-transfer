#!/usr/bin/env python
"""Design a project/platform-cluster-disjoint GNN development split.

The split is a candidate for a pilot only. It keeps every platform cluster on
exactly one side and targets 10 train, 2 validation and 3 test projects per
crop. Selection favours balanced field/controlled composition and a test set
whose sample count is close to 20% of the crop total.
"""

from __future__ import annotations

import itertools
import math
from collections import Counter
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SELECTION = ROOT / "meta" / "final45_selection.csv"
PLATFORM = ROOT / "out_analysis" / "platform_cluster.csv"
COVARIATES = ROOT / "论文3-core_hub" / "数据" / "45_project_covariates.csv"
OUT_CSV = ROOT / "out_analysis" / "gnn_candidate_split_20261023.csv"
OUT_MD = ROOT / "out_analysis" / "gnn_candidate_split_20261023.md"


def normalized_country(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return "unknown"
    if value.startswith("China"):
        return "China"
    if value.startswith("USA"):
        return "USA"
    if value.startswith("United Kingdom"):
        return "United Kingdom"
    if value.startswith("South Korea"):
        return "South Korea"
    return value.split(":", 1)[0].split(" (", 1)[0].strip()


def distribution_error(counts: Counter[str], total: Counter[str]) -> float:
    levels = set(counts) | set(total)
    n_counts = max(sum(counts.values()), 1)
    n_total = max(sum(total.values()), 1)
    return sum(
        (counts[level] / n_counts - total[level] / n_total) ** 2
        for level in levels
    )


def choose_split(crop_df: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    projects = crop_df["project"].tolist()
    records = crop_df.set_index("project").to_dict(orient="index")
    cluster_of = {p: str(records[p]["platform_cluster"]) for p in projects}
    system_of = {p: str(records[p]["system_group"]) for p in projects}
    samples_of = {p: int(records[p]["n_samples"]) for p in projects}
    country_of = {p: str(records[p]["country_clean"]) for p in projects}
    total_system = Counter(system_of.values())
    total_samples = float(sum(samples_of.values()))
    target_test = 0.20 * total_samples
    best: tuple[tuple[str, ...], tuple[str, ...]] | None = None
    best_score = math.inf
    cluster_projects: dict[str, tuple[str, ...]] = {}
    for cluster in sorted(set(cluster_of.values())):
        members = tuple(p for p in projects if cluster_of[p] == cluster)
        cluster_projects[cluster] = members

    def cluster_subsets(
        target_projects: int, target_clusters: int
    ) -> list[tuple[str, ...]]:
        clusters = sorted(cluster_projects)
        candidates = []
        for combo in itertools.combinations(clusters, target_clusters):
            if sum(len(cluster_projects[c]) for c in combo) == target_projects:
                candidates.append(combo)
        return candidates

    for test_clusters_tuple in cluster_subsets(3, 3):
        test_tuple = tuple(
            p for c in test_clusters_tuple for p in cluster_projects[c]
        )
        if "PRJNA753114" in test_tuple:
            # Only four samples; retain it for training rather than grading.
            continue
        test_clusters = set(test_clusters_tuple)
        remaining_clusters = [c for c in cluster_projects if c not in test_clusters]
        remaining = [p for c in remaining_clusters for p in cluster_projects[c]]
        test_system = Counter(system_of[p] for p in test_tuple)
        if set(total_system) - {"mixed"} - set(test_system):
            continue
        sample_test = float(sum(samples_of[p] for p in test_tuple))
        country_test = len({country_of[p] for p in test_tuple})
        for val_clusters_tuple in cluster_subsets(2, 2):
            val_clusters = set(val_clusters_tuple)
            if test_clusters & val_clusters:
                continue
            if not val_clusters.issubset(remaining_clusters):
                continue
            val_tuple = tuple(
                p for c in val_clusters_tuple for p in cluster_projects[c]
            )

            val_system = Counter(system_of[p] for p in val_tuple)
            sample_val = float(sum(samples_of[p] for p in val_tuple))
            sample_train = total_samples - sample_test - sample_val
            score = 0.0
            score += 3.0 * distribution_error(test_system, total_system)
            score += 2.0 * distribution_error(val_system, total_system)
            score += 2.0 * ((sample_test - target_test) / max(target_test, 1)) ** 2
            score += 0.5 * ((sample_val - 0.15 * total_samples) / max(total_samples, 1)) ** 2
            score += 0.25 * ((sample_train - 0.65 * total_samples) / max(total_samples, 1)) ** 2

            # Mild preference for country diversity in the locked test set.
            score -= 0.05 * min(country_test, 3)

            if score < best_score:
                best = (test_tuple, val_tuple)
                best_score = score

    if best is None:
        raise RuntimeError("No valid split found")
    test_tuple, val_tuple = best
    candidate = crop_df.copy()
    candidate["split"] = "train"
    candidate.loc[candidate["project"].isin(val_tuple), "split"] = "validation"
    candidate.loc[candidate["project"].isin(test_tuple), "split"] = "test"
    return candidate, best_score


def main() -> None:
    selection = pd.read_csv(SELECTION)
    selected = selection[
        selection["rank"].notna() & selection["excl"].fillna("").eq("")
    ].copy()
    platform = pd.read_csv(PLATFORM)
    cov = pd.read_csv(COVARIATES)
    df = selected[["project", "crop", "n_samples"]].merge(
        platform[["project", "platform_cluster"]], on="project", how="left"
    )
    df = df.merge(
        cov[["project", "country", "system_group"]], on="project", how="left"
    )
    if df["platform_cluster"].isna().any():
        raise RuntimeError("Selected projects missing a platform cluster")
    df["country_clean"] = df["country"].map(normalized_country)
    df["n_samples"] = df["n_samples"].astype(int)

    parts = []
    scores = {}
    for crop, sub in df.groupby("crop", sort=False):
        part, score = choose_split(sub)
        parts.append(part)
        scores[crop] = score

    out = pd.concat(parts, ignore_index=True)
    split_order = {"train": 1, "validation": 2, "test": 3}
    out["_split_order"] = out["split"].map(split_order)
    out = out.sort_values(["crop", "_split_order", "project"]).drop(
        columns=["_split_order", "country_clean"]
    )
    out.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    summary = (
        out.groupby(["crop", "split"])
        .agg(
            projects=("project", "size"),
            platform_clusters=("platform_cluster", "nunique"),
            samples=("n_samples", "sum"),
        )
        .reset_index()
    )
    lines = [
        "# Candidate project/platform-cluster-disjoint GNN split",
        "",
        "Generated by scripts/design_gnn_group_split.py. This is a pilot split,",
        "not an external validation cohort.",
        "",
        "| crop | split | projects | platform clusters | samples |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for row in summary.itertuples(index=False):
        lines.append(
            f"| {row.crop} | {row.split} | {row.projects} | "
            f"{row.platform_clusters} | {row.samples} |"
        )
    lines.extend(
        [
            "",
            "## Locked project assignments",
            "",
            "| crop | split | project | platform cluster | samples | system |",
            "| --- | --- | --- | --- | ---: | --- |",
        ]
    )
    for row in out.itertuples(index=False):
        lines.append(
            f"| {row.crop} | {row.split} | {row.project} | "
            f"{row.platform_cluster} | {row.n_samples} | {row.system_group} |"
        )
    lines.extend(
        [
            "",
            "## Guardrails",
            "",
            "- A platform cluster never crosses train, validation or test.",
            "- The test set is locked before model development.",
            "- Hyperparameters, feature filtering and graph construction use only the training set.",
            "- Validation is used for early stopping and calibration; test is evaluated once.",
            "- The primary uncertainty estimate should still come from repeated outer grouped CV.",
        ]
    )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT_CSV}")
    print(f"wrote {OUT_MD}")
    print(f"split scores: {scores}")


if __name__ == "__main__":
    main()
