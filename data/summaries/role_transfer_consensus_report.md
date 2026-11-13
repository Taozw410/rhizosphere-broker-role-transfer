# Cross-study transfer of taxon network roles

## Data

- Studies: 43
- Taxa with at least one estimable role: 1068
- Estimator-specific role rows: 7114
- Primary role: within-study percentile of degree-preserving-null betweenness z.

## Role transfer by pair class

| Estimator | Pair class | Role | Pairs | Mean rho | Median rho | Mean partial rho |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| consensus | cross_crop | degree | 510 | 0.0379 | 0.0513 | 0.0102 |
| consensus | cross_crop | eigenvector | 510 | -0.0139 | -0.0141 | -0.0119 |
| consensus | cross_crop | betweenness | 510 | -0.0078 | -0.0080 | -0.0072 |
| consensus | same_crop | degree | 252 | 0.0499 | 0.0389 | 0.0343 |
| consensus | same_crop | eigenvector | 252 | 0.0131 | 0.0173 | 0.0122 |
| consensus | same_crop | betweenness | 252 | 0.0121 | 0.0238 | 0.0098 |
| consensus | same_platform | degree | 6 | 0.3468 | 0.3166 | 0.2405 |
| consensus | same_platform | eigenvector | 6 | 0.1078 | 0.0875 | 0.0834 |
| consensus | same_platform | betweenness | 6 | 0.0678 | 0.1360 | 0.0489 |

## Preliminary class tests

| Estimator | Role | Same platform | Same crop | Cross crop | Same-platform subset p |
| --- | --- | ---: | ---: | ---: | ---: |
| consensus | degree | 0.3468 | 0.0499 | 0.0379 | 0.0001 |
| consensus | eigenvector | 0.1078 | 0.0131 | -0.0139 | 0.0588 |
| consensus | betweenness | 0.0678 | 0.0121 | -0.0078 | 0.1795 |

## Interpretation guardrails

- Pair rows are not independent; class p-values are preliminary subset tests and require project-level permutation/bootstrap.
- Composition adjustment uses both projects' taxon abundance ranks.
- A positive same-platform value alone does not establish transfer; the same-crop and cross-crop contrasts are primary.
- This analysis is a gate: do not tune a GNN unless role transfer exceeds the taxon-label null and survives composition adjustment.
