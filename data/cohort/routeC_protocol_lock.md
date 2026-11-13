# Route C external-cohort lock

Locked at UTC: 2026-11-04T15:48:09.295970+00:00

## Cohort

- 12 external projects
- 11 conservative platform clusters
- 951 sequencing runs
- 927 biological samples
- 20.300 GiB compressed FASTQ by ENA metadata
- crop project counts: {'maize': 4, 'rice': 4, 'wheat': 4}
- run layouts: {'paired': 807, 'single': 144}
- overlap with the 45-project development corpus: none

PRJDB19884 has two runs for some sample accessions. Runs will be denoised
separately and summed to one sample before feature construction. All network
and validation units remain biological sample accessions.

PRJNA1095845 and PRJNA1082480 are conservatively assigned to the same external
platform cluster, XC_NWAF_WHEAT. The cohort therefore contains 11 independent
platform clusters rather than 12.

## Frozen analysis contract

1. No external role, centrality, abundance rank or model performance may be
   used to remove a project.
2. Marker, primer, quality, read-length and pairing screens are outcome-blind.
3. FASTQ processing uses the same cutadapt/DADA2/SILVA pipeline as the
   development corpus.
4. The feature matrix uses the same genus-primary, family-fallback and
   unassigned rules.
5. Network inference uses the development primary setting without retuning:
   total reads >= 5,000; genus features; prevalence >= 25%; 10% dense-network
   threshold; largest connected component; 20 degree-preserving null graphs.
6. Validation is grouped by project/platform cluster. No random sample split
   is permitted.
7. Route D functional annotation and route E cross-biome transfer are separate
   analyses and cannot alter route-C eligibility, processing, thresholds or
   primary validation.

## Current state

The cohort is locked before any external network has been built. All projects
remain in the lock until outcome-blind data QC yields a documented technical
failure.
