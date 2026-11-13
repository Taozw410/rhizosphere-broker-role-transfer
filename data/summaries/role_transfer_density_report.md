# Cross-study transfer of taxon network roles

## Data

- Studies: 43
- Taxa with at least one estimable role: 1069
- Estimator-specific role rows: 37399
- Primary role: within-study percentile of degree-preserving-null betweenness z.

## Role transfer by pair class

| Estimator | Pair class | Role | Pairs | Mean rho | Median rho | Mean partial rho |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| sparcc_d005 | cross_crop | degree | 381 | 0.0368 | 0.0498 | -0.0087 |
| sparcc_d005 | cross_crop | eigenvector | 381 | -0.0104 | -0.0246 | -0.0112 |
| sparcc_d005 | cross_crop | betweenness | 381 | 0.0112 | 0.0260 | 0.0058 |
| sparcc_d005 | same_crop | degree | 195 | 0.0412 | 0.0528 | 0.0151 |
| sparcc_d005 | same_crop | eigenvector | 195 | -0.0067 | 0.0188 | -0.0038 |
| sparcc_d005 | same_crop | betweenness | 195 | 0.0176 | 0.0209 | 0.0046 |
| sparcc_d005 | same_platform | degree | 6 | 0.3325 | 0.3141 | 0.2680 |
| sparcc_d005 | same_platform | eigenvector | 6 | 0.0434 | -0.0067 | 0.0156 |
| sparcc_d005 | same_platform | betweenness | 6 | 0.1477 | 0.1383 | 0.0774 |
| sparcc_d010 | cross_crop | degree | 486 | 0.0459 | 0.0499 | 0.0060 |
| sparcc_d010 | cross_crop | eigenvector | 486 | -0.0064 | 0.0015 | -0.0084 |
| sparcc_d010 | cross_crop | betweenness | 486 | 0.0086 | 0.0035 | 0.0043 |
| sparcc_d010 | same_crop | degree | 233 | 0.0579 | 0.0623 | 0.0280 |
| sparcc_d010 | same_crop | eigenvector | 233 | 0.0147 | 0.0220 | 0.0183 |
| sparcc_d010 | same_crop | betweenness | 233 | 0.0111 | 0.0122 | 0.0060 |
| sparcc_d010 | same_platform | degree | 6 | 0.3414 | 0.3883 | 0.2020 |
| sparcc_d010 | same_platform | eigenvector | 6 | 0.0480 | 0.0111 | 0.0080 |
| sparcc_d010 | same_platform | betweenness | 6 | 0.0575 | 0.0294 | 0.0082 |
| sparcc_d020 | cross_crop | degree | 517 | 0.0681 | 0.0783 | 0.0127 |
| sparcc_d020 | cross_crop | eigenvector | 517 | -0.0080 | -0.0033 | -0.0077 |
| sparcc_d020 | cross_crop | betweenness | 517 | -0.0073 | -0.0063 | -0.0046 |
| sparcc_d020 | same_crop | degree | 249 | 0.0703 | 0.0640 | 0.0346 |
| sparcc_d020 | same_crop | eigenvector | 249 | 0.0136 | 0.0148 | 0.0155 |
| sparcc_d020 | same_crop | betweenness | 249 | 0.0070 | 0.0084 | 0.0120 |
| sparcc_d020 | same_platform | degree | 6 | 0.3823 | 0.4059 | 0.2204 |
| sparcc_d020 | same_platform | eigenvector | 6 | 0.0873 | 0.1286 | 0.0492 |
| sparcc_d020 | same_platform | betweenness | 6 | 0.1173 | 0.1325 | 0.0796 |
| spearman_clr_d005 | cross_crop | degree | 411 | 0.0120 | 0.0011 | 0.0013 |
| spearman_clr_d005 | cross_crop | eigenvector | 411 | -0.0037 | -0.0119 | 0.0002 |
| spearman_clr_d005 | cross_crop | betweenness | 411 | 0.0196 | 0.0138 | 0.0185 |
| spearman_clr_d005 | same_crop | degree | 199 | 0.0055 | 0.0216 | -0.0023 |
| spearman_clr_d005 | same_crop | eigenvector | 199 | 0.0238 | 0.0099 | 0.0167 |
| spearman_clr_d005 | same_crop | betweenness | 199 | 0.0118 | 0.0172 | 0.0080 |
| spearman_clr_d005 | same_platform | degree | 6 | 0.2104 | 0.0995 | 0.1781 |
| spearman_clr_d005 | same_platform | eigenvector | 6 | 0.1374 | 0.0914 | 0.0926 |
| spearman_clr_d005 | same_platform | betweenness | 6 | 0.1781 | 0.0868 | 0.1267 |
| spearman_clr_d010 | cross_crop | degree | 485 | 0.0171 | 0.0175 | 0.0037 |
| spearman_clr_d010 | cross_crop | eigenvector | 485 | -0.0132 | -0.0086 | -0.0113 |
| spearman_clr_d010 | cross_crop | betweenness | 485 | -0.0024 | -0.0087 | -0.0099 |
| spearman_clr_d010 | same_crop | degree | 235 | 0.0455 | 0.0445 | 0.0382 |
| spearman_clr_d010 | same_crop | eigenvector | 235 | 0.0035 | 0.0094 | -0.0037 |
| spearman_clr_d010 | same_crop | betweenness | 235 | 0.0059 | 0.0076 | 0.0025 |
| spearman_clr_d010 | same_platform | degree | 6 | 0.2573 | 0.1464 | 0.1940 |
| spearman_clr_d010 | same_platform | eigenvector | 6 | 0.1608 | 0.1534 | 0.1408 |
| spearman_clr_d010 | same_platform | betweenness | 6 | 0.1463 | 0.1501 | 0.1272 |
| spearman_clr_d020 | cross_crop | degree | 521 | 0.0266 | 0.0310 | 0.0115 |
| spearman_clr_d020 | cross_crop | eigenvector | 521 | -0.0041 | -0.0018 | -0.0096 |
| spearman_clr_d020 | cross_crop | betweenness | 521 | -0.0052 | -0.0072 | -0.0128 |
| spearman_clr_d020 | same_crop | degree | 254 | 0.0384 | 0.0314 | 0.0289 |
| spearman_clr_d020 | same_crop | eigenvector | 254 | 0.0057 | -0.0036 | 0.0032 |
| spearman_clr_d020 | same_crop | betweenness | 254 | 0.0113 | 0.0193 | 0.0045 |
| spearman_clr_d020 | same_platform | degree | 6 | 0.2673 | 0.1697 | 0.2111 |
| spearman_clr_d020 | same_platform | eigenvector | 6 | 0.1595 | 0.1408 | 0.1423 |
| spearman_clr_d020 | same_platform | betweenness | 6 | 0.1435 | 0.1080 | 0.1086 |

## Preliminary class tests

| Estimator | Role | Same platform | Same crop | Cross crop | Same-platform subset p |
| --- | --- | ---: | ---: | ---: | ---: |
| sparcc_d005 | degree | 0.3325 | 0.0412 | 0.0368 | 0.0001 |
| sparcc_d005 | eigenvector | 0.0434 | -0.0067 | -0.0104 | 0.2486 |
| sparcc_d005 | betweenness | 0.1477 | 0.0176 | 0.0112 | 0.0282 |
| sparcc_d010 | degree | 0.3414 | 0.0579 | 0.0459 | 0.0001 |
| sparcc_d010 | eigenvector | 0.0480 | 0.0147 | -0.0064 | 0.3145 |
| sparcc_d010 | betweenness | 0.0575 | 0.0111 | 0.0086 | 0.2170 |
| sparcc_d020 | degree | 0.3823 | 0.0703 | 0.0681 | 0.0001 |
| sparcc_d020 | eigenvector | 0.0873 | 0.0136 | -0.0080 | 0.0935 |
| sparcc_d020 | betweenness | 0.1173 | 0.0070 | -0.0073 | 0.0220 |
| spearman_clr_d005 | degree | 0.2104 | 0.0055 | 0.0120 | 0.0007 |
| spearman_clr_d005 | eigenvector | 0.1374 | 0.0238 | -0.0037 | 0.0370 |
| spearman_clr_d005 | betweenness | 0.1781 | 0.0118 | 0.0196 | 0.0044 |
| spearman_clr_d010 | degree | 0.2573 | 0.0455 | 0.0171 | 0.0001 |
| spearman_clr_d010 | eigenvector | 0.1608 | 0.0035 | -0.0132 | 0.0055 |
| spearman_clr_d010 | betweenness | 0.1463 | 0.0059 | -0.0024 | 0.0155 |
| spearman_clr_d020 | degree | 0.2673 | 0.0384 | 0.0266 | 0.0001 |
| spearman_clr_d020 | eigenvector | 0.1595 | 0.0057 | -0.0041 | 0.0073 |
| spearman_clr_d020 | betweenness | 0.1435 | 0.0113 | -0.0052 | 0.0201 |

## Interpretation guardrails

- Pair rows are not independent; class p-values are preliminary subset tests and require project-level permutation/bootstrap.
- Composition adjustment uses both projects' taxon abundance ranks.
- A positive same-platform value alone does not establish transfer; the same-crop and cross-crop contrasts are primary.
- This analysis is a gate: do not tune a GNN unless role transfer exceeds the taxon-label null and survives composition adjustment.
