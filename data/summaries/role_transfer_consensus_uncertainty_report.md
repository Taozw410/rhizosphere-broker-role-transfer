# Project-block uncertainty analysis for role transfer

## Class means with project-block bootstrap

| Estimator | Role | Pair class | Mean | 95% CI |
| --- | --- | --- | ---: | --- |
| consensus | degree | same_platform | 0.3468 | 0.0857-0.6266 |
| consensus | degree | same_crop | 0.0499 | 0.0162-0.0850 |
| consensus | degree | cross_crop | 0.0379 | 0.0115-0.0653 |
| consensus | eigenvector | same_platform | 0.1078 | -0.0868-0.3828 |
| consensus | eigenvector | same_crop | 0.0131 | -0.0172-0.0458 |
| consensus | eigenvector | cross_crop | -0.0139 | -0.0400-0.0122 |
| consensus | betweenness | same_platform | 0.0678 | -0.2605-0.3379 |
| consensus | betweenness | same_crop | 0.0121 | -0.0229-0.0462 |
| consensus | betweenness | cross_crop | -0.0078 | -0.0325-0.0165 |

## Class contrasts

| Estimator | Role | Contrast | Estimate | 95% CI |
| --- | --- | --- | ---: | --- |
| consensus | degree | same_platform_minus_same_crop | 0.2969 | 0.0551-0.5773 |
| consensus | degree | same_crop_minus_cross_crop | 0.0120 | -0.0246-0.0553 |
| consensus | eigenvector | same_platform_minus_same_crop | 0.0947 | -0.0932-0.3623 |
| consensus | eigenvector | same_crop_minus_cross_crop | 0.0270 | -0.0142-0.0708 |
| consensus | betweenness | same_platform_minus_same_crop | 0.0557 | -0.2548-0.3114 |
| consensus | betweenness | same_crop_minus_cross_crop | 0.0199 | -0.0174-0.0618 |

## Top-20% broker overlap

| Estimator | Pair class | Pairs | Mean Jaccard | Median |
| --- | --- | ---: | ---: | ---: |
| consensus | cross_crop | 510 | 0.1221 | 0.1111 |
| consensus | same_crop | 252 | 0.1279 | 0.1200 |
| consensus | same_platform | 6 | 0.1323 | 0.1235 |

## Candidate stable-broker enrichment

- Project-estimator observations: 34
- Mean candidate minus noncandidate percentile: 0.0248
- Project-bootstrap 95% CI: -0.0275-0.0805

Pair rows are resampled through project weights, so studies shared by multiple pairs remain the independent block. These intervals quantify precision; they do not turn pair reuse into independent replicates.
