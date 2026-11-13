# Cross-study transfer of taxon network roles

## Data

- Studies: 43
- Taxa with at least one estimable role: 1068
- Estimator-specific role rows: 21113
- Primary role: within-study percentile of degree-preserving-null betweenness z.

## Role transfer by pair class

| Estimator | Pair class | Role | Pairs | Mean rho | Median rho | Mean partial rho |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| glasso_wi | cross_crop | degree | 63 | 0.0571 | 0.0596 | 0.0307 |
| glasso_wi | cross_crop | eigenvector | 63 | -0.0000 | 0.0011 | -0.0059 |
| glasso_wi | cross_crop | betweenness | 63 | -0.0050 | -0.0069 | 0.0048 |
| glasso_wi | same_crop | degree | 33 | 0.0225 | 0.0046 | 0.0052 |
| glasso_wi | same_crop | eigenvector | 33 | 0.0005 | -0.0093 | -0.0136 |
| glasso_wi | same_crop | betweenness | 33 | 0.0507 | 0.0374 | 0.0500 |
| glasso_wi | same_platform | degree | 3 | 0.3630 | 0.2661 | 0.2803 |
| glasso_wi | same_platform | eigenvector | 3 | -0.0266 | -0.0007 | -0.0812 |
| glasso_wi | same_platform | betweenness | 3 | 0.2027 | 0.0766 | 0.1492 |
| mb_adj | cross_crop | degree | 325 | 0.0396 | 0.0429 | 0.0206 |
| mb_adj | cross_crop | eigenvector | 325 | 0.0102 | 0.0118 | 0.0051 |
| mb_adj | cross_crop | betweenness | 325 | 0.0014 | 0.0062 | 0.0038 |
| mb_adj | same_crop | degree | 163 | 0.0442 | 0.0491 | 0.0299 |
| mb_adj | same_crop | eigenvector | 163 | 0.0146 | 0.0054 | 0.0094 |
| mb_adj | same_crop | betweenness | 163 | 0.0121 | -0.0014 | 0.0113 |
| mb_adj | same_platform | degree | 5 | 0.2476 | 0.2615 | 0.1989 |
| mb_adj | same_platform | eigenvector | 5 | -0.0004 | 0.0101 | 0.0570 |
| mb_adj | same_platform | betweenness | 5 | -0.0434 | 0.0211 | -0.0317 |
| sparcc | cross_crop | degree | 486 | 0.0459 | 0.0499 | 0.0060 |
| sparcc | cross_crop | eigenvector | 486 | -0.0047 | -0.0070 | -0.0067 |
| sparcc | cross_crop | betweenness | 486 | 0.0123 | 0.0120 | 0.0051 |
| sparcc | same_crop | degree | 233 | 0.0579 | 0.0623 | 0.0280 |
| sparcc | same_crop | eigenvector | 233 | 0.0158 | 0.0170 | 0.0198 |
| sparcc | same_crop | betweenness | 233 | 0.0110 | -0.0034 | 0.0048 |
| sparcc | same_platform | degree | 6 | 0.3414 | 0.3883 | 0.2020 |
| sparcc | same_platform | eigenvector | 6 | 0.0825 | 0.0331 | 0.0389 |
| sparcc | same_platform | betweenness | 6 | 0.0542 | 0.0042 | 0.0045 |
| spearman_clr | cross_crop | degree | 485 | 0.0171 | 0.0175 | 0.0037 |
| spearman_clr | cross_crop | eigenvector | 485 | -0.0040 | -0.0014 | -0.0010 |
| spearman_clr | cross_crop | betweenness | 485 | -0.0014 | -0.0062 | -0.0088 |
| spearman_clr | same_crop | degree | 235 | 0.0455 | 0.0445 | 0.0382 |
| spearman_clr | same_crop | eigenvector | 235 | -0.0034 | -0.0071 | -0.0080 |
| spearman_clr | same_crop | betweenness | 235 | 0.0093 | 0.0153 | 0.0058 |
| spearman_clr | same_platform | degree | 6 | 0.2573 | 0.1464 | 0.1940 |
| spearman_clr | same_platform | eigenvector | 6 | 0.1578 | 0.1269 | 0.1440 |
| spearman_clr | same_platform | betweenness | 6 | 0.1333 | 0.1043 | 0.1183 |

## Preliminary class tests

| Estimator | Role | Same platform | Same crop | Cross crop | Same-platform subset p |
| --- | --- | ---: | ---: | ---: | ---: |
| glasso_wi | degree | 0.3630 | 0.0225 | 0.0571 | 0.0001 |
| glasso_wi | eigenvector | -0.0266 | 0.0005 | -0.0000 | 0.5860 |
| glasso_wi | betweenness | 0.2027 | 0.0507 | -0.0050 | 0.0323 |
| mb_adj | degree | 0.2476 | 0.0442 | 0.0396 | 0.0006 |
| mb_adj | eigenvector | -0.0004 | 0.0146 | 0.0102 | 0.6020 |
| mb_adj | betweenness | -0.0434 | 0.0121 | 0.0014 | 0.7981 |
| sparcc | degree | 0.3414 | 0.0579 | 0.0459 | 0.0001 |
| sparcc | eigenvector | 0.0825 | 0.0158 | -0.0047 | 0.1637 |
| sparcc | betweenness | 0.0542 | 0.0110 | 0.0123 | 0.2349 |
| spearman_clr | degree | 0.2573 | 0.0455 | 0.0171 | 0.0001 |
| spearman_clr | eigenvector | 0.1578 | -0.0034 | -0.0040 | 0.0066 |
| spearman_clr | betweenness | 0.1333 | 0.0093 | -0.0014 | 0.0263 |

## Interpretation guardrails

- Pair rows are not independent; class p-values are preliminary subset tests and require project-level permutation/bootstrap.
- Composition adjustment uses both projects' taxon abundance ranks.
- A positive same-platform value alone does not establish transfer; the same-crop and cross-crop contrasts are primary.
- This analysis is a gate: do not tune a GNN unless role transfer exceeds the taxon-label null and survives composition adjustment.
