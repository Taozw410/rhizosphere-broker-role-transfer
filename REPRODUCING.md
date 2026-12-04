# Reproducing the analysis

Run commands from the repository root.

## Environment

The reported analysis used R 4.5.3 and Python 3.12.

R packages:

- SpiecEasi
- vegan
- Matrix
- igraph
- DADA2
- Cutadapt integration

Python packages:

- numpy
- pandas
- scipy
- scikit-learn

See `environment/README.md` for the role of each environment.

## Source data

The compact, processed tables needed to verify the manuscript summaries are in `data/source_data/`. Raw FASTQ files are not included. Public accessions are listed in Appendix A1 and A2 of the manuscript.

## Analysis entry points

- `scripts/build_study_role_matrix.R`: build per-study network and node-role matrices.
- `scripts/combine_broker_role_shards.py`: combine per-study role shards.
- `scripts/analyze_broker_role_transfer.py`: calculate study-pair role-transfer statistics.
- `scripts/analyze_transfer_uncertainty.py`: study-block bootstrap and equivalence summaries.
- `scripts/project_label_permutation.py`: study-label permutation tests.
- `scripts/audit_same_platform_pairs.py`: provenance audit for same-platform study pairs.
- `scripts/evaluate_candidate_external.py`: fixed candidate-list evaluation in external studies.
- `scripts/simulate_broker_role_transport_revision.py`: empirical-scale known-truth simulation.
- `scripts/model_role_transportability.py`: exploratory metadata model.
- `scripts/make_routeC_figures.py`: manuscript figure generation.

Several scripts reflect the archived working paths used during analysis. Relocate inputs or adjust paths through the corresponding project root before rerunning.

## Submission package generation

The World Journal of Microbiology and Biotechnology package can be reconstructed and checked with:

- `python scripts/build_wjmb_submission_docx.py`
- `python scripts/audit_wjmb_submission.py --visual-verified`

The builder expects the parent project-level manuscript, figure, data and code directories. The audit additionally expects the rendered PDF page set used for visual QA. These paths are explicitly defined near the top of each script and should be relocated before use in another checkout.

## Integrity

Use the file hashes in the manuscript submission package for the exact files associated with the submitted version. The GitHub repository is version-controlled so updates after submission remain visible in Git history.
