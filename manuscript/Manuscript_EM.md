# Broker-like network roles of rhizosphere bacteria do not transfer across independent ribosomal ribonucleic acid gene amplicon studies

ZiWei Tao1,*, Jian Xie1, Fan Yang2

1. Guangxi University of Science and Technology, Guangxi Colleges and Universities Key Laboratory of Intelligent Computing and Distributed Information Processing, Liuzhou 545006, Guangxi, P.R. China

2. Zhejiang University of Water Resources and Electric Power, 310018, P.R. China

*Correspondence: ZiWei Tao, taozw@gxust.edu.cn; ORCID 0000-0003-0310-748X.

## Abstract

Co-occurrence networks are widely used to nominate central and broker-like microbial taxa, but whether node-level roles persist across studies is unclear. We reconstructed one network per study for 43 development and nine pre-locked external rhizosphere studies of maize, rice and wheat using four association estimators and degree-preserving nulls. No random sample split was used. Across 1,068 taxa and 21,113 taxon-level observations, degree rank was more concordant between studies from the same platform (mean Spearman rho, 0.248-0.363) than between cross-crop studies (0.017-0.058), but weakened after multiplicity correction and abundance adjustment. Betweenness-based broker rank did not generalize across unrelated studies: means were -0.043 to 0.203 for same-platform pairs and close to zero otherwise. In external studies, cross-crop betweenness transfer ranged from -0.030 to 0.031 and development-to-external transfer from -0.010 to 0.023. Development-cohort equivalence tests largely excluded absolute rho values of 0.10 or greater for unrelated-study broker transfer, whereas some external intervals remained imprecise. External SparCC degree transfer was 0.115 before and 0.014 after abundance adjustment. Simulations reproduced role instability under empirical sample sizes. Public 16S data provide a weak, composition-linked degree signal but no transferable broker-rank biomarker.

## Keywords

rhizosphere microbiome; co-occurrence network; network reproducibility;
broker taxa; betweenness; 16S rRNA; cross-study generalization

## Introduction

Rhizosphere microbial communities are frequently represented as co-occurrence
networks, and node centrality is then used to nominate taxa that organize or
bridge the inferred community (Faust & Raes 2012; Xiong et al. 2021;
Röttjers & Faust 2018). Such nominations have ecological
appeal because a taxon that occupies a central network position may influence
many community members. However, co-occurrence describes statistical
association rather than demonstrated interaction, and a network is estimated
from a particular set of samples, preprocessing choices and modelling
assumptions (Blanchet et al. 2020). A centrality ranking is therefore a
property of an inferred network; whether it is also a property of a taxon must
be demonstrated.

The distinction between occupancy and network position is especially important
for rare taxa. Core taxa are frequently equated with ecological importance, yet
core status measures prevalence rather than connectivity. Conversely, a rare
non-core taxon can have high betweenness if it links otherwise separated
modules. Analyses of rhizosphere networks have highlighted central and
connector-like taxa (Xiong et al. 2021), but descriptive agreement does not
establish that the same taxon will occupy the same role in a new study. Hub
and keystone are also not equivalent:
centrality is a topological description, whereas keystone status is a
dynamical or functional claim (Berry & Widder 2014; Banerjee et al. 2018).
The unresolved question is therefore not whether a broker can be found in one
network, but whether a broker-like role generalizes to an unseen study.

Cross-study public 16S data provide a direct test. Large archives now contain
multiple independent studies of the same crops, and harmonized reanalysis can
place them in a shared genus-level feature space. Such data also introduce
strong study effects: geography, trial system, sequencing region, taxonomic
resolution and sample processing covary. Prior work has documented
study-dependent variation in microbial distance-decay relationships and in the
interpretation of reprocessed public 16S data (Clark et al. 2021;
Kang et al. 2021).
What remains untested is the node-level question: among taxa that can be
estimated in both networks, does their role rank transfer?

Here we reconstructed direct per-study networks for 43 development studies and
nine newly processed external studies, and evaluated the cross-study
generalization of three node-level roles: degree, eigenvector centrality and
betweenness-based broker rank. We separated same-platform pairs, same-crop
pairs and cross-crop pairs. The external studies were fixed before any external
network was constructed, processed with the development pipeline without
retuning, and never used for feature selection, threshold selection or model
fitting. We used four association estimators, degree-preserving nulls,
study-block resampling, study-label permutation, equivalence testing and
precision analysis. We repeated the development analysis across an estimator
consensus, edge-density settings and prevalence thresholds. This design
distinguishes network properties that are reproducible within a platform from
roles that generalize to unrelated studies, and it keeps external-to-external
validation separate from development-to-external prediction.

## Experimental Procedures

### Study set and feature space

We used a 45-study rhizosphere 16S rRNA gene corpus assembled from public
sequence repositories for this study. Studies represented maize, rice and
wheat. Genus-level features were taken from the harmonized feature matrix and
every study was analysed separately; no network was learned by pooling samples
across studies. We filtered samples
to total reads >=5,000, retained genus-level features, required at least eight
samples after genus-read filtering, and required at least 15 genera with
within-study prevalence >=25% for the primary analysis.

For each study, the rarefaction depth was min(5,000, the 10th percentile of
genus-level reads). Samples below that depth were excluded before inference.
Analyses across 15%, 25% and 40% prevalence thresholds tested whether the
result depended on the node definition. This genus-level harmonization is a
necessary cross-region compromise, but it can obscure ASV-level role
heterogeneity. A matched ASV-level sensitivity analysis was not estimable for
the full corpus because the represented amplicon regions differ.

Across the 43 network-eligible development studies, sample counts ranged from
10 to 35 (median 27), retained node counts from 37 to 370 (median 145), and
sample-to-node ratios from 0.046 to 0.703 (median 0.161).

### External cohort lock and processing

The external cohort was selected from public rhizosphere 16S studies that did
not overlap the 45-study development corpus and was locked before any external
network or role was constructed. The lock contained 12 studies, 11 conservative
platform clusters, 951 runs and 927 biological samples. Studies sharing a
centre, study system and sequencing lineage were grouped: PRJNA1082480 and
PRJNA1095845 were assigned to the same platform cluster. Crop, centre,
sequencing layout and accession identifiers were recorded before outcome
analysis. The registry and a SHA-256 lock were written before external networks
were constructed; no OSF preregistration was created.

Exclusion rules were outcome-blind. Whole-read marker screening excluded
PRJNA1005591 and PRJNA1015669 because ITS signatures dominated and 16S was not
supported. The remaining ten studies were processed with the development
Cutadapt, DADA2 and SILVA pipeline. PRJDB13616, PRJDB19884 and PRJEB98904 were
provisionally included but required at least 20% non-NA genus-level reads after
taxonomy. PRJEB98904 had 17.1% and was excluded; PRJDB19884 had 24.5% and
was retained with a review flag. No external role or model performance entered
these decisions.

Nine studies yielded external networks and represented eight platform
clusters. Their samples were projected onto the frozen 2,025-feature vocabulary
from the development matrix, using the same genus-primary, family-fallback and
pooled unassigned rules. The matrix contained 495 samples; 447 passed network
eligibility. External networks used total reads >=5,000, genus features,
within-study prevalence >=25%, dense-estimator top-10% thresholding, the largest
connected component and 20 degree-preserving null graphs, with no retuning.
Study and platform cluster, rather than sample or pair row, defined the
independent validation unit. No random sample split was used.

### Network inference

We inferred four association matrices per study:

- SparCC;
- Spearman correlation on CLR-transformed counts;
- SPIEC-EASI Meinshausen-Buhlmann (MB);
- SPIEC-EASI graphical lasso (GLasso).

These methods estimate different quantities: SparCC and CLR-Spearman summarise
co-variation, whereas MB and GLasso estimate sparse conditional dependencies
(Friedman & Alm 2012; Kurtz et al. 2015; Weiss et al. 2016; Hirano & Takemoto
2019).

Sparse estimates used the non-zero refitted adjacency. Dense estimates were
converted to networks by retaining the top 10% of absolute off-diagonal
associations in the primary analysis. The dense sensitivity analysis repeated
this step at 5%, 10% and 20%. Components were inspected separately; role
metrics were computed in the largest connected component, and a network was
considered unevaluable if the component contained fewer than 10 nodes.

### Node-level network roles

For each estimable network we computed degree, eigenvector centrality and
betweenness. Degree was standardized within each network. Betweenness and
eigenvector values were compared with 20 degree-preserving rewired graphs. The
null z statistic used the median and either 1.4826 times the median absolute
deviation or the standard deviation when MAD was zero, clipped to [-10, 10].
Only nodes in the largest connected component received betweenness and
eigenvector scores.

The primary broker metric was the within-study percentile of betweenness null z.
This percentile is the target of study-pair transfer analyses. Degree and
eigenvector were secondary role axes. A four-estimator consensus role was
computed by averaging the available estimator-specific percentile or z values
within each study before pair comparison.

### Study pairs and transfer statistics

Studies were assigned to the predefined platform clusters. The full
45-study corpus contained 39 clusters; 37 were represented among the 43
network-eligible studies. Pairs were classified as same-platform, same-crop
or cross-crop. For each estimator and
study pair, transfer was the Spearman rank correlation between the two studies
on taxa that were estimable in both networks; pairs with fewer than 20 common
taxa were excluded from that estimator comparison.

Abundance-adjusted sensitivity used partial Spearman correlations after
regressing the rank of each role vector on the rank-transformed mean abundances
of both studies. Top-20% broker membership was compared with Jaccard overlap.
We repeated summaries using equal pair weights and weights proportional to the
number of shared taxa. The finite-node expectation for random top-20% overlap
was calculated from the hypergeometric distribution for each pair's shared-taxon
count.

Development-to-external and external-to-external transfer were analysed as
separate estimands. For development-to-external validation, development role
profiles and thresholds were frozen before the external matrices were opened
for role analysis, and external studies were never used to refit the role
definition. External pair classes were computed from the locked platform and
crop registry. Because only one external same-platform pair was available, it
was reported descriptively and was not treated as an external positive-control
estimate.

### Uncertainty and permutation

Study-block bootstrap resampled studies with replacement and formed pair
weights as the product of the two study weights. This preserves the observed
pair graph while representing uncertainty at the level of the independent
study rather than the number of pair rows.

Study-label permutation retained the study-pair graph and exchanged role
profiles among studies within each crop. The observed statistic and every null
statistic were computed with the same rank-normalized projection. Two-sided
equivalence was not assumed; one-sided p values were reported for the
pre-specified positive transfer direction. BH correction was applied across the
12 estimator-by-role same-platform contrasts. We report the minimum attainable
P value for each permutation test.

For equivalence testing, the smallest effect of interest was prespecified as
|ρ| = 0.10. Equivalence was considered supported only when the 90%
study-block bootstrap interval lay entirely within [-0.10, 0.10]. Precision
was summarized as the approximate absolute mean ρ detectable with 80% power,
2.8 times the study-block bootstrap standard deviation. These analyses are
reported for each estimator, role and contrast; absence of equivalence support
is described as inconclusive.

### Candidate benchmark

The 18 candidate stable brokers from the preceding descriptive analysis were
treated as a fixed hypothesis list, not as training labels. Their selection
overlapped the development corpus, so the development comparison is
corpus-dependent. For each study and estimator in which a candidate was
estimable, we compared its betweenness percentile with the non-candidate mean.
Study-level differences were then evaluated in the nine external networks,
where the candidate list was fixed before external role calculation.

### Robustness setting

Edge density was tested at 5%, 10% and 20% for dense estimators. Prevalence was
tested at 15%, 25% and 40% for SparCC and CLR-Spearman. Consensus roles and
top-20% broker overlap were computed for the primary networks. The six
same-platform pairs were audited for centre, site, paper year, system, primer,
modal amplicon length and sample count.

### Known-truth role-transfer simulation

We generated Gaussian precision matrices from a sparse graph generator in which
a single true graph was sampled repeatedly as independent studies with
study-specific baselines and study-level latent shifts. Sequencing depths
followed a log-normal distribution centred at 10,000 reads, and zero generation
depended on sample-specific abundance.

Scenarios were placed at the 25th, 50th, 75th and 95th percentiles of the
observed development distribution: 20 samples with 115 nodes, 27 with 145, 30
with 223 and 30 with 338. Each scenario used one true graph and six independent
studies, producing 15 study pairs. We evaluated CLR-Spearman, a SparCC-like
iterative CLR covariance correction, an MB-like node-wise L1 regression and a
regularized Gaussian graphical model. The MB-like and GLasso analyses are
algorithmic approximations of the empirical estimators, not exact SpiecEasi
implementations.

Maps were thresholded at the top 10% of absolute associations. Transfer was the
Spearman correlation of estimated degree, eigenvector and betweenness ranks
between pairs of studies sharing the same true graph.

### Exploratory metadata model

Pair-level transfer was modelled with ridge regression and a
random-forest regressor. Predictors were available before target-study role
inspection and included platform, crop, centre, country, system and primer
matches; coordinate distance and publication-year gap; sample count, node
count, sample-to-node ratio and LCC fraction; composition similarity; number of
common taxa; and estimator identity. No target-study centrality or observed
role-transfer value entered the feature set.

For each held-out platform cluster, all pairs containing either endpoint
cluster were excluded from training and then predicted out of fold. Pair
predictions obtained from the two endpoint-held-out folds were averaged before
computing R², MAE and predicted-versus-observed Spearman correlation. With only
three to six same-platform pairs, this model is exploratory and cannot separate
genuine absence of predictive information from insufficient positive training
examples.

### Software

Network inference used R 4.5.3 with SpiecEasi, vegan, Matrix and igraph
(Csárdi & Nepusz 2006).
Study-pair aggregation, bootstrap, permutation and reporting used Python 3.12
with NumPy, pandas, SciPy and scikit-learn. Random seeds and per-study network objects were
retained for reproducibility. Upstream amplicon processing used DADA2,
Cutadapt and SILVA as described in the source study (Callahan et al. 2016;
Martin 2011; Quast et al. 2013).

## Results

### A direct per-study role matrix across 43 rhizosphere studies

From 45 selected studies, 43 yielded networks with sufficient samples and
genus-level features for role estimation. The eligible studies represented
maize, rice and wheat and covered 37 platform clusters. The original corpus
contained 39 platform clusters; the two studies excluded here were singleton
clusters. Across the four
estimators, 1,068 taxa had at least one estimable network role and contributed
21,113 study-estimator-role observations. Thirty-one studies yielded all four
estimators, nine yielded three and three yielded two (Fig. 1 and Table 1).

For each study and estimator, we constructed one network after within-study
rarefaction and prevalence filtering. Degree measured direct connectivity,
eigenvector centrality measured embedding within the dominant connected
structure, and betweenness was converted to a within-study percentile after
comparison with degree-preserving null graphs. Taxa were compared only where
the same taxon was estimable in both networks of a study pair. Study pairs were
classified before outcome analysis as same-platform, same-crop or cross-crop.

### A pre-locked external cohort yields nine independently processed studies

We prespecified 12 external studies before constructing any external network.
The locked cohort contained 11 conservative platform clusters, 951 sequencing
runs, 927 biological samples and four studies per crop, with no overlap with
the 45-study development corpus. Primer and marker screening excluded two
fungal ITS amplicon studies (95 samples) before DADA2. The remaining 10 studies
were processed with the same primer, DADA2, SILVA and feature-binning rules
used for the development corpus. Of the 832 remaining biological samples, 495
formed usable genus-level feature profiles after run availability, read
filtering and feature construction; 447 passed network eligibility. In one
study (PRJEB98904), only 17.1% of reads were assigned at genus level, below the
prespecified 20% threshold, and the study was excluded. One study
(PRJDB19884) had 24.5% genus-level reads, was retained with a review flag and
was evaluated in a sensitivity analysis.

Nine studies representing eight external platform clusters yielded feature
matrices and networks: four rice, two maize and three wheat studies. They
contributed 5,593 taxon-level observations across study, estimator and taxon
and 1,083 study-pair records across all validation estimands. PRJNA1082480 and
PRJNA1095845 were conservatively assigned to the same external platform
cluster, creating the cohort's only same-platform pair. No random sample split
was used, and no external role was used to exclude a study.

### Degree rank is directionally consistent within a platform but statistically fragile

Degree rank showed a consistent ordering across study-pair classes. Same-platform
transfer ranged from 0.248 to 0.363 across SparCC, CLR-Spearman, MB and GLasso.
In contrast, same-crop transfer ranged from 0.023 to 0.058 and cross-crop
transfer from 0.017 to 0.057 (Fig. 2 and Table 2). The direction was consistent
across all four estimators, but the same-platform estimate was based on only
three to six evaluable pairs.

Adjusting for taxon abundance ranks reduced same-platform degree transfer to
0.194-0.280. Same-crop and cross-crop partial estimates ranged from 0.005 to
0.038 and from 0.004 to 0.031, respectively. Across estimator pairs, the
5th-95th percentile of shared taxa was 39-240 for same-platform, 21-143 for
same-crop and 20-148 for cross-crop comparisons. Weighting pair correlations by
the number of shared taxa did not change the direction of the result, although
individual estimates changed by up to 0.109.

Study-label permutation, which retained the observed pair graph and exchanged
role profiles among studies within each crop, gave one-sided P values of 0.005,
0.010, 0.036 and 0.150 for SparCC, CLR-Spearman, MB and GLasso. BH correction
was applied across the 12 estimator-by-role same-platform contrasts and gave a
minimum q value of 0.060. The minimum attainable P value was 0.050 for GLasso,
which had 19 unique permutations, and approximately 0.005 for the other
estimators. The within-platform degree result is therefore directionally
consistent but statistically fragile; it is not treated as a definitive
positive control.

The four-estimator consensus showed the same pattern. Consensus same-platform
degree transfer was 0.347 (95% study-block bootstrap CI 0.086 to 0.627),
compared with 0.050 (0.016 to 0.085) for same-crop and 0.038 (0.012 to 0.065)
for cross-crop pairs. Degree therefore captured a property of the inferred
network that was reproducible within, but not across, platforms.

### Betweenness-based broker rank does not generalize across unrelated studies

Betweenness was converted to the within-study percentile of a null z score:
(observed betweenness minus the median of 20 degree-preserving null networks)
divided by a robust null scale, clipped to [-10, 10]. Only taxa in the largest
connected component were scored. Same-platform transfer varied by estimator
from -0.043 to 0.203, while same-crop ranged from 0.009 to 0.051 and cross-crop
from -0.005 to 0.012. The same-platform values were unstable: MB was negative,
and GLasso and CLR-Spearman had only three and six evaluable pairs.

After partialling out taxon abundance ranks in both studies, same-platform
betweenness transfer was 0.004 for SparCC, 0.118 for CLR-Spearman, -0.032 for
MB and 0.149 for GLasso. Same-crop and cross-crop partial estimates remained
between -0.009 and 0.050. The same-platform intervals were wide and included
zero for SparCC, CLR-Spearman and MB.

Eigenvector centrality likewise showed no general cross-study signal.
Same-platform transfer ranged from -0.027 to 0.158, whereas same-crop and
cross-crop means ranged from -0.003 to 0.016 and from -0.005 to 0.010. The
partial same-platform estimate also changed sign among estimators (-0.081 to
0.144).

Top-20% broker membership followed the same pattern. Mean Jaccard overlap among
same-crop pairs ranged from 0.126 to 0.148 and among cross-crop pairs from 0.122
to 0.149. The finite-node expectation for two independent random 20% subsets
was approximately 0.116. Same-platform overlap exceeded this expectation for
GLasso (0.186) and CLR-Spearman (0.185), but not for MB (0.126) or SparCC
(0.110; Table 3).

Averaging across estimators before comparison did not yield a transferable
broker signal. Consensus same-platform betweenness transfer was 0.068 (95% CI
-0.261 to 0.338), compared with 0.012 (-0.023 to 0.046) for same-crop and
-0.008 (-0.033 to 0.017) for cross-crop pairs. Consensus top-20% Jaccard was
0.132, 0.128 and 0.122 for the three pair classes.

### Equivalence and precision bound the negative result

We defined the smallest effect of interest as |ρ| = 0.10 and used a TOST-style
rule: equivalence was declared only when the 90% study-block bootstrap
interval lay entirely within [-0.10, 0.10]. For betweenness, all four
cross-crop development intervals and all four development-to-external intervals
met this criterion. In the development same-crop class, MB, SparCC and
CLR-Spearman met the criterion, whereas GLasso remained inconclusive.
External-to-external cross-crop equivalence was supported only for
CLR-Spearman; the other three estimators remained too imprecise.

Approximate 80% power to detect a nonzero mean ρ corresponded to 0.037-0.106
for development cross-crop and development-to-external betweenness, and
0.119-0.398 for external-to-external comparisons (Table 5). The data therefore
exclude moderate betweenness transfer in the larger development comparisons,
but they do not prove exact zero transfer or exclude effects smaller than 0.10.

### The external cohort preserves a weak degree signal and no broker-transfer signal

External-to-external cross-crop betweenness transfer was close to zero for all
four estimators: mean ρ was 0.031 for GLasso, -0.030 for MB, 0.007 for SparCC
and 0.021 for CLR-Spearman, and every study-block interval included zero
(Fig. 3 and Table 3).
Partialling the abundance ranks of both studies changed these estimates to
0.003, -0.025, 0.007 and -0.006. Development-to-external betweenness transfer
was similarly small, ranging from -0.010 to 0.023 across estimators. A
development-derived taxon score tested separately in each external study
produced mean betweenness correlations from -0.029 to 0.103, without a
consistent positive broker signal.

Degree showed the same estimator dependence seen in the development corpus.
For external cross-crop pairs, SparCC degree transfer was 0.115 (95%
study-block interval 0.030-0.195), but the composition-adjusted estimate was
0.014. The other external cross-crop degree estimates ranged from 0.007 to
0.075, and development-to-external degree estimates ranged from 0.029 to 0.075.
The development-derived degree score produced mean correlations of 0.106-0.217
across estimators. This is evidence of a weak degree relationship, not evidence
that a broker ranking is transferable.

The single external same-platform pair could not serve as a platform-matched
positive control. Across estimators, its betweenness transfer ranged from
-0.119 to 0.255 and its degree transfer from -0.030 to 0.205. With one pair,
between-pair variability cannot be separated from a platform-matched effect.
The external evidence therefore supports the broker-generalization boundary but
cannot estimate how often a matched external platform would reproduce degree or
betweenness.

Removing the review-flagged study did not change the external cross-crop
betweenness conclusion. SparCC changed from 0.007 to 0.018 and CLR-Spearman
from 0.021 to 0.028; GLasso and MB were unchanged because that study did not
contribute estimable pairs under those estimators.

### The boundary survives edge density and prevalence choices

Role definitions can change which taxa appear central. We therefore recomputed
dense-network roles at 5%, 10% and 20% edge densities. Same-platform betweenness
transfer was 0.058-0.148 for SparCC and 0.143-0.178 for CLR-Spearman
across these settings, whereas same-crop transfer remained 0.006-0.018 and
cross-crop transfer -0.007 to 0.020. Same-platform degree transfer remained
0.211-0.382, and same-crop/cross-crop degree transfer remained below 0.071.

We next varied the within-study prevalence threshold from 15% to 25% and 40%.
Same-platform degree transfer remained 0.239-0.373 for SparCC and 0.214-0.257
for CLR-Spearman, with same-crop and cross-crop transfer no greater than 0.074.
Same-platform betweenness transfer changed from -0.016 to 0.184 for SparCC and
from -0.044 to 0.133 for CLR-Spearman. Same-crop and cross-crop betweenness
remained between -0.004 and 0.011.

The degree ordering was stable across all settings. The broker signal changed
sign and magnitude with the node definition and never produced a general
cross-study signal.

### A known-truth simulation reproduces role instability when the graph is identical

To separate study differences from estimation noise, we simulated independent
studies from the same true Gaussian graph. Scenarios were parameterized at the
25th, 50th, 75th and 95th percentiles of the empirical study distributions:
20, 27, 30 and 30 samples with 115, 145, 223 and 338 nodes. Each scenario used
one true graph and six independent studies, yielding 15 study pairs per
estimable method.

Across these scenarios, CLR-Spearman degree transfer remained near zero
(-0.040 to 0.024), and betweenness transfer ranged from -0.031 to 0.024.
SparCC-like degree transfer ranged from 0.438 to 0.514, MB-like degree transfer
from 0.216 to 0.434 and betweenness transfer from 0.192 to 0.429. GLasso
produced an estimable set of three study pairs only in the median-size
scenario, where degree and betweenness transfer were 0.325 and 0.317. The
sparse GLasso output precluded a general comparison.

The CLR result in simulations and the higher empirical within-platform
CLR-Spearman degree value are not necessarily contradictory. In the
simulation, studies shared the same graph but differed in study-level baselines,
zero generation and realized rank structure. CLR-Spearman did not recover a
common node ranking under those conditions, even with an identical graph.
The empirical within-platform concordance may therefore include shared
compositional or study-lineage structure that is absent from the simulated
studies. It is not evidence that CLR-Spearman recovers a common latent topology.

Increasing sample size did not produce a general CLR recovery. SparCC-like and
MB-like estimators retained positive rank transfer, but the GLasso comparison
was too sparse for a firm conclusion. Because the true graph did not differ
between studies, these results support a role for estimator choice, n << p
composition and network representation in the instability of path-based roles.

### Metadata predictors have limited and non-independent support

We tested whether transfer could be predicted before inspecting the
target-study role, using platform and crop matches, system and primer matches,
coordinate distance, sample count, node count, sample-to-node ratio, LCC
fraction, composition similarity and estimator identity. Every platform cluster
was held out together with all pairs touching it.

Out-of-fold random-forest prediction was weak for degree (R² = 0.031;
predicted-observed ρ = 0.145), and was negative for eigenvector (R² = -0.042)
and betweenness (R² = -0.018; ρ = 0.019). Ridge models were similar. This
analysis is exploratory: only three to six same-platform pairs were available,
so a cluster-held-out learner had few positive examples from which to estimate
when transfer should occur. The negative R² values do not establish that
metadata contain no information.

### Broker-like signal is concentrated in one heterogeneous platform pair

The six same-platform pairs were not equivalent replicates. Two were
high-confidence field comparisons with matching V4 amplicons. The other pairs
differed in experimental system, amplicon length or platform confidence.
Pair-specific provenance and transfer values are supplied in the source data.

The strongest same-platform betweenness values were also concentrated in one
pair. For GLasso, the three evaluable same-platform pairs had betweenness
transfer values of 0.530, 0.077 and 0.001; the cluster mean was driven by the
first pair. The same-platform class therefore supports neither a definitive
degree positive control nor a uniform broker signal across matched platforms.

### Candidate brokers do not validate externally

The 18 candidate stable brokers were derived from the development corpus and
were therefore not independent of that corpus. We did not use their labels to
fit the network models, but the original candidate selection and the present
development analysis overlap. In the development corpus, candidate betweenness
percentiles exceeded non-candidate values by 0.030 (95% CI -0.008 to 0.067);
the consensus difference was 0.025 (-0.028 to 0.081).

We therefore evaluated the same fixed 18 candidates in the nine external
networks. Candidate-minus-noncandidate betweenness differences were -0.092
(-0.280 to 0.118) for GLasso, -0.098 (-0.235 to 0.011) for MB, -0.009 (-0.115
to 0.115) for SparCC and -0.004 (-0.115 to 0.126) for CLR-Spearman. Candidate
top-20% fractions were also below non-candidate fractions for all estimators.
The candidate list remains useful as a hypothesis set, but it does not provide
an externally transferable broker signature.

## Discussion

The central result is a role-specific boundary. Degree rank retains a
directionally consistent within-platform signal, but the signal is
statistically fragile, heterogeneous among matched pairs and partly
composition-linked. Betweenness-based broker rank and top-20% broker membership
do not generalize across unrelated studies. The same taxon can occupy a
high-betweenness position in one inferred network and an unremarkable one in
another without either estimate being in error.

This boundary helps explain why broker and keystone-like candidate lists from
co-occurrence networks have been inconsistent. Degree is a local count and
changes relatively smoothly with graph density. Betweenness depends on paths
through the network and is especially sensitive to fragmentation, the largest
connected component and the inclusion or exclusion of a few bridging nodes.
These are part of the definition of the broker role rather than incidental
technical details. A candidate that depends on a particular edge threshold is a
candidate in that representation, not necessarily a transferable taxon
property.

The within-platform degree result is directionally consistent but not a
definitive positive control. The estimate relies on three to six pairs, some
pairs differ in system or amplicon length, and BH correction gives a minimum q
value of 0.060. The lack of betweenness transfer should therefore not be
interpreted as a complete failure of network quantification. It is better read
as evidence that a local, partly composition-linked rank is more reproducible
than a path-based rank within this corpus.

The external cohort addresses a different vulnerability. Because its studies
were fixed before role construction and processed without retuning, the
near-zero external betweenness estimates cannot be attributed solely to
overfitting the development corpus. Equivalence testing further showed that
most larger development comparisons excluded betweenness correlations of
|ρ| >= 0.10. Several smaller external comparisons remained imprecise, so they
support a lack of demonstrated generalization rather than proof of exact zero
effect.

Three sources of variation should be distinguished. Estimation noise arises
from limited samples, n << p composition and null-network construction.
Representation dependence arises from estimator choice, edge threshold and
largest-component handling. Ecological context dependence arises because the
same taxon may occupy different network positions across soil, host stage or
management conditions. The present design can identify strong inconsistency
across studies and can bound effects against a prespecified threshold. It
cannot separate all three sources for any individual candidate.

The conclusion does not imply that no rhizosphere taxon has a stable ecological
function. It implies that a co-occurrence broker designation alone is not
sufficient evidence for that function; taxonomy and function need not align
one-to-one (Louca et al. 2016). Candidate brokers require at least
independent replication within a comparable platform, agreement across network
definitions, and evidence from perturbation, metagenomics, cultivation or
targeted quantification. These additional layers are not cosmetic; they change
the level of evidence from an inferred network position to a supported
ecological claim.

Several limitations bound the inference. The study is genus-level and cannot
resolve strains or species-specific interactions. Genus aggregation may also
reduce role transfer if different ASVs within a genus occupy different network
positions. The current harmonized matrices do not support a matched ASV-level
analysis across regions, so this remains an open limitation rather than a
completed sensitivity test. Public studies are a convenience sample, and crop,
region, water management and study protocol are confounded. The network
estimators represent statistical associations rather than demonstrated
interactions, and the data do not include experimental removal.

The same-platform evidence contains only six pairs, each with a different
amount of provenance matching. The external cohort contributes one
same-platform pair, so it cannot estimate matched-platform reproducibility.
The metadata model has few positive examples and is exploratory. The simulation
uses Gaussian dependence and approximate MB-like and GLasso implementations
rather than the exact SpiecEasi procedures used in the empirical analysis; it is
a mechanistic stress test, not a numerical replica of field studies.

The nine external studies improve external validity but do not remove these
constraints. They contribute only one same-platform pair, include one study
retained at the 20-60% genus-assignment review threshold, and contain studies
with unequal sample sizes and sequencing layouts. Removing the review-flagged
study did not change the external betweenness conclusion. The external result
therefore supports reproducibility of the boundary across newly processed data,
not estimation of a precise transfer probability. Independent matched
platforms and functional or perturbation measurements remain necessary before a
candidate taxon can be treated as a stable broker.

## Conclusions

Across 43 development networks and nine independently processed external
networks, degree rank showed a weak and composition-linked cross-study signal,
whereas broker-like betweenness roles did not generalize between unrelated
studies. The larger comparisons support equivalence within |ρ| < 0.10, while
some smaller external comparisons remain inconclusive. Candidate broker lists
from cross-study co-occurrence networks should therefore be treated as
representation-dependent hypotheses. Reporting within-study reproducibility,
platform provenance and a clear distinction between degree and path-based roles
is necessary before a network position is used as a biomarker.

## Acknowledgments

We thank the investigators and repositories that generated and maintained the
public rhizosphere sequence data analysed here.

## Data Availability Statement

Raw sequencing reads remain available from the original public repositories under the accessions listed in Appendix A1 and A2. The development corpus comprised 43 network-eligible maize, rice and wheat rhizosphere studies. The external cohort comprises PRJDB13616, PRJDB19884, PRJEB104640, PRJEB76879, PRJNA1044052, PRJNA1062967, PRJNA1082480, PRJNA1089842 and PRJNA1095845. PRJNA1005591 and PRJNA1015669 were excluded at the marker screen, and PRJEB98904 was excluded at the post-taxonomy genus-assignment gate. No new sequence data were generated in this study. Derived feature matrices, role matrices, pair-level transfer estimates, study-block bootstrap outputs, simulation outputs and figure source data are supplied with the submission as source-data files. Custom analysis code is supplied in the source-code archive. The project repository is https://github.com/Taozw410/rhizosphere-broker-role-transfer. The code repository is private while the manuscript is under review. Editors and reviewers can be granted access, and processed source data and analysis code are also included with the submission.

## Conflict of Interest Statement

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

## Author Contributions

ZiWei Tao: Writing - original draft.
Jian Xie: Data curation.
Fan Yang: Conceptualization.

## Funding

This research currently has no funding support.

## Ethics statement

This study used previously generated public microbial sequence data. No new
human participants or animals were involved, and no new ethical approval was
required.

## Generative AI use

Generative AI tools were used to assist with language editing and translation during the preparation of this manuscript. All AI-assisted output was carefully reviewed, verified, and edited by the authors, who take full responsibility for the accuracy, originality, and integrity of the content.

## References

Banerjee, S. et al. (2018). Keystone taxa as drivers of microbiome structure and
functioning. *Nature Reviews Microbiology*.
https://doi.org/10.1038/s41579-018-0024-1

Berry, D. & Widder, S. (2014). Deciphering microbial interactions and detecting
keystone species with co-occurrence networks. *Frontiers in Microbiology*.
https://doi.org/10.3389/fmicb.2014.00219

Blanchet, F.G. et al. (2020). Co-occurrence is not evidence of ecological
interactions. *Ecology Letters*. https://doi.org/10.1111/ele.13525

Callahan, B.J. et al. (2016). DADA2: high-resolution sample inference from
Illumina amplicon data. *Nature Methods*.
https://doi.org/10.1038/nmeth.3869

Clark, D.R. et al. (2021). What drives study-dependent differences in
distance-decay relationships of microbial communities? *Global Ecology and
Biogeography*. https://doi.org/10.1111/geb.13266

Csárdi, G. & Nepusz, T. (2006). The igraph software package for complex network
research. *InterJournal Complex Systems*. https://igraph.org

Faust, K. & Raes, J. (2012). Microbial interactions: from networks to models.
*Nature Reviews Microbiology*. https://doi.org/10.1038/nrmicro2832

Friedman, J. & Alm, E.J. (2012). Inferring correlation networks from genomic
survey data. *PLoS Computational Biology*.
https://doi.org/10.1371/journal.pcbi.1002687

Hirano, H. & Takemoto, K. (2019). Difficulty in inferring microbial community
structure based on co-occurrence network approaches. *BMC Bioinformatics*.
https://doi.org/10.1186/s12859-019-2915-1

Kang, X. et al. (2021). Reprocessing 16S rRNA gene amplicon sequencing studies.
*Frontiers in Cellular and Infection Microbiology*.
https://doi.org/10.3389/fcimb.2021.720637

Kurtz, Z.D. et al. (2015). Sparse and compositionally robust inference of
microbial ecological networks. *PLoS Computational Biology*.
https://doi.org/10.1371/journal.pcbi.1004226

Louca, S. et al. (2016). Decoupling function and taxonomy in the global ocean
microbiome. *Science*. https://doi.org/10.1126/science.aaf4507

Martin, M. (2011). Cutadapt removes adapter sequences from high-throughput
sequencing reads. *EMBnet.journal*. https://doi.org/10.14806/ej.17.1.200

Quast, C. et al. (2013). The SILVA ribosomal RNA gene database study.
*Nucleic Acids Research*. https://doi.org/10.1093/nar/gks1219

Röttjers, L. & Faust, K. (2018). From hairballs to hypotheses: biological
insights from microbial networks. *FEMS Microbiology Reviews*.
https://doi.org/10.1093/femsre/fuy030

Weiss, S. et al. (2016). Correlation detection strategies in microbial data
sets vary widely in sensitivity and precision. *The ISME Journal*.
https://doi.org/10.1038/ismej.2015.235

Xiong, C. et al. (2021). Host selection shapes crop microbiome assembly and
network complexity. *New Phytologist*. https://doi.org/10.1111/nph.16890

## Tables

### Table 1

**Study design and network-role matrix.**

| Dataset stage | Studies | Samples or observations | Platform clusters | Main result |
| --- | ---: | ---: | ---: | --- |
| Development source corpus | 45 | Not applicable | 39 | Three crops, 15 studies each |
| Development networks | 43 | 21,113 taxon-level observations | 37 | Four estimators; 31 studies had all four |
| External pre-analysis lock | 12 | 927 biological samples | 11 | Locked before external network construction |
| External completed DADA2 | 10 | 832 remaining samples | Not applicable | Two ITS-positive studies excluded before DADA2 |
| External eligible networks | 9 | 5,593 taxon-level observations | 8 | One taxonomy-gate exclusion |
| External feature matrices | 9 | 495 samples | 8 | 447 samples passed network eligibility |

### Table 2

**Development role transfer by pair class.**

| Pair class | Degree raw | Degree partial | Eigenvector raw | Eigenvector partial | Betweenness raw | Betweenness partial |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Same platform | 0.248-0.363 | 0.194-0.280 | -0.027 to 0.158 | -0.081 to 0.144 | -0.043 to 0.203 | -0.032 to 0.149 |
| Same crop | 0.023-0.058 | 0.005-0.038 | -0.003 to 0.016 | -0.014 to 0.020 | 0.009-0.051 | 0.005-0.050 |
| Cross crop | 0.017-0.057 | 0.004-0.031 | -0.005 to 0.010 | -0.007 to 0.005 | -0.005 to 0.012 | -0.009 to 0.005 |

Ranges span SparCC, CLR-Spearman, MB and GLasso unless noted otherwise.

### Table 3

**External transfer and composition adjustment.**

| Estimand | Role | Pairs | Mean ρ | 95% study-block interval | Partial ρ |
| --- | --- | ---: | ---: | ---: | ---: |
| External cross crop, SparCC | Degree | 23 | 0.115 | 0.030-0.195 | 0.014 |
| External cross crop, CLR-Spearman | Degree | 22 | 0.075 | -0.036 to 0.195 | 0.071 |
| External cross crop, MB | Degree | 17 | 0.007 | -0.083 to 0.104 | 0.028 |
| External cross crop, GLasso | Degree | 12 | 0.066 | -0.059 to 0.233 | 0.030 |
| External cross crop, SparCC | Betweenness | 23 | 0.007 | -0.152 to 0.118 | 0.007 |
| External cross crop, CLR-Spearman | Betweenness | 22 | 0.021 | -0.072 to 0.113 | -0.006 |
| External cross crop, MB | Betweenness | 17 | -0.030 | -0.145 to 0.078 | -0.025 |
| External cross crop, GLasso | Betweenness | 12 | 0.031 | -0.237 to 0.300 | 0.003 |

### Table 4

**Shared-taxon availability and weighting sensitivity.**

| Pair class | Shared-taxa median range | Shared-taxa 5th-95th range | Maximum absolute unweighted-to-weighted change: degree / eigenvector / betweenness |
| --- | ---: | ---: | ---: |
| Same platform | 74-108 | 39-240 | 0.062 / 0.109 / 0.075 |
| Same crop | 27-56 | 21-143 | 0.020 / 0.018 / 0.005 |
| Cross crop | 32-56 | 20-148 | 0.019 / 0.003 / 0.006 |

Shared-taxon medians are the range of estimator-specific medians. Weighting by
shared-taxon count did not change the direction of transfer.

### Table 5

**Equivalence and detectable-effect precision.**

| Cohort and contrast | Role | Equivalent estimators | Approximate 80% power MDE range |
| --- | --- | ---: | ---: |
| Development same crop | Degree / eigenvector / betweenness | 3/4 / 4/4 / 3/4 | 0.047-0.174 / 0.049-0.164 / 0.052-0.121 |
| Development cross crop | Degree / eigenvector / betweenness | 3/4 / 4/4 / 4/4 | 0.040-0.120 / 0.036-0.107 / 0.037-0.106 |
| Development to external | Degree / eigenvector / betweenness | 3/4 / 4/4 / 4/4 | 0.046-0.089 / 0.037-0.088 / 0.035-0.083 |
| External cross crop | Degree / eigenvector / betweenness | 1/4 / 1/4 / 1/4 | 0.120-0.187 / 0.095-0.209 / 0.119-0.398 |

Equivalence denotes a 90% study-block bootstrap interval contained within
[-0.10, 0.10] for a prespecified smallest effect of interest of |ρ| = 0.10.
MDE is the approximate absolute mean correlation detectable with 80% power.

## Figure Legends

### Figure 1

[[FIGURE:1]]

**Cohort lock, quality gates and network-role design.** Public rhizosphere 16S
studies were reprocessed independently. The development corpus contained 45
selected studies, of which 43 yielded eligible networks across 37 platform
clusters. The external cohort was locked at 12 studies, 11 platform clusters
and 927 biological samples before network construction. Two fungal ITS studies
containing 95 samples were excluded at the marker screen. Of the remaining 832
samples, 495 formed usable genus-level feature profiles and 447 passed network
eligibility; one additional study was excluded at the post-taxonomy
genus-assignment gate. Nine studies representing eight platform clusters
yielded external networks. Degree, eigenvector centrality and betweenness were
computed for each study-estimator network. Validation used studies or platform
clusters as the independent unit and never used a random sample split.

[[PAGEBREAK]]
### Figure 2

[[FIGURE:2]]

**Cross-study transfer of taxon-level network roles.** Panels show
estimator-specific group means for degree, eigenvector centrality and
betweenness. Development same-platform, same-crop and cross-crop pairs are shown
separately from development-to-external and external study pairs. Hollow symbols
denote the single external same-platform pair and are descriptive only.
Study-block intervals and composition-adjusted estimates are shown in
Figure 3 and the source data. Same-platform development degree shows a positive
shift, whereas betweenness transfer outside same-platform pairs is centred near
zero.

[[PAGEBREAK]]
### Figure 3

[[FIGURE:3]]

**External cross-crop effects by estimator and composition adjustment.**
Filled symbols and horizontal lines show raw means and 95% study-block
bootstrap intervals across external cross-crop pairs. Hollow symbols show
partial Spearman means after adjustment for both studies' abundance ranks.
SparCC degree transfer was 0.115 (95% interval 0.030-0.195) before adjustment
and 0.014 after adjustment. Betweenness estimates remained near zero, and only
one external same-platform pair was available.
