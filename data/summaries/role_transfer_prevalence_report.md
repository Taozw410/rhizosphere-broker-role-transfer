# Prevalence-threshold sensitivity

| Role | Pair class | Estimator | 15% | 25% | 40% |
| --- | --- | --- | ---: | ---: | ---: |
| betweenness | cross_crop | sparcc | 0.0074 | 0.0123 | -0.0096 |
| betweenness | cross_crop | spearman_clr | 0.0103 | -0.0014 | 0.0055 |
| betweenness | same_crop | sparcc | 0.0023 | 0.0110 | 0.0007 |
| betweenness | same_crop | spearman_clr | -0.0015 | 0.0093 | -0.0039 |
| betweenness | same_platform | sparcc | 0.1840 | 0.0542 | -0.0155 |
| betweenness | same_platform | spearman_clr | 0.0917 | 0.1333 | -0.0439 |
| degree | cross_crop | sparcc | 0.0708 | 0.0459 | 0.0380 |
| degree | cross_crop | spearman_clr | 0.0173 | 0.0171 | 0.0190 |
| degree | same_crop | sparcc | 0.0739 | 0.0579 | 0.0455 |
| degree | same_crop | spearman_clr | 0.0372 | 0.0455 | 0.0299 |
| degree | same_platform | sparcc | 0.3731 | 0.3414 | 0.2678 |
| degree | same_platform | spearman_clr | 0.2392 | 0.2573 | 0.2138 |
| eigenvector | cross_crop | sparcc | 0.0080 | -0.0047 | -0.0140 |
| eigenvector | cross_crop | spearman_clr | -0.0005 | -0.0040 | 0.0017 |
| eigenvector | same_crop | sparcc | 0.0181 | 0.0158 | 0.0073 |
| eigenvector | same_crop | spearman_clr | -0.0004 | -0.0034 | 0.0185 |
| eigenvector | same_platform | sparcc | 0.1187 | 0.0825 | -0.0176 |
| eigenvector | same_platform | spearman_clr | 0.1705 | 0.1578 | -0.0006 |

The conclusion is considered robust only if the same-platform versus same-crop/cross-crop ordering persists under all three node definitions.
