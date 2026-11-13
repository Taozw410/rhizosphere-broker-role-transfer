#!/usr/bin/env python
"""Create reproducible Route C manuscript figures and source-data tables."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch
from matplotlib.transforms import ScaledTranslation


ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "分析输出"
EXT = ROOT / "路线C外部队列" / "08_external_validation"
FIG = ROOT / "图件" / "路线C"
SOURCE = FIG / "源数据"
fig_width_mm = 183
EXPORT_SUFFIXES = (".svg", ".pdf", ".tiff", ".png")
ALIGN_SCRIPTS = Path(
    r"C:\Users\hthome\.codex\skills\nature-figure\scripts"
)
sys.path.insert(0, str(ALIGN_SCRIPTS))

from audit_panel_alignment import require_matplotlib_panel_alignment  # noqa: E402


PALETTE = {
    "blue_main": "#0F4D92",
    "blue_secondary": "#3775BA",
    "green": "#4F8A5B",
    "red": "#B64342",
    "neutral_light": "#D8D8D8",
    "neutral_mid": "#767676",
    "neutral_dark": "#3F3F3F",
    "teal": "#42949E",
    "violet": "#8A5A9B",
    "background": "#F4F4F4",
}

ESTIMATORS = ["sparcc", "spearman_clr", "mb_adj", "glasso_wi"]
ESTIMATOR_LABELS = {
    "sparcc": "SparCC",
    "spearman_clr": "CLR-Spearman",
    "mb_adj": "MB",
    "glasso_wi": "GLasso",
}
ESTIMATOR_COLORS = {
    "sparcc": PALETTE["blue_main"],
    "spearman_clr": PALETTE["teal"],
    "mb_adj": PALETTE["violet"],
    "glasso_wi": PALETTE["red"],
}
ESTIMATOR_MARKERS = {
    "sparcc": "o",
    "spearman_clr": "s",
    "mb_adj": "^",
    "glasso_wi": "D",
}
ROLES = ["degree", "eigenvector", "betweenness"]
ROLE_LABELS = {
    "degree": "Degree",
    "eigenvector": "Eigenvector",
    "betweenness": "Betweenness",
}


def apply_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": [
                "Arial",
                "Helvetica",
                "DejaVu Sans",
                "Liberation Sans",
            ],
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "font.size": 7,
            "axes.labelsize": 7,
            "axes.titlesize": 7.5,
            "xtick.labelsize": 6.5,
            "ytick.labelsize": 6.5,
            "legend.fontsize": 6.5,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.linewidth": 0.8,
            "legend.frameon": False,
            "xtick.major.width": 0.7,
            "ytick.major.width": 0.7,
            "xtick.major.size": 3,
            "ytick.major.size": 3,
        }
    )


def panel_label(ax: plt.Axes, label: str, x: float = 0.0, y: float = 1.0) -> None:
    offset = ScaledTranslation(-4 / 72, 3 / 72, ax.figure.dpi_scale_trans)
    ax.text(
        x,
        y,
        label,
        transform=ax.transAxes + offset,
        fontsize=8,
        fontweight="bold",
        ha="left",
        va="bottom",
    )


def save_figure(
    fig: plt.Figure,
    stem: str,
    *,
    alignment: bool = False,
    layout_rect: tuple[float, float, float, float] | None = None,
) -> None:
    fig.tight_layout(pad=1.4, rect=layout_rect)
    if alignment:
        require_matplotlib_panel_alignment(
            fig,
            json_out=str(FIG / f"{stem}.alignment.json"),
            overlay_svg=str(FIG / f"{stem}.alignment.svg"),
            tolerance_pt=1.5,
            gutter_tolerance_pt=1.5,
            require_panel_labels=True,
            strict=True,
        )
    for suffix in EXPORT_SUFFIXES:
        fig.savefig(
            FIG / f"{stem}{suffix}",
            dpi=600 if suffix in {".tiff", ".png"} else None,
            bbox_inches="tight",
        )
    plt.close(fig)


def load_summary_tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    dev_summary = pd.read_csv(DEV / "role_transfer_full_summary.csv")
    dev_ci = pd.read_csv(DEV / "role_transfer_full_project_bootstrap.csv")
    ext_summary = pd.read_csv(EXT / "routeC_role_transfer_summary.csv")
    return dev_summary, dev_ci, ext_summary


def write_route_c_source_data(
    dev_summary: pd.DataFrame,
    dev_ci: pd.DataFrame,
    ext_summary: pd.DataFrame,
) -> None:
    flow = pd.DataFrame(
        [
            ("development", "selected", 45, "Selected development projects"),
            ("development", "eligible_networks", 43, "Eligible development networks"),
            ("development", "platform_clusters", 37, "Represented platform clusters"),
            ("external", "locked_projects", 12, "Pre-locked external projects"),
            ("external", "locked_clusters", 11, "Pre-locked platform clusters"),
            ("external", "marker_excluded", 2, "Excluded before DADA2"),
            ("external", "marker_excluded_samples", 95, "Samples in excluded ITS studies"),
            ("external", "dada2_completed", 10, "Completed DADA2"),
            ("external", "samples_before_taxonomy_gate", 832, "Samples before taxonomy gate"),
            ("external", "taxonomy_excluded", 1, "Excluded at genus gate"),
            ("external", "eligible_networks", 9, "Eligible external networks"),
            ("external", "platform_clusters", 8, "Represented external clusters"),
            ("external", "feature_samples", 495, "Feature-matrix samples"),
            ("external", "network_samples", 447, "Network-eligible samples"),
            ("external", "role_rows", 5593, "Study-estimator-role rows"),
            ("external", "pair_rows", 1083, "Study-pair transfer rows"),
        ],
        columns=["cohort", "stage", "count", "label"],
    )
    flow.to_csv(SOURCE / "fig1_cohort_flow_source.csv", index=False)

    effect_rows = []
    for _, row in dev_summary.iterrows():
        effect_rows.append(
            {
                "cohort_estimand": "development_to_development",
                "group_type": row["pair_class"],
                "estimator": row["estimator"],
                "role": row["role"],
                "n_pairs": int(row["n_pairs"]),
                "estimate": float(row["mean_rho"]),
                "estimate_partial": float(row["mean_partial_rho"]),
                "ci_low": np.nan,
                "ci_high": np.nan,
                "ci_source": "role_transfer_full_project_bootstrap.csv",
            }
        )
    for _, row in dev_ci.iterrows():
        match = [
            item
            for item in effect_rows
            if item["cohort_estimand"] == "development_to_development"
            and item["group_type"] == row["pair_class"]
            and item["estimator"] == row["estimator"]
            and item["role"] == row["role"]
        ]
        if match:
            match[0]["ci_low"] = float(row["bootstrap_ci_low"])
            match[0]["ci_high"] = float(row["bootstrap_ci_high"])

    for _, row in ext_summary.iterrows():
        effect_rows.append(
            {
                "cohort_estimand": row["group_type"],
                "group_type": row["group_type"],
                "estimator": row["estimator"],
                "role": row["role"],
                "n_pairs": int(row["n_pairs"]),
                "estimate": float(row["mean_rho"]),
                "estimate_partial": float(row["mean_partial_rho"]),
                "ci_low": float(row["bootstrap_ci_low"]),
                "ci_high": float(row["bootstrap_ci_high"]),
                "ci_source": "routeC_role_transfer_summary.csv",
            }
        )

    effects = pd.DataFrame(effect_rows)
    effects.to_csv(SOURCE / "fig3_role_transfer_effects_source.csv", index=False)

    external_cross_crop = effects[
        effects["cohort_estimand"] == "external_cross_crop"
    ].copy()
    external_cross_crop.to_csv(
        SOURCE / "fig4_external_cross_crop_effect_source.csv", index=False
    )


def rounded_box(
    ax: plt.Axes,
    x: float,
    y: float,
    width: float,
    height: float,
    text: str,
    *,
    facecolor: str,
    edgecolor: str = PALETTE["neutral_dark"],
    fontsize: float = 7,
    bold_prefix: str | None = None,
) -> None:
    patch = FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle="round,pad=0.012,rounding_size=0.015",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=0.8,
    )
    ax.add_patch(patch)
    if bold_prefix and text.startswith(bold_prefix):
        remainder = text[len(bold_prefix) :]
        ax.text(
            x + width / 2,
            y + height / 2,
            bold_prefix,
            ha="center",
            va="center",
            fontsize=fontsize,
            fontweight="bold",
            color=PALETTE["neutral_dark"],
        )
        ax.text(
            x + width / 2,
            y + height / 2 - 0.028,
            remainder,
            ha="center",
            va="center",
            fontsize=fontsize,
            color=PALETTE["neutral_dark"],
        )
    else:
        ax.text(
            x + width / 2,
            y + height / 2,
            text,
            ha="center",
            va="center",
            fontsize=fontsize,
            color=PALETTE["neutral_dark"],
            linespacing=1.15,
        )


def arrow(ax: plt.Axes, x1: float, y1: float, x2: float, y2: float) -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops={
            "arrowstyle": "-|>",
            "lw": 0.8,
            "color": PALETTE["neutral_mid"],
            "shrinkA": 0,
            "shrinkB": 0,
            "mutation_scale": 8,
        },
    )


def make_figure1() -> None:
    fig, ax = plt.subplots(figsize=(fig_width_mm / 25.4, 96 / 25.4))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    box_w = 0.17
    box_h = 0.105
    ax.text(
        0.15,
        0.96,
        "Development corpus",
        ha="center",
        va="center",
        fontsize=8,
        fontweight="bold",
        color=PALETTE["blue_main"],
    )
    ax.text(
        0.80,
        0.96,
        "Pre-locked external cohort",
        ha="center",
        va="center",
        fontsize=8,
        fontweight="bold",
        color=PALETTE["green"],
    )

    dev_nodes = [
        (0.04, 0.79, "45 selected studies", PALETTE["neutral_light"]),
        (0.24, 0.79, "43 eligible networks\n37 platform clusters", "#DCE8F4"),
        (0.44, 0.79, "Same-platform /\nsame-crop / cross-crop", PALETTE["neutral_light"]),
    ]
    for x, y, text, facecolor in dev_nodes:
        rounded_box(ax, x, y, box_w, box_h, text, facecolor=facecolor)
    arrow(ax, 0.21, 0.84, 0.24, 0.84)
    arrow(ax, 0.41, 0.84, 0.44, 0.84)

    external_box_w = 0.15
    external_nodes = [
        (0.64, 0.79, "12 prespecified\n927 samples\n11 clusters", "#E3F0E4"),
        (0.81, 0.79, "2 ITS exclusions\n95 samples", "#E3F0E4"),
        (
            0.81,
            0.61,
            "10 completed\nDADA2\n832 samples\n1 taxonomy excl.",
            "#E3F0E4",
        ),
        (
            0.64,
            0.61,
            "9 networks\n8 clusters\n495 feature samples\n447 network samples",
            "#E3F0E4",
        ),
    ]
    for x, y, text, facecolor in external_nodes:
        rounded_box(ax, x, y, external_box_w, box_h, text, facecolor=facecolor)
    arrow(ax, 0.61, 0.84, 0.64, 0.84)
    arrow(ax, 0.79, 0.84, 0.81, 0.84)
    arrow(ax, 0.81, 0.66, 0.79, 0.66)
    arrow(ax, 0.80, 0.61, 0.80, 0.49)

    rounded_box(
        ax,
        0.18,
        0.36,
        0.64,
        0.12,
        "Outcome-blind QC -> frozen genus feature space -> per-study networks\n"
        "SparCC | CLR-Spearman | MB | GLasso | 20 degree-preserving nulls",
        facecolor=PALETTE["background"],
        fontsize=7,
    )
    arrow(ax, 0.525, 0.79, 0.525, 0.48)

    rounded_box(
        ax,
        0.05,
        0.16,
        0.40,
        0.11,
        "Development-to-development\npair transfer",
        facecolor="#E8EFF7",
    )
    rounded_box(
        ax,
        0.55,
        0.16,
        0.40,
        0.11,
        "External-to-external AND\ndevelopment-to-external transfer",
        facecolor="#E7F1E7",
    )
    arrow(ax, 0.33, 0.36, 0.28, 0.27)
    arrow(ax, 0.67, 0.36, 0.72, 0.27)
    ax.text(
        0.5,
        0.035,
        "Validation unit: study / platform cluster. No random sample split.",
        ha="center",
        va="center",
        fontsize=7.5,
        fontweight="bold",
        color=PALETTE["neutral_dark"],
    )
    save_figure(fig, "Fig1_routeC_cohort_flow")


def build_effect_group_table(
    dev_summary: pd.DataFrame, ext_summary: pd.DataFrame
) -> pd.DataFrame:
    mapping = {
        ("development_to_development", "same_platform"): (
            "dev_same_platform",
            "Dev: same platform (3-6)",
        ),
        ("development_to_development", "same_crop"): (
            "dev_same_crop",
            "Dev: same crop (33-163)",
        ),
        ("development_to_development", "cross_crop"): (
            "dev_cross_crop",
            "Dev: cross crop (63-325)",
        ),
        ("external", "development_to_external"): (
            "development_to_external",
            "Dev to external (87-329)",
        ),
        ("external", "external_same_platform"): (
            "external_same_platform",
            "Ext: same platform (1)",
        ),
        ("external", "external_same_crop"): (
            "external_same_crop",
            "Ext: same crop (3-8)",
        ),
        ("external", "external_cross_crop"): (
            "external_cross_crop",
            "Ext: cross crop (12-23)",
        ),
    }
    rows = []
    for _, row in dev_summary.iterrows():
        key, label = mapping[("development_to_development", row["pair_class"])]
        rows.append(
            {
                "group_key": key,
                "group_label": label,
                "estimator": row["estimator"],
                "role": row["role"],
                "mean_rho": float(row["mean_rho"]),
                "mean_partial_rho": float(row["mean_partial_rho"]),
                "n_pairs": int(row["n_pairs"]),
            }
        )
    for _, row in ext_summary.iterrows():
        key, label = mapping[("external", row["group_type"])]
        rows.append(
            {
                "group_key": key,
                "group_label": label,
                "estimator": row["estimator"],
                "role": row["role"],
                "mean_rho": float(row["mean_rho"]),
                "mean_partial_rho": float(row["mean_partial_rho"]),
                "n_pairs": int(row["n_pairs"]),
            }
        )
    return pd.DataFrame(rows)


def make_figure3(
    dev_summary: pd.DataFrame, ext_summary: pd.DataFrame
) -> None:
    effects = build_effect_group_table(dev_summary, ext_summary)
    order = [
        "dev_same_platform",
        "dev_same_crop",
        "dev_cross_crop",
        "development_to_external",
        "external_same_platform",
        "external_same_crop",
        "external_cross_crop",
    ]
    labels = (
        effects.drop_duplicates("group_key")
        .set_index("group_key")["group_label"]
        .to_dict()
    )

    fig, axes = plt.subplots(1, 3, figsize=(fig_width_mm / 25.4, 80 / 25.4))
    x_limits = {
        "degree": (-0.12, 0.41),
        "eigenvector": (-0.08, 0.23),
        "betweenness": (-0.16, 0.31),
    }
    marker_offsets = {
        "sparcc": -0.18,
        "spearman_clr": -0.06,
        "mb_adj": 0.06,
        "glasso_wi": 0.18,
    }

    for panel_index, (ax, role) in enumerate(zip(axes, ROLES)):
        y_positions = np.arange(len(order))[::-1]
        ax.axhspan(-0.5, 2.5, color="#F3F6F3", zorder=0)
        ax.axvline(0, color=PALETTE["neutral_mid"], lw=0.7, ls="--", zorder=1)
        for estimator in ESTIMATORS:
            sub = (
                effects[
                    (effects["role"] == role)
                    & (effects["estimator"] == estimator)
                ]
                .set_index("group_key")
                .reindex(order)
            )
            sub = sub[sub["mean_rho"].notna()]
            y = np.array([order.index(key) for key in sub.index], dtype=float)
            y = len(order) - 1 - y
            y += marker_offsets[estimator]
            filled = np.array(
                [key != "external_same_platform" for key in sub.index],
                dtype=bool,
            )
            facecolors = np.where(
                filled,
                ESTIMATOR_COLORS[estimator],
                "white",
            )
            edgecolors = np.full(len(sub), ESTIMATOR_COLORS[estimator], dtype=object)
            ax.scatter(
                sub["mean_rho"].to_numpy(float),
                y,
                s=24,
                marker=ESTIMATOR_MARKERS[estimator],
                facecolors=facecolors,
                edgecolors=edgecolors,
                linewidths=0.9,
                label=ESTIMATOR_LABELS[estimator],
                zorder=3,
            )
        ax.set_xlim(*x_limits[role])
        ax.set_ylim(-0.5, len(order) - 0.5)
        ax.set_yticks(y_positions)
        if panel_index == 0:
            ax.set_yticklabels([labels[key] for key in order])
        else:
            ax.tick_params(axis="y", labelleft=False)
        ax.set_xlabel("Mean Spearman rho")
        ax.set_title(ROLE_LABELS[role], pad=5)
        panel_label(ax, "abc"[panel_index])

    handles, labels_legend = axes[0].get_legend_handles_labels()
    legend_handles = handles + [
        plt.Line2D(
            [],
            [],
            marker="o",
            linestyle="",
            markerfacecolor="white",
            markeredgecolor=PALETTE["neutral_dark"],
            markersize=5,
        )
    ]
    legend_labels = list(labels_legend) + ["Single external matched pair"]
    fig.legend(
        legend_handles,
        legend_labels,
        loc="upper center",
        ncol=5,
        bbox_to_anchor=(0.5, 1.02),
        handletextpad=0.35,
        columnspacing=1.2,
    )
    fig.text(
        0.5,
        0.005,
        "Estimator-specific group means are shown. Project-block intervals are "
        "reported in Fig. 4 and source data.",
        ha="center",
        va="bottom",
        fontsize=6.5,
        color=PALETTE["neutral_mid"],
    )
    save_figure(fig, "Fig3_role_transfer", alignment=True)


def make_figure4(ext_summary: pd.DataFrame) -> None:
    external = ext_summary[ext_summary["group_type"] == "external_cross_crop"].copy()
    fig, axes = plt.subplots(1, 2, figsize=(fig_width_mm / 25.4, 62 / 25.4))
    estimator_order = ["sparcc", "spearman_clr", "mb_adj", "glasso_wi"]
    y = np.arange(len(estimator_order))[::-1]

    for panel_index, (ax, role) in enumerate(
        zip(axes, ["degree", "betweenness"])
    ):
        sub = (
            external[external["role"] == role]
            .set_index("estimator")
            .reindex(estimator_order)
        )
        ax.axvline(0, color=PALETTE["neutral_mid"], lw=0.7, ls="--", zorder=0)
        for yi, estimator, (_, row) in zip(y, estimator_order, sub.iterrows()):
            color = ESTIMATOR_COLORS[estimator]
            ax.plot(
                [row["bootstrap_ci_low"], row["bootstrap_ci_high"]],
                [yi, yi],
                color=color,
                lw=1.5,
                solid_capstyle="round",
                zorder=2,
            )
            ax.scatter(
                row["mean_rho"],
                yi,
                s=38,
                marker=ESTIMATOR_MARKERS[estimator],
                facecolor=color,
                edgecolor=color,
                linewidth=0.8,
                zorder=3,
            )
            ax.scatter(
                row["mean_partial_rho"],
                yi,
                s=32,
                marker=ESTIMATOR_MARKERS[estimator],
                facecolor="white",
                edgecolor=color,
                linewidth=0.9,
                zorder=4,
            )
        ax.set_yticks(y)
        ax.set_yticklabels([ESTIMATOR_LABELS[e] for e in estimator_order])
        ax.set_xlim(-0.28, 0.32)
        ax.set_xlabel("Cross-crop role transfer (Spearman rho)")
        ax.set_title(ROLE_LABELS[role], pad=5)
        panel_label(ax, "ab"[panel_index])

    fig.legend(
        [
            plt.Line2D(
                [],
                [],
                marker="o",
                linestyle="",
                color=PALETTE["neutral_dark"],
                markersize=5,
            ),
            plt.Line2D(
                [],
                [],
                marker="o",
                linestyle="",
                markerfacecolor="white",
                markeredgecolor=PALETTE["neutral_dark"],
                markersize=5,
            ),
        ],
        ["Raw mean (95% project-block interval)", "Composition-adjusted mean"],
        loc="upper center",
        ncol=2,
        bbox_to_anchor=(0.5, 1.01),
        handletextpad=0.35,
        columnspacing=1.4,
    )
    fig.text(
        0.5,
        0.005,
        "External cross-crop pairs; n = 12-23 pairs per estimator. "
        "Unadjusted and adjusted estimates use the same common taxa.",
        ha="center",
        va="bottom",
        fontsize=6.5,
        color=PALETTE["neutral_mid"],
    )
    save_figure(
        fig,
        "Fig4_external_effect_sizes",
        alignment=True,
        layout_rect=(0.02, 0.08, 0.98, 0.82),
    )


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    SOURCE.mkdir(parents=True, exist_ok=True)
    apply_style()
    dev_summary, dev_ci, ext_summary = load_summary_tables()
    write_route_c_source_data(dev_summary, dev_ci, ext_summary)
    make_figure1()
    make_figure3(dev_summary, ext_summary)
    make_figure4(ext_summary)
    print(f"wrote figures and source data to {FIG}")


if __name__ == "__main__":
    main()
