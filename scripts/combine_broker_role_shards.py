#!/usr/bin/env python
"""Combine the four full-estimator role shards and validate coverage."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "out_analysis" / "broker_transfer"


def main() -> None:
    role_files = sorted(
        BASE.glob("taxon_study_role_primary_long_full_shard*.csv")
    )
    manifest_files = sorted(
        BASE.glob("taxon_study_role_primary_manifest_full_shard*.csv")
    )
    if len(role_files) != 4 or len(manifest_files) != 4:
        raise RuntimeError(
            f"Expected 4 role and 4 manifest shards, found "
            f"{len(role_files)} and {len(manifest_files)}"
        )
    roles = pd.concat([pd.read_csv(path) for path in role_files], ignore_index=True)
    manifests = pd.concat(
        [pd.read_csv(path) for path in manifest_files], ignore_index=True
    )
    duplicate_count = roles.duplicated(
        ["project", "estimator", "feature"]
    ).sum()
    if duplicate_count:
        raise RuntimeError(f"Duplicate project-estimator-feature rows: {duplicate_count}")
    n_projects = roles["project"].nunique()
    n_estimators = roles["estimator"].nunique()
    if n_projects != 43:
        raise RuntimeError(f"Expected 43 projects, found {n_projects}")
    if n_estimators != 4:
        raise RuntimeError(f"Expected 4 estimators, found {n_estimators}")
    role_path = BASE / "taxon_study_role_primary_long_full_all.csv"
    manifest_path = BASE / "taxon_study_role_primary_manifest_full_all.csv"
    roles.to_csv(role_path, index=False, encoding="utf-8-sig")
    manifests.to_csv(manifest_path, index=False, encoding="utf-8-sig")
    print(
        f"wrote {role_path} rows={len(roles)} projects={n_projects} "
        f"estimators={n_estimators}"
    )
    print(f"wrote {manifest_path} rows={len(manifests)}")


if __name__ == "__main__":
    main()
