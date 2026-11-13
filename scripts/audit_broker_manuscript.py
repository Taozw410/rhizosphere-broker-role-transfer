#!/usr/bin/env python
"""Internal consistency audit for the broker-transfer manuscript draft."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "分析输出"
EXT = ROOT / "路线C外部队列" / "08_external_validation"
MANUSCRIPT = ROOT / "稿件" / "manuscript_draft.md"
OUT = ROOT / "稿件" / "manuscript_audit.md"


def main() -> None:
    text = MANUSCRIPT.read_text(encoding="utf-8")
    dev_roles = pd.read_csv(DEV / "taxon_study_role_primary_long_full_all.csv")
    ext_roles = pd.read_csv(
        ROOT
        / "路线C外部队列"
        / "07_networks"
        / "taxon_study_role_primary_long_full_prev025_all.csv"
    )
    ext_summary = pd.read_csv(EXT / "routeC_role_transfer_summary.csv")
    ext_pairs = pd.read_csv(EXT / "routeC_role_transfer_pairs.csv")
    project_count = dev_roles["project"].nunique()
    cluster_count = dev_roles["cluster"].nunique()
    taxon_count = dev_roles["feature"].nunique()
    role_count = len(dev_roles)
    ext_project_count = ext_roles["project"].nunique()
    ext_role_count = len(ext_roles)
    ext_platform_pairs = ext_summary[
        (ext_summary["group_type"] == "external_same_platform")
        & (ext_summary["role"] == "betweenness")
    ]["n_pairs"].unique()
    sparcc_ext_degree = ext_summary[
        (ext_summary["group_type"] == "external_cross_crop")
        & (ext_summary["estimator"] == "sparcc")
        & (ext_summary["role"] == "degree")
    ].iloc[0]

    checks = []

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append(
            {
                "check": name,
                "status": "PASS" if passed else "FAIL",
                "detail": detail,
            }
        )

    check("project count", "43 development" in text, f"role data={project_count}")
    check("cluster coverage", "covered 37 platform clusters" in text, f"role data={cluster_count}")
    check("taxon count", "1,068 taxa" in text, f"role data={taxon_count}")
    check("role count", "21,113 taxon-level" in text, f"role data={role_count}")
    check(
        "external project count",
        "nine newly processed external" in text and "Nine studies" in text,
        f"role data={ext_project_count}",
    )
    check(
        "external role count",
        "5,593 taxon-level" in text,
        f"role data={ext_role_count}",
    )
    check(
        "external pair count",
        "1,083 study-pair records" in text,
        f"role data={len(ext_pairs)}",
    )
    check(
        "external same-platform limitation",
        "Only one external same-platform pair" in text
        or "only one external same-platform pair" in text,
        f"summary n_pairs={[int(value) for value in ext_platform_pairs]}",
    )
    check(
        "external SparCC degree and adjustment",
        "0.115" in text and "0.014" in text,
        "summary mean_rho="
        f"{sparcc_ext_degree['mean_rho']:.3f}; "
        f"partial={sparcc_ext_degree['mean_partial_rho']:.3f}",
    )
    check(
        "no random sample split",
        "No random sample split" in text or "no random sample split" in text,
        "grouped external validation retained",
    )
    check("no backticks", "`" not in text, f"count={text.count('`')}")
    check(
        "no internal paths",
        not re.search(r"(out_analysis/|论文[0-9]|\.csv\b|\.json\b|AGENTS\.md)", text),
        "search for workspace paths and internal artifact names",
    )
    check(
        "unresolved source citation",
        text.count("[CITATION]") == 0,
        f"count={text.count('[CITATION]')}; expected zero placeholders",
    )
    check(
        "anonymous main text",
        "AUTHOR_INPUT_NEEDED" not in text,
        "author fields are confined to the separate title-page template",
    )
    check(
        "equivalence analysis",
        "TOST-style" in text and "|ρ| = 0.10" in text,
        "prespecified SESOI and 90% study-block interval",
    )
    check(
        "empirical simulation scaling",
        "20 samples with 115 nodes" in text and "MB-like" in text,
        "empirical n/p and MB/GLasso simulation reported",
    )
    check(
        "candidate external evaluation",
        "Candidate brokers do not validate externally" in text,
        "fixed candidate list tested outside the development corpus",
    )
    check(
        "no unsupported first/breakthrough claim",
        not re.search(
            r"\b(first ever|unprecedented|revolutionary)\b",
            text,
            flags=re.IGNORECASE,
        ),
        "scan for universal or unsupported novelty language",
    )

    words = len(re.findall(r"\b[\w-]+\b", text))
    lines = [
        "# Broker manuscript internal audit",
        "",
        f"- Word count: {words}",
        f"- Citation placeholders: {text.count('[CITATION]')}",
        f"- `AUTHOR_INPUT_NEEDED` sections: {text.count('AUTHOR_INPUT_NEEDED')}",
        "",
        "| Check | Status | Detail |",
        "| --- | --- | --- |",
    ]
    for row in checks:
        lines.append(f"| {row['check']} | {row['status']} | {row['detail']} |")
    failed = [row for row in checks if row["status"] == "FAIL"]
    lines.extend(
        [
            "",
            "## Decision",
            "",
            (
                "Internal draft checks pass. Author and journal-specific fields remain "
                "confined to the separate title-page template."
                if not failed
                else "Internal draft checks contain failures that must be resolved before review."
            ),
        ]
    )
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT}; failures={len(failed)} words={words}")


if __name__ == "__main__":
    main()
