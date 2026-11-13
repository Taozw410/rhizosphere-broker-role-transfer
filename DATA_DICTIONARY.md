# Data dictionary

## Manuscript source data

`data/source_data/` contains the compact tables used for Tables 1-5, Figures 1-3 and the main sensitivity analyses.

| File | Purpose |
| --- | --- |
| `fig1_cohort_flow_source.csv` | Cohort-lock and network-eligibility flow. |
| `routeC_role_transfer_pairs.csv` | Pair-level role-transfer values for development, development-to-external and external comparisons. |
| `routeC_role_transfer_summary.csv` | Estimator, role and contrast summaries. |
| `role_transfer_full_summary.csv` | Main development role-transfer summary. |
| `role_transfer_full_project_bootstrap.csv` | Study-block bootstrap results. |
| `equivalence_precision_all.csv` | Equivalence and minimum-detectable-effect results. |
| `same_platform_pair_audit.csv` | Provenance audit of development same-platform pairs. |
| `routeC_review_qc_sensitivity.csv` | Review-flag and quality-control sensitivity. |
| `common_taxa_distribution.csv` | Shared-taxon counts by pair class. |
| `top20_jaccard_null.csv` | Top-20% broker overlap and finite-node expectation. |
| `simulation_design.json` | Empirical-scale simulation design. |
| `simulation_summary_empirical_scaled.csv` | Known-truth simulation summaries. |
| `external_candidate_enrichment_summary.csv` | External test of the fixed 18-candidate list. |
| `external_candidate_enrichment_project_estimator.csv` | Project-level external candidate results. |
| `permutation_resolution.csv` | Permutation-resolution diagnostics. |
| `revision_statistics_summary.json` | Machine-readable summary of key revision statistics. |

## Cohort data

`data/cohort/` contains the locked external project list, final project disposition and platform clustering.

## Coding conventions

- `rho` denotes a Spearman rank correlation.
- Pair classes are `same_platform`, `same_crop` and `cross_crop`; development-to-external is stored separately.
- Roles are `degree`, `eigenvector` and `betweenness`.
- The primary estimand is transfer of a taxon-level role rank between studies.
- Missing values indicate an estimator could not form enough estimable shared taxa or a network did not pass eligibility.
