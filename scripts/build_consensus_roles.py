#!/usr/bin/env python
"""Build study-level consensus network roles across available estimators."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "out_analysis" / "broker_transfer"
INPUT = BASE / "taxon_study_role_primary_long_full_all.csv"
OUTPUT = BASE / "taxon_study_role_consensus_long.csv"


def main() -> None:
    roles = pd.read_csv(INPUT)
    roles["btw_pct"] = roles.groupby(["project", "estimator"])[
        "btw_null_z"
    ].rank(pct=True)
    consensus = (
        roles.groupby(["project", "feature"], as_index=False)
        .agg(
            crop=("crop", "first"),
            cluster=("cluster", "first"),
            n_samples=("n_samples", "max"),
            rarefaction_depth=("rarefaction_depth", "max"),
            n_nodes=("n_nodes", "max"),
            n_estimators=("estimator", "nunique"),
            degree_z=("degree_z", "mean"),
            eig_null_z=("eig_null_z", "mean"),
            btw_null_z=("btw_pct", "mean"),
            betweenness=("betweenness", "mean"),
            btw_null_sd=("btw_pct", "std"),
            lcc_frac=("lcc_frac", "mean"),
        )
        .reset_index()
    )
    consensus["estimator"] = "consensus"
    consensus["n_null"] = 20
    consensus["lcc_n"] = consensus["n_nodes"]
    consensus["eigen"] = float("nan")
    consensus["degree"] = float("nan")
    consensus.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    print(
        f"wrote {OUTPUT} rows={len(consensus)} "
        f"studies={consensus['project'].nunique()} "
        f"taxa={consensus['feature'].nunique()}"
    )


if __name__ == "__main__":
    main()
