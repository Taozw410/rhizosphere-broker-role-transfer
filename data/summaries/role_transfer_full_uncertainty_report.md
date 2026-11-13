# Project-block uncertainty analysis for role transfer

## Class means with project-block bootstrap

| Estimator | Role | Pair class | Mean | 95% CI |
| --- | --- | --- | ---: | --- |
| glasso_wi | degree | same_platform | 0.3630 | 0.2155-0.6074 |
| glasso_wi | degree | same_crop | 0.0225 | -0.1242-0.1300 |
| glasso_wi | degree | cross_crop | 0.0571 | -0.0317-0.1431 |
| glasso_wi | eigenvector | same_platform | -0.0266 | -0.5636-0.4844 |
| glasso_wi | eigenvector | same_crop | 0.0005 | -0.1097-0.1283 |
| glasso_wi | eigenvector | cross_crop | -0.0000 | -0.0760-0.0774 |
| glasso_wi | betweenness | same_platform | 0.2027 | 0.0011-0.5304 |
| glasso_wi | betweenness | same_crop | 0.0507 | -0.0434-0.1286 |
| glasso_wi | betweenness | cross_crop | -0.0050 | -0.0877-0.0696 |
| mb_adj | degree | same_platform | 0.2476 | 0.1389-0.2988 |
| mb_adj | degree | same_crop | 0.0442 | -0.0021-0.0884 |
| mb_adj | degree | cross_crop | 0.0396 | 0.0080-0.0713 |
| mb_adj | eigenvector | same_platform | -0.0004 | -0.4198-0.3263 |
| mb_adj | eigenvector | same_crop | 0.0146 | -0.0213-0.0503 |
| mb_adj | eigenvector | cross_crop | 0.0102 | -0.0180-0.0379 |
| mb_adj | betweenness | same_platform | -0.0434 | -0.2086-0.0891 |
| mb_adj | betweenness | same_crop | 0.0121 | -0.0314-0.0526 |
| mb_adj | betweenness | cross_crop | 0.0014 | -0.0296-0.0310 |
| sparcc | degree | same_platform | 0.3414 | 0.0068-0.5842 |
| sparcc | degree | same_crop | 0.0579 | 0.0169-0.0984 |
| sparcc | degree | cross_crop | 0.0459 | 0.0154-0.0760 |
| sparcc | eigenvector | same_platform | 0.0825 | -0.0530-0.3743 |
| sparcc | eigenvector | same_crop | 0.0158 | -0.0197-0.0509 |
| sparcc | eigenvector | cross_crop | -0.0047 | -0.0333-0.0243 |
| sparcc | betweenness | same_platform | 0.0542 | -0.2875-0.3585 |
| sparcc | betweenness | same_crop | 0.0110 | -0.0240-0.0484 |
| sparcc | betweenness | cross_crop | 0.0123 | -0.0124-0.0384 |
| spearman_clr | degree | same_platform | 0.2573 | 0.0259-0.6246 |
| spearman_clr | degree | same_crop | 0.0455 | 0.0130-0.0788 |
| spearman_clr | degree | cross_crop | 0.0171 | -0.0107-0.0471 |
| spearman_clr | eigenvector | same_platform | 0.1578 | -0.2437-0.5679 |
| spearman_clr | eigenvector | same_crop | -0.0034 | -0.0409-0.0341 |
| spearman_clr | eigenvector | cross_crop | -0.0040 | -0.0291-0.0225 |
| spearman_clr | betweenness | same_platform | 0.1333 | -0.0908-0.4814 |
| spearman_clr | betweenness | same_crop | 0.0093 | -0.0282-0.0445 |
| spearman_clr | betweenness | cross_crop | -0.0014 | -0.0287-0.0271 |

## Class contrasts

| Estimator | Role | Contrast | Estimate | 95% CI |
| --- | --- | --- | ---: | --- |
| glasso_wi | degree | same_platform_minus_same_crop | 0.3405 | 0.1228-0.6461 |
| glasso_wi | degree | same_crop_minus_cross_crop | -0.0346 | -0.2003-0.1067 |
| glasso_wi | eigenvector | same_platform_minus_same_crop | -0.0271 | -0.6436-0.5556 |
| glasso_wi | eigenvector | same_crop_minus_cross_crop | 0.0005 | -0.1339-0.1280 |
| glasso_wi | betweenness | same_platform_minus_same_crop | 0.1520 | -0.0990-0.5325 |
| glasso_wi | betweenness | same_crop_minus_cross_crop | 0.0557 | -0.0684-0.1820 |
| mb_adj | degree | same_platform_minus_same_crop | 0.2035 | 0.0895-0.2818 |
| mb_adj | degree | same_crop_minus_cross_crop | 0.0046 | -0.0492-0.0567 |
| mb_adj | eigenvector | same_platform_minus_same_crop | -0.0150 | -0.4361-0.3200 |
| mb_adj | eigenvector | same_crop_minus_cross_crop | 0.0045 | -0.0368-0.0478 |
| mb_adj | betweenness | same_platform_minus_same_crop | -0.0555 | -0.2390-0.0947 |
| mb_adj | betweenness | same_crop_minus_cross_crop | 0.0107 | -0.0440-0.0662 |
| sparcc | degree | same_platform_minus_same_crop | 0.2835 | -0.0241-0.5395 |
| sparcc | degree | same_crop_minus_cross_crop | 0.0120 | -0.0348-0.0598 |
| sparcc | eigenvector | same_platform_minus_same_crop | 0.0667 | -0.0812-0.3488 |
| sparcc | eigenvector | same_crop_minus_cross_crop | 0.0205 | -0.0248-0.0694 |
| sparcc | betweenness | same_platform_minus_same_crop | 0.0432 | -0.2867-0.3377 |
| sparcc | betweenness | same_crop_minus_cross_crop | -0.0013 | -0.0370-0.0387 |
| spearman_clr | degree | same_platform_minus_same_crop | 0.2119 | -0.0024-0.5704 |
| spearman_clr | degree | same_crop_minus_cross_crop | 0.0284 | -0.0140-0.0702 |
| spearman_clr | eigenvector | same_platform_minus_same_crop | 0.1612 | -0.2327-0.5725 |
| spearman_clr | eigenvector | same_crop_minus_cross_crop | 0.0006 | -0.0440-0.0502 |
| spearman_clr | betweenness | same_platform_minus_same_crop | 0.1239 | -0.1023-0.4547 |
| spearman_clr | betweenness | same_crop_minus_cross_crop | 0.0107 | -0.0377-0.0608 |

## Top-20% broker overlap

| Estimator | Pair class | Pairs | Mean Jaccard | Median |
| --- | --- | ---: | ---: | ---: |
| glasso_wi | cross_crop | 63 | 0.1486 | 0.1429 |
| glasso_wi | same_crop | 33 | 0.1421 | 0.1250 |
| glasso_wi | same_platform | 3 | 0.1857 | 0.1724 |
| mb_adj | cross_crop | 325 | 0.1220 | 0.1111 |
| mb_adj | same_crop | 163 | 0.1258 | 0.1111 |
| mb_adj | same_platform | 5 | 0.1261 | 0.1250 |
| sparcc | cross_crop | 486 | 0.1420 | 0.1259 |
| sparcc | same_crop | 233 | 0.1455 | 0.1395 |
| sparcc | same_platform | 6 | 0.1096 | 0.1230 |
| spearman_clr | cross_crop | 485 | 0.1435 | 0.1429 |
| spearman_clr | same_crop | 235 | 0.1481 | 0.1429 |
| spearman_clr | same_platform | 6 | 0.1846 | 0.1886 |

## Candidate stable-broker enrichment

- Project-estimator observations: 114
- Mean candidate minus noncandidate percentile: 0.0297
- Project-bootstrap 95% CI: -0.0081-0.0674

Pair rows are resampled through project weights, so studies shared by multiple pairs remain the independent block. These intervals quantify precision; they do not turn pair reuse into independent replicates.
