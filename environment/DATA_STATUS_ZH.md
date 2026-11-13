# 数据状态与复现说明

## 1. 快照边界

源工作区：论文 6 项目根目录（本仓库的上游工作区）

主要源目录：

- `out_analysis/broker_transfer/`
- `out_analysis/`
- `scripts/`
- `meta/`
- `论文1-45项目分析/分析输出/`
- `论文3-core_hub/数据/`
- `论文3-core_hub/分析输出/`
- `论文4-多研究仿真/scripts/`

本目录保存的是论文6的可复核派生数据和分析材料，不是完整原始测序数据归档。
重新运行原脚本时，应恢复上述相对工作区结构；脚本中的输入路径按原项目结构
编写，不能假定本汇总目录可以原地直接执行。

## 2. 核心数据状态

| 数据 | 状态 | 说明 |
| --- | --- | --- |
| 45 项目筛选与平台集群 | 完整快照 | 45 项目、39 平台集群；用于解释 43 个可建网研究 |
| 建模范例特征矩阵 | 完整快照 | 1,192 个分析样本，2,025 个特征 |
| 分类学边表 | 完整快照 | GNN taxonomy graph 输入 |
| 43 个研究主网络 | 完整 | `study_networks/` 共 43 个 `.rds` |
| prevalence 15% 网络 | 完整 | `study_networks_prev015/` 共 43 个 `.rds` |
| prevalence 40% 网络 | 完整 | `study_networks_prev040/` 共 43 个 `.rds` |
| 四估计器角色矩阵 | 完整 | 1,068 类群、21,113 条 estimator-role 观察 |
| 仿真 | 完整 | `simulation/` 共 3 个结果文件 |
| 路线 B 模型 | 完整但阴性 | degree OOF R2=0.031；betweenness R2=-0.018 |
| 公共数据搜索元数据 | 完整快照 | ENA、NCBI、MGnify 查询结果 |

主分析中，独立单位是 platform cluster，不是样本或研究对。全部验证过程不得
改为随机拆样本。

## 3. 公共数据探针状态

### ENA rhizosphere

- 筛出 12 个独立候选 16S 项目，合计 927 个样本记录；
- 该清单是候选队列，不是已经完成处理的验证集；
- 正式使用前仍需依次筛查 primer region、read length、paired integrity、
  marker gene、genus annotation rate，并重新判定平台集群；
- 外部研究的 role value 不得用于阈值选择或模型拟合。

### 已下载文件

| 文件 | 字节数 | 状态 |
| --- | ---: | --- |
| `分析输出/public_probe/maize/ERR15978718_1.fastq.gz` | 3,725,482 | 完整；MD5 `e0919705b33fe2fdb0b574316f801d11`，与 ENA 一致 |
| `分析输出/public_probe/wheat/ERR15688434_1.fastq.gz.partial` | 204,800 | 部分下载；不可当作完整 FASTQ |
| `分析输出/public_probe/function_mgnify/ERP126695_taxonomy_abundances_SSU_v5.0.tsv` | 195,616 | 完整 |
| `分析输出/public_probe/function_mgnify/ERP126695_GO-slim_abundances_v5.0.tsv` | 19,663 | 完整 |

当前快照没有完整 rice probe FASTQ。Qiita legacy v2 接口返回 HTML fallback，
因此没有把 Qiita 作为主路线。

## 4. 软件环境

本次结果对应的主 Python 为项目运行环境中的 Python 3.12。

本次核验版本：

- Python 3.12.14
- PyTorch 2.15.0+cpu
- scikit-learn 1.9.1
- NumPy 2.3.5
- pandas 3.0.1
- matplotlib 3.11.2
- PyMuPDF 2.1
- CUDA 不可用

R 分析通过 Conda 环境中的 Rscript 调用。

## 5. 复现顺序

在原工作区结构中，建议按以下顺序执行：

1. 用 `scripts/build_study_role_matrix.R` 从研究网络对象导出角色矩阵；
2. 用 `scripts/run_full_broker_transfer_serial.ps1` 或 shard 包装脚本
   完成 43 个研究的角色重建；
3. 用 `scripts/combine_broker_role_shards.py` 合并分片；
4. 用 `scripts/analyze_broker_role_transfer.py` 计算研究对迁移；
5. 用 `scripts/analyze_transfer_uncertainty.py` 完成 bootstrap 和置换；
6. 用 `scripts/build_consensus_roles.py` 做估计器 consensus；
7. 用 `scripts/run_prevalence_sensitivity.ps1` 重跑 prevalence 敏感性；
8. 用 `scripts/simulate_broker_role_transport.py` 和
   `scripts/p4_network_benchmark.py` 完成已知真值仿真；
9. 用 `scripts/model_role_transportability.py` 复现路线 B；
10. 用 `scripts/gnn_ablation_pilot.py --mode all` 复现 logistic、图无关
    MLP 和小规模图消融；
11. 用 `scripts/audit_broker_manuscript.py` 和
    `scripts/audit_same_platform_pairs.py` 做最终审计。

## 6. 解释边界

- degree 的同平台信号主要反映平台/团队/实验室协议效应，不等同于普遍生态规律。
- betweenness 的同平台估计只基于 3–6 个研究对，区间宽且跨估计器不稳定。
- betweenness 的跨作物结果接近零；不得写“无差异”，应写“证据不足且区间窄
  地围绕零”。
- 仿真共享同一真值图，是 best-case stress test，不是真实数据复制。
- GCN 结果只针对本轮消息传递、池化、节点和图构造方式。
- 候选 stable broker 与同一语料既有分析相邻，不能称为独立发现。

## 7. 文件校验

`文件清单_SHA256.csv` 对快照文件逐一记录：

- 相对路径；
- 字节数；
- SHA-256；
- 原文件来源；
- 文件类别；
- 是否部分下载；
- 备注。

清单不包含自身。任何文件移动、修改或补充后，应重新生成清单，不能沿用旧哈希。

## 8. 路线 C 外部验证快照

2026-11-05 新增 `路线C外部队列/`，其边界如下：

- 结果前锁定 12 个外部项目、951 runs、927 samples 和 11 个保守平台集群；
- 12 个项目均完成 probe 的 16S/ITS/marker、引物、读长和质量筛查；
- PRJNA1005591 与 PRJNA1015669 因明确 ITS 信号在结果前排除；
- 其余 10 项完成 856 runs、1,592 个 FASTQ 的外部数据获取与 SRA 完整性检查；
- 原始外部 FASTQ/SRA 位于
  `out_analysis/route_c_external/04_raw_fastq/`，因体积较大未复制进本快照；
- DADA2 后 PRJEB98904 因属级 reads 比例 17.06% 低于 20% 排除；
- 最终矩阵包含 9 项目、495 样本，网络过滤后为 447 个分析样本；
- 完整外部网络包含 5,593 条 study-estimator-role 记录；
- project-block role-transfer 验证包含 1,083 条研究对记录；
- 跨作物 betweenness 平均 rho 为 0.007，development-to-external
  betweenness 约为 -0.010 至 0.023；
- 路线 C 已完成并支持 broker 非迁移边界结论。

路线 D 的功能层和路线 E 的跨群系扩展不参与路线 C 的纳入排除、训练、阈值、
网络构建或主 transfer 统计。

## 9. 路线 D 功能层与路线 E 扩展

### 路线 D

- discovery：MGYS00005731，24 个 taxonomy/GO 共同样本；
- replication：MGYS00006231，114 个共同样本；
- 候选：18 个既有 stable brokers + 13 个外部重复 top-20% taxa；
- discovery 805 个、replication 336 个 taxon-GO 检验；
- 33 个方向一致且两数据集 q≤0.10 的关联；
- 32 个由 Pseudolabrys、1 个由 Nocardioides 驱动；
- GO-slim 不含 UNMAPPED/UNINTEGRATED，因此是 mapped-GO 内部比例；
- 仅支持 exploratory functional potential，不支持属级功能、表达或因果。
- 加固分析建立 6 个 discovery-only GO modules，并使用 zero-inflated CLR 和
  rank partial correlation；
- 控制 assigned-genus depth、genus richness、mapped-GO depth、GO richness
  与 BP/MF/CC 类别比例；
- 每个候选 taxon 匹配最多 200 个 prevalence/abundance 邻近的非候选 genus；
- 两数据集、双变换、FDR 和 matched-null 同时成立的 pair 为 0；
- 原 33 个 term-level 复现关联不能升级为稳健功能模块。

### 路线 E

- 保存 rhizosphere、soil、human gut、marine 各 50 个 page-1 studies；
- 四代表性 study 的 MGnify v5 SSU taxonomy 已获取；
- pilot 使用每研究最多 400 个等距样本，共 1,314 样本、1,887 个 genus；
- 四估计器网络得到 610 条 study-estimator-role 记录；
- 每 biome 仅一个 study，达到 20 个共同可估计 taxa 的跨群系 pair 仅 1 个；
- pilot 不能支持 role 可迁移/不可迁移的正式结论；
- 正式扩展锁定 16 个独立 BioProject，4 个 biome 各 4 个研究；
- 特征空间限定为带 genus 标签的 `sk__Bacteria`；
- 1 个无细菌 genus 的 rhizosphere 研究被 marker gate 排除并补入 1 个独立研究；
- 最终 13 个可建网研究：rhizosphere 3、soil 3、human gut 4、marine 3；
- 1,755 个网络合格样本、3,461 条 role 和 43 个 estimator-pair 记录；
- 共识 cross-biome degree/eigenvector/betweenness 均接近零；
- 两估计器在 cross-biome betweenness 上方向不一致，degree 弱信号在组成调整
  后消失；
- 正式路线 E 支持边界结果，不支持跨群系 role transfer；不并入路线 C。

## 10. 审稿修订统计补充（2026-11-13）

本轮修改针对编辑和两位审稿人的核心意见，新增结果均保存在论文目录的修订分析快照中：

- 预设最小有意义效应为 |ρ| = 0.10；
- 使用 4,000 次 study-block bootstrap 计算 90% equivalence interval 和
  近似 80% power 的最小可检测效应；
- development cross-crop 和 development-to-external betweenness 在四个估计器
  中全部支持 [-0.10, 0.10] 范围内的等效性；
- external cross-crop betweenness 只有 CLR-Spearman 达到等效性，其余三个
  估计器保持 inconclusive；
- development 同平台 degree 的 partial ρ 为 0.194-0.280，同作物 0.005-0.038，
  跨作物 0.004-0.031；BH 最小 q = 0.060，因此改称统计上脆弱的
  directionally consistent signal；
- 补报共享 taxa 分布、有限节点 Jaccard 零分布、权重敏感性和 review-flagged
  study 的排除敏感性；
- 新增按实证 n/p 分位设置的模拟：CLR-Spearman 仍接近零，SparCC-like 和
  MB-like 恢复正值迁移；GLasso 只有 median 情景形成 3 个可估计 pair；
- 18 个旧候选在 9 个外部网络中的 candidate-minus-noncandidate betweenness
  为 -0.098 至 -0.004，不支持外部富集；
- 标题删除无直接支持的 “rare”，统一使用 study 和 transfer/generalization；
- 匿名主稿删除具体平台地点；
- 生成修订后的通用匿名主稿和题名页，行号、PAGE 域、表格跨页重复和逐页
  Word/PDF 核验均通过。
