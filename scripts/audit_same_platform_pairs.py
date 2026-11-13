#!/usr/bin/env python
"""Audit the six same-platform study pairs used as positive controls."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "out_analysis" / "broker_transfer"
PLATFORM = ROOT / "out_analysis" / "platform_cluster.csv"
COVARIATES = ROOT / "论文3-core_hub" / "数据" / "45_project_covariates.csv"
DESIGN = ROOT / "论文3-core_hub" / "数据" / "45_project_design_covariates.csv"
FEATURES = ROOT / "out_analysis" / "feature_matrix.csv"
OUT_CSV = BASE / "same_platform_pair_audit.csv"
OUT_MD = BASE / "same_platform_pair_audit.md"
TRANSFER = BASE / "role_transfer_full_pairs.csv"
ROLE_CSV = BASE / "same_platform_pair_roles.csv"


def text(value: object) -> str:
    return "" if pd.isna(value) else str(value)


def main() -> None:
    platform = pd.read_csv(PLATFORM)
    paired = platform.groupby("platform_cluster").filter(lambda g: len(g) == 2)
    covariates = pd.read_csv(COVARIATES)
    design = pd.read_csv(DESIGN)
    feature_frame = pd.read_csv(FEATURES, usecols=["project", "all_reads"])
    sample_counts = (
        feature_frame.loc[feature_frame["all_reads"] >= 5000]
        .groupby("project")
        .size()
        .rename("samples_ge5000")
    )

    records = []
    for cluster, part in paired.groupby("platform_cluster"):
        projects = sorted(part["project"].tolist())
        rows = []
        for project in projects:
            cov = covariates.loc[covariates["project"] == project].iloc[0]
            des = design.loc[design["project"] == project]
            des = des.iloc[0] if len(des) else pd.Series(dtype=object)
            rows.append(
                {
                    "project": project,
                    "crop": text(part["crop"].iloc[0]),
                    "centre": text(cov.get("centre", "")),
                    "country_site": text(cov.get("country", "")),
                    "lat": text(cov.get("lat", "")),
                    "lon": text(cov.get("lon", "")),
                    "paper_year": text(cov.get("paper_year", "")),
                    "doi": text(cov.get("doi", "")),
                    "system_type": text(cov.get("system_type", "")),
                    "primer_pair": text(des.get("primer_pair", "")),
                    "amplicon_length_mode": text(des.get("asv_len_mode", "")),
                    "region": text(des.get("region", "")),
                    "samples_ge5000": int(sample_counts.get(project, 0)),
                }
            )
        records.append(
            {
                "cluster": cluster,
                "crop": part["crop"].iloc[0],
                "platform_evidence": part["evidence"].iloc[0],
                "platform_confidence": part["confidence"].iloc[0],
                "project_A": rows[0]["project"],
                "project_B": rows[1]["project"],
                "centre_A": rows[0]["centre"],
                "centre_B": rows[1]["centre"],
                "site_A": rows[0]["country_site"],
                "site_B": rows[1]["country_site"],
                "year_A": rows[0]["paper_year"],
                "year_B": rows[1]["paper_year"],
                "system_A": rows[0]["system_type"],
                "system_B": rows[1]["system_type"],
                "primer_A": rows[0]["primer_pair"],
                "primer_B": rows[1]["primer_pair"],
                "amplicon_A": rows[0]["amplicon_length_mode"],
                "amplicon_B": rows[1]["amplicon_length_mode"],
                "region_A": rows[0]["region"],
                "region_B": rows[1]["region"],
                "samples_A": rows[0]["samples_ge5000"],
                "samples_B": rows[1]["samples_ge5000"],
            }
        )
    audit = pd.DataFrame(records)
    audit.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    if TRANSFER.exists():
        transfers = pd.read_csv(TRANSFER)
        transfers = transfers.loc[
            transfers["pair_class"] == "same_platform",
            [
                "estimator",
                "project_a",
                "project_b",
                "degree_rho",
                "eigenvector_rho",
                "betweenness_rho",
                "betweenness_partial_rho",
                "broker_top20_jaccard",
            ],
        ].copy()
        cluster_rows = []
        for row in audit.itertuples(index=False):
            cluster_rows.append(
                {
                    "project_a": row.project_A,
                    "project_b": row.project_B,
                    "cluster": row.cluster,
                    "crop": row.crop,
                    "platform_confidence": row.platform_confidence,
                    "primer_A": row.primer_A,
                    "primer_B": row.primer_B,
                    "amplicon_A": row.amplicon_A,
                    "amplicon_B": row.amplicon_B,
                }
            )
        role_table = transfers.merge(
            pd.DataFrame(cluster_rows),
            on=["project_a", "project_b"],
            how="left",
        )
        role_table.to_csv(ROLE_CSV, index=False, encoding="utf-8-sig")

    lines = [
        "# Same-platform pair audit",
        "",
        "| Cluster | Crop | Projects | Centre | Site | System | Primer / amplicon | Samples | Confidence |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in audit.itertuples(index=False):
        centre = row.centre_A if row.centre_A == row.centre_B else (
            f"{row.centre_A} vs {row.centre_B}"
        )
        site = row.site_A if row.site_A == row.site_B else (
            f"{row.site_A} vs {row.site_B}"
        )
        system = row.system_A if row.system_A == row.system_B else (
            f"{row.system_A} vs {row.system_B}"
        )
        primer_a = row.primer_A or row.region_A
        primer_b = row.primer_B or row.region_B
        primer = (
            f"{primer_a}/{row.amplicon_A} vs "
            f"{primer_b}/{row.amplicon_B}"
        )
        lines.append(
            f"| {row.cluster} | {row.crop} | {row.project_A}; {row.project_B} | "
            f"{centre} | {site} | {system} | {primer} | "
            f"{row.samples_A} vs {row.samples_B} | {row.platform_confidence} |"
        )
    lines.extend(
        [
            "",
            "This table is a provenance audit, not proof that the two projects "
            "are independent replicates. Any pair with a material difference in "
            "site, year, design lineage or primer region should be discussed "
            "explicitly in the same-platform sensitivity analysis.",
        ]
    )
    if ROLE_CSV.exists():
        roles = pd.read_csv(ROLE_CSV)
        lines.extend(
            [
                "",
                "## Pair-specific role transfer",
                "",
                "| Pair | Estimator | Degree | Eigenvector | Betweenness | Top-20 Jaccard |",
                "| --- | --- | ---: | ---: | ---: | ---: |",
            ]
        )
        for row in roles.sort_values(
            ["cluster", "estimator"]
        ).itertuples(index=False):
            lines.append(
                f"| {row.cluster} | {row.estimator} | "
                f"{row.degree_rho:.4f} | {row.eigenvector_rho:.4f} | "
                f"{row.betweenness_rho:.4f} | "
                f"{row.broker_top20_jaccard:.4f} |"
            )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT_CSV}")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
