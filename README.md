# Cross-study transfer of rhizosphere network roles

This repository contains the processed source data, analysis code and manuscript sources for a study asking whether taxon-level rhizosphere network roles transfer across independent 16S rRNA gene studies.

The analysis reconstructs one co-occurrence network per study for 43 development studies and nine pre-locked external studies. It evaluates degree, eigenvector centrality and betweenness-based broker rank using four association estimators, degree-preserving nulls, study-block uncertainty, study-label permutation, equivalence testing, precision analysis and known-truth simulations.

## Main finding

Degree rank contains a weak, composition-linked within-platform signal. Betweenness-based broker rank does not transfer reliably across unrelated studies. The repository therefore supports a boundary result: centrality is a property of an inferred network and should not be treated as a portable taxon-level biomarker without independent validation.

## Repository layout

- `manuscript/`: Environmental Microbiology manuscript source and a complete rendered DOCX containing Tables 1-5 and Figures 1-3.
- `scripts/`: network construction, role calculation, transfer analysis, sensitivity, simulation and figure-generation code.
- `data/source_data/`: processed source data for manuscript tables and figures.
- `data/cohort/`: frozen external-cohort records and project disposition.
- `data/summaries/`: compact analysis reports and summary outputs.
- `figures/`: vector and publication previews of Figures 1-3.
- `environment/`: software and reproducibility environment notes.

## Submission package tooling

- `scripts/build_wjmb_submission_docx.py`: rebuilds the World Journal of Microbiology and Biotechnology package from the project-level manuscript source and validated analysis outputs.
- `scripts/audit_wjmb_submission.py`: checks the WJMB manuscript structure, abstract and keyword limits, Results/Discussion separation, AI disclosure placement, A4 and text-width settings, figure/table references, image resolution, package hygiene and file hashes.

These packaging scripts are included for provenance. They expect the parent research project's manuscript, figure and processed-data directories and may require path relocation when run outside the archived workspace.

## Data boundary

Raw FASTQ files and large per-study network caches are not redistributed here. Public sequence accessions are listed in the manuscript Appendix. Only processed data needed to verify the reported summaries and figures are included.

## Authors

- ZiWei Tao, Guangxi University of Science and Technology
- Jian Xie, Guangxi University of Science and Technology
- Fan Yang, Zhejiang University of Water Resources and Electric Power

Corresponding author: ZiWei Tao, taozw@gxust.edu.cn

## Repository status

The repository is private while the manuscript is under review. The processed source data and analysis code are also provided with the journal submission.
