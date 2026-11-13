# Same-platform pair audit

| Cluster | Crop | Projects | Centre | Site | System | Primer / amplicon | Samples | Confidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GX_CORNELL_MAIZE_2017 | maize | PRJEB21590; PRJEB21600 | Cornell University;USA;CORNELL | USA (45) vs USA (27) | field | V4/253 vs V4/253 | 30 vs 27 | high |
| GX_NEIGAE_MAIZE | maize | PRJNA633917; PRJNA781096 | Northeast Institute of Geography and Agroecology | China:Harbin,Heilongjiang Province (12); China:Wenshan Zhuang and Miao Autonomous Prefecture,Yunnan Province (12); China:Tumd Right Banner,Inner Mongolia Autonomous Region (12); China:Puyang,Henan Province (12) vs China:Gongzhuling, Jilin Province (162) | growth chamber vs field | V3-V4/481 vs V3-V4/425 | 30 vs 30 | medium |
| GX_ROTHAMSTED_WHEAT | wheat | PRJNA454003; PRJNA601112 | Rothamsted Research | United Kingdom (51) vs United Kingdom (24) | pot/greenhouse vs field | V4/253 vs 515F/806R/253 | 30 vs 24 | high |
| GX_UNL_BG_MAIZE_2021 | maize | PRJNA771711; PRJNA771712 | University of Nebraska-Lincoln | USA:Nebraska (882) vs USA:Nebraska (1000) | field | 515F/806R/253 vs 515F/806R/253 | 30 vs 30 | high |
| GX_YZU_RICE_CLIMATE | rice | PRJNA596848; PRJNA665860 | yangzhou unversity vs Yangzhou University | China:gongzhuling (18); China:Wuchang (18); China:Changchun (18) vs China:changchun (12); China:gongzhuling (12); China:wuchang (12) | field | 338F/806R/429 vs 338F/806R/429 | 21 vs 22 | medium |
| GX_YZU_WHEAT_CD | wheat | PRJNA607209; PRJNA661129 | Yangzhou University | China:Jiangsu, Yangzhou | field | 515F/806R/441 vs 515F/806R/456 | 30 vs 26 | medium |

This table is a provenance audit, not proof that the two projects are independent replicates. Any pair with a material difference in site, year, design lineage or primer region should be discussed explicitly in the same-platform sensitivity analysis.

## Pair-specific role transfer

| Pair | Estimator | Degree | Eigenvector | Betweenness | Top-20 Jaccard |
| --- | --- | ---: | ---: | ---: | ---: |
| GX_CORNELL_MAIZE_2017 | sparcc | 0.1770 | -0.0361 | -0.0275 | 0.1053 |
| GX_CORNELL_MAIZE_2017 | spearman_clr | 0.0259 | 0.0773 | -0.0098 | 0.1892 |
| GX_NEIGAE_MAIZE | mb_adj | 0.1389 | -0.0772 | -0.2086 | 0.1250 |
| GX_NEIGAE_MAIZE | sparcc | 0.0068 | -0.0530 | -0.2875 | 0.0000 |
| GX_NEIGAE_MAIZE | spearman_clr | 0.1135 | -0.0742 | 0.0060 | 0.0476 |
| GX_ROTHAMSTED_WHEAT | glasso_wi | 0.2155 | -0.0007 | 0.0766 | 0.1724 |
| GX_ROTHAMSTED_WHEAT | mb_adj | 0.2615 | 0.1585 | 0.0844 | 0.1294 |
| GX_ROTHAMSTED_WHEAT | sparcc | 0.4320 | 0.1024 | 0.0359 | 0.1169 |
| GX_ROTHAMSTED_WHEAT | spearman_clr | 0.1686 | 0.1764 | 0.2025 | 0.1880 |
| GX_UNL_BG_MAIZE_2021 | glasso_wi | 0.6074 | 0.4844 | 0.5304 | 0.3846 |
| GX_UNL_BG_MAIZE_2021 | mb_adj | 0.2988 | -0.4198 | 0.0891 | 0.1034 |
| GX_UNL_BG_MAIZE_2021 | sparcc | 0.5010 | 0.3743 | 0.3585 | 0.1712 |
| GX_UNL_BG_MAIZE_2021 | spearman_clr | 0.4825 | 0.4416 | 0.4814 | 0.3750 |
| GX_YZU_RICE_CLIMATE | mb_adj | 0.2483 | 0.0101 | 0.0211 | 0.1818 |
| GX_YZU_RICE_CLIMATE | sparcc | 0.3446 | 0.1590 | -0.0345 | 0.1290 |
| GX_YZU_RICE_CLIMATE | spearman_clr | 0.1242 | -0.2467 | -0.0924 | 0.0857 |
| GX_YZU_WHEAT_CD | glasso_wi | 0.2661 | -0.5636 | 0.0011 | 0.0000 |
| GX_YZU_WHEAT_CD | mb_adj | 0.2906 | 0.3263 | -0.2029 | 0.0909 |
| GX_YZU_WHEAT_CD | sparcc | 0.5869 | -0.0517 | 0.2801 | 0.1351 |
| GX_YZU_WHEAT_CD | spearman_clr | 0.6293 | 0.5721 | 0.2119 | 0.2222 |
