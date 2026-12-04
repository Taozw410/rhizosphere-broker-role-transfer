#!/usr/bin/env python
"""Build the World Journal of Microbiology and Biotechnology submission package."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Mm, Pt
from lxml import etree

import build_em_submission_docx as em


ROOT = Path(r"D:\CodexWork\mic-re")
PAPER = ROOT / "论文6-broker预测"
PACKAGE = PAPER / "WJMB投稿包"
SOURCE = PACKAGE / "04_Source"
SUPP = PACKAGE / "05_Supplementary_Information"
DATA = PACKAGE / "06_Source_Data"
FIGURES = PACKAGE / "03_Figures"
GA = PACKAGE / "03_Graphical_Abstract"
CODE = PACKAGE / "07_Code"
GUIDE = PACKAGE / "08_Guidelines"
CHECK = PACKAGE / "09_Submission_Checklist"
INTERNAL = PACKAGE / "10_Internal"
QA = INTERNAL / "99_QA"

EM_PACKAGE = PAPER / "EM投稿包"
EM_MANUSCRIPT = EM_PACKAGE / "04_Source" / "Manuscript_EM.md"
EM_DATA = EM_PACKAGE / "06_Source_Data"
EM_FIGURES = EM_PACKAGE / "03_Figures"
EM_APPENDIX = EM_PACKAGE / "05_Appendix" / "Appendix_EM.md"
OFFICIAL_CHECKLIST = Path(r"E:\Downloads\1529129_11274_Author checklist.docx")

TITLE = (
    "Broker-like network roles of rhizosphere bacteria do not transfer across "
    "independent 16S rRNA gene amplicon studies"
)
AUTHORS = "ZiWei Tao1,*, Jian Xie1, Fan Yang2"
AFFILIATION_1 = (
    "Guangxi University of Science and Technology, Guangxi Colleges and Universities "
    "Key Laboratory of Intelligent Computing and Distributed Information Processing, "
    "Liuzhou 545006, Guangxi, P.R. China"
)
AFFILIATION_2 = (
    "Zhejiang University of Water Resources and Electric Power, 310018, P.R. China"
)
CORRESPONDING_AUTHOR = """ZiWei Tao
Guangxi University of Science and Technology
Guangxi Colleges and Universities Key Laboratory of Intelligent Computing and Distributed Information Processing
Liuzhou 545006, Guangxi, P.R. China
Email: taozw@gxust.edu.cn
ORCID: 0000-0003-0310-748X"""
COAUTHOR_CONTACTS = """Jian Xie: guangxixiejian@gxust.edu.cn
Fan Yang: 489486943@qq.com"""
AUTHOR_CONTRIBUTIONS = """ZiWei Tao: Writing - original draft.
Jian Xie: Data curation.
Fan Yang: Conceptualization."""
CONFLICT_STATEMENT = (
    "The authors have no relevant financial or non-financial interests to disclose."
)
FUNDING_STATEMENT = (
    "The authors did not receive support from any organization for the submitted work."
)
ACKNOWLEDGEMENTS = (
    "We thank the investigators and repositories that generated and maintained the "
    "public rhizosphere sequence data analysed here."
)
DATA_REPOSITORY_URL = "https://github.com/Taozw410/rhizosphere-broker-role-transfer"

KEYWORDS = (
    "16S rRNA; betweenness; co-occurrence network; network reproducibility; "
    "rhizosphere microbiome; topological role"
)

NEW_ABSTRACT = """Co-occurrence networks are widely used to nominate central and broker-like rhizosphere bacteria, yet it remains unclear whether taxon-level roles persist when a network is re-estimated in a different study. We tested this assumption at the study or platform level using public 16S rRNA gene data for maize, rice and wheat rhizospheres. One network was reconstructed per study for 43 development studies and nine external studies locked before role estimation; study-level model validation replaced random sample splitting. Four association estimators and degree-preserving nulls were used. Across 1,068 taxa and 21,113 taxon-level observations, degree rank was more concordant within platform (mean Spearman rho, 0.248-0.363) than between cross-crop studies (0.017-0.058), but the signal weakened after multiplicity correction and adjustment for taxon abundance. Betweenness-based broker rank did not transfer across unrelated studies: means were -0.043 to 0.203 for same-platform pairs and close to zero otherwise. External cross-crop betweenness transfer ranged from -0.030 to 0.031, and development-to-external transfer from -0.010 to 0.023. Larger development-cohort comparisons largely excluded absolute rho values of 0.10 or greater, whereas several external intervals remained imprecise. External SparCC degree transfer was 0.115 before and 0.014 after abundance adjustment. Simulation and network-definition sensitivity analyses reproduced role instability. Current public rhizosphere 16S data therefore provide a weak, composition-linked degree signal but no transferable broker-rank biomarker."""

NEW_INTRODUCTION = """Co-occurrence networks are frequently used to nominate taxa that organize or bridge a rhizosphere microbial community (Faust and Raes 2012; Röttjers and Faust 2018; Xiong et al. 2021). Such nominations are useful as generated hypotheses because a highly connected taxon may affect many community members. The underlying network, however, is estimated from a particular sample set, preprocessing route and modelling assumption (Blanchet et al. 2020). A centrality value therefore describes a taxon within one inferred network. Treating it as a portable property of the taxon requires a separate cross-study demonstration.

The distinction matters most for local versus path-based roles. Degree is a local count and changes relatively smoothly with network density. Betweenness depends on the paths that pass through a node and can change sharply when graph density, connected-component structure or a few bridging edges change. A rare non-core taxon may consequently have high betweenness in one network and little prominence in another. Hub and keystone are also different concepts: centrality is topological, whereas keystone status is a dynamical or functional claim (Berry and Widder 2014; Banerjee et al. 2018). We use broker-like strictly for a high-betweenness network role and do not infer demonstrated interaction or ecological control.

Public 16S rRNA gene archives provide a direct setting in which to test role transfer. They contain repeated studies of maize, rice and wheat rhizospheres, but geography, trial system, sequencing region, taxonomy and sample processing also covary. Earlier work has shown that reprocessed public amplicon studies can produce study-dependent conclusions (Clark et al. 2021; Kang et al. 2021). The resulting analytical problem is not whether a central taxon can be found in one study, but whether the same taxon retains its rank among taxa that are estimable in another study.

We reconstructed one network per study with four association estimators that differ in how co-variation or conditional dependence is represented. We compared study pairs classed by platform and crop, used degree-preserving null models for betweenness, resampled whole studies rather than pair rows, applied study-label permutations and equivalence testing, and repeated the analysis across estimator consensus, edge-density and prevalence settings. A development corpus of 43 network-eligible studies was used to define and stress-test transfer. Twelve external studies were locked before any external network or role was constructed; nine passed outcome-blind marker and taxonomy gates and were processed without retuning. We asked whether degree, eigenvector centrality and betweenness rank transfer, and whether any observed signal supports a taxon-level biomarker or instead reflects platform-bound network structure."""

NEW_DISCUSSION = """The practical question raised by this work is how network centrality should be used in microbiome research. A centrality value answers a question about an estimated graph. It does not, by itself, establish that the same taxon will have the same topological position when the graph is rebuilt from another set of samples. This interpretation accounts for the role-specific contrast in the present analysis without treating centrality as ecologically meaningless. It changes the evidential status of broker-like nominations from transferable biological markers to representation-dependent hypotheses.

Path-based roles are especially vulnerable to graphical re-estimation. Betweenness is defined by shortest paths and can be redistributed when a bridging taxon appears, disappears or loses an edge. Edge density, largest-component selection and estimator choice are therefore part of the role definition rather than incidental preprocessing details. A taxon selected by one path-based representation should not be expected to remain the leading broker under another representation unless its position survives those perturbations.

Degree provides a more limited but more intuitive signal. A local connectivity count is less sensitive to distant rewiring, but it remains a property of the inferred network and can track abundance, composition and shared study lineage. Consistent ordering among closely related studies may therefore be useful for checking whether a pipeline preserves a common representation. It is weaker evidence that the taxon occupies the same ecological position in a new environment. This distinction is important when network metrics are proposed as indicators of soil or rhizosphere health.

For microbial ecology, broker-like candidates should enter downstream work as explicitly provisional hypotheses. A defensible sequence begins with independent replication in a comparable platform, followed by agreement across multiple network definitions and validation in studies not used to choose the candidate. Functional support from perturbation, metagenomics, cultivation or targeted quantification is still required before a network position can be presented as ecological control. These steps do not remove the value of exploratory network analysis, but they set the evidence required for stronger wording.

The present comparison also separates two sources of instability. One is statistical estimation under limited samples and many potential nodes. The other is genuine contextual change in community structure across crops, sites and management histories. The design can show that a ranking is not portable under current public data and can bound larger transfer effects through equivalence testing. It cannot assign a single unstable broker to one source for every taxon. Precision was lower in the smaller external cohort, so absence of demonstrated transfer should not be read as proof of exact zero correlation.

The inference is additionally limited by genus-level harmonization, because strain or ASV-level roles may differ within a genus. Public studies are a convenience sample with confounding among crop, location, water management and laboratory protocol. Co-occurrence edges are statistical associations, not measured interactions, and this study contains no experimental removal. The simulation uses Gaussian dependence and approximate sparse estimators rather than an exact replica of every empirical pipeline. These limitations restrict the conclusion to the present corpus and network definitions.

In this setting, a reproducible operational conclusion is more useful than a stronger biological claim. Public rhizosphere 16S data support a weak degree-related network property within platforms but do not establish a transferable broker-rank biomarker. Studies that nominate brokers should report platform provenance, test rank stability across estimators and thresholds, and seek independent functional evidence before a taxon-level role is used in microbiome biotechnology or environmental monitoring."""

AI_METHOD_STATEMENT = """The OpenAI Codex desktop application using GPT-5 was used between 2026-10-23 and 2026-12-01 to support code generation and debugging, statistical-analysis workflow checking, literature organization, English-language editing, manuscript formatting and journal-specific submission preparation. The authors reviewed and edited all assisted text, checked reported statistics against source data, reran the analysis code, verified project accessions and references, and inspected rendered tables and figures. The tool was not used to invent data or results or to create or alter research images. No human-subject identifiers, sensitive personal data, clinical data or proprietary third-party datasets were entered. The authors take full responsibility for the accuracy, originality and integrity of the work."""

STATEMENTS = f"""### Funding

{FUNDING_STATEMENT}

### Competing interests

{CONFLICT_STATEMENT}

### Ethics approval

Not applicable. The study analysed previously generated public microbial sequence data and did not involve human participants, animals or newly collected biological material.

### Consent to participate

Not applicable.

### Consent for publication

Not applicable.

### Data and code availability

Raw sequence reads remain available from the public repositories under the accessions listed in Online Resource 1. Processed feature matrices, role matrices, pair-level transfer estimates, study-block bootstrap outputs, simulation outputs and figure source data are provided in Online Resource 2. Custom analysis and figure-generation code is provided in Online Resource 3. The project repository is {DATA_REPOSITORY_URL}. The repository is private during review, and access can be provided to editors and reviewers.

### Author contributions

{AUTHOR_CONTRIBUTIONS}"""

REFERENCES = """Banerjee S, Schlaeppi K, van der Heijden MGA (2018) Keystone taxa as drivers of microbiome structure and functioning. Nat Rev Microbiol. https://doi.org/10.1038/s41579-018-0024-1

Berry D, Widder S (2014) Deciphering microbial interactions and detecting keystone species with co-occurrence networks. Front Microbiol. https://doi.org/10.3389/fmicb.2014.00219

Blanchet FG, Cazelles K, Gravel D (2020) Co-occurrence is not evidence of ecological interactions. Ecol Lett. https://doi.org/10.1111/ele.13525

Callahan BJ, McMurdie PJ, Rosen MJ, Han AW, Johnson AJA, Holmes SP (2016) DADA2: high-resolution sample inference from Illumina amplicon data. Nat Methods. https://doi.org/10.1038/nmeth.3869

Clark DR, et al (2021) What drives study-dependent differences in distance-decay relationships of microbial communities? Glob Ecol Biogeogr. https://doi.org/10.1111/geb.13266

Csárdi G, Nepusz T (2006) The igraph software package for complex network research. InterJournal Complex Syst. https://igraph.org

Faust K, Raes J (2012) Microbial interactions: from networks to models. Nat Rev Microbiol. https://doi.org/10.1038/nrmicro2832

Friedman J, Alm EJ (2012) Inferring correlation networks from genomic survey data. PLoS Comput Biol. https://doi.org/10.1371/journal.pcbi.1002687

Hirano H, Takemoto K (2019) Difficulty in inferring microbial community structure based on co-occurrence network approaches. BMC Bioinformatics. https://doi.org/10.1186/s12859-019-2915-1

Kang X, et al (2021) Reprocessing 16S rRNA gene amplicon sequencing studies. Front Cell Infect Microbiol. https://doi.org/10.3389/fcimb.2021.720637

Kurtz ZD, et al (2015) Sparse and compositionally robust inference of microbial ecological networks. PLoS Comput Biol. https://doi.org/10.1371/journal.pcbi.1004226

Louca S, Parfrey LW, Doebeli M (2016) Decoupling function and taxonomy in the global ocean microbiome. Science. https://doi.org/10.1126/science.aaf4507

Martin M (2011) Cutadapt removes adapter sequences from high-throughput sequencing reads. EMBnet.journal. https://doi.org/10.14806/ej.17.1.200

Quast C, et al (2013) The SILVA ribosomal RNA gene database project. Nucleic Acids Res. https://doi.org/10.1093/nar/gks1219

Röttjers L, Faust K (2018) From hairballs to hypotheses: biological insights from microbial networks. FEMS Microbiol Rev. https://doi.org/10.1093/femsre/fuy030

Weiss S, et al (2016) Correlation detection strategies in microbial data sets vary widely in sensitivity and precision. ISME J. https://doi.org/10.1038/ismej.2015.235

Xiong C, et al (2021) Host selection shapes crop microbiome assembly and network complexity. New Phytol. https://doi.org/10.1111/nph.16890"""

FIGURE_LEGENDS = """**Fig. 1** Cohort lock, quality gates and network-role design. Public rhizosphere 16S rRNA gene studies were reprocessed independently. The development corpus contained 45 selected studies, of which 43 yielded eligible networks across 37 platform clusters. The external cohort was locked at 12 studies, 11 platform clusters and 927 biological samples before network construction. Two fungal ITS studies containing 95 samples were excluded at the marker screen. Of the remaining 832 samples, 495 formed usable genus-level feature profiles and 447 passed network eligibility; one additional study was excluded at the post-taxonomy genus-assignment gate. Nine studies representing eight platform clusters yielded external networks. Degree, eigenvector centrality and betweenness were computed for each study-estimator network. Validation used studies or platform clusters as the independent unit and never used a random sample split

**Fig. 2** Cross-study transfer of taxon-level network roles. Panels show estimator-specific group means for degree, eigenvector centrality and betweenness. Development same-platform, same-crop and cross-crop pairs are shown separately from development-to-external and external study pairs. Hollow symbols denote the single external same-platform pair and are descriptive only. Study-block intervals and composition-adjusted estimates are shown in Fig. 3 and the source data. Same-platform development degree shows a positive shift, whereas betweenness transfer outside same-platform pairs is centred near zero

**Fig. 3** External cross-crop effects by estimator and composition adjustment. Filled symbols and horizontal lines show raw means and 95% study-block bootstrap intervals across external cross-crop pairs. Hollow symbols show partial Spearman means after adjustment for both studies' abundance ranks. SparCC degree transfer was 0.115 (95% interval 0.030-0.195) before adjustment and 0.014 after adjustment. Betweenness estimates remained near zero, and only one external same-platform pair was available"""


def ensure_directories() -> None:
    for path in (
        PACKAGE,
        PACKAGE / "01_Manuscript",
        PACKAGE / "02_Title_Page",
        PACKAGE / "03_Cover_Letter",
        FIGURES,
        GA,
        SOURCE,
        SUPP,
        DATA,
        CODE,
        GUIDE,
        CHECK,
        QA,
    ):
        path.mkdir(parents=True, exist_ok=True)


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8", newline="\n")


def split_h2(markdown: str) -> tuple[str, dict[str, str]]:
    title = ""
    sections: dict[str, str] = {}
    current: str | None = None
    buffer: list[str] = []
    for raw_line in markdown.splitlines():
        line = raw_line.rstrip()
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif match := re.match(r"^##\s+(.*)$", line):
            if current is not None:
                sections[current] = "\n".join(buffer).strip()
            current = match.group(1).strip()
            buffer = []
        elif current is not None:
            buffer.append(line)
    if current is not None:
        sections[current] = "\n".join(buffer).strip()
    return title, sections


def extract_h3(section: str, name: str) -> str:
    pattern = rf"(?ms)^###\s+{re.escape(name)}\s*$\n(.*?)(?=^###\s+|\Z)"
    match = re.search(pattern, section)
    if not match:
        raise RuntimeError(f"Results subsection not found: {name}")
    return match.group(1).strip()


def build_results(original_results: str) -> str:
    benchmark = extract_h3(original_results, "A direct per-study role matrix across 43 rhizosphere studies")
    external_lock = extract_h3(original_results, "A pre-locked external cohort yields nine independently processed studies")
    degree = extract_h3(original_results, "Degree rank is directionally consistent within a platform but statistically fragile")
    betweenness = extract_h3(original_results, "Betweenness-based broker rank does not generalize across unrelated studies")
    equivalence = extract_h3(original_results, "Equivalence and precision bound the negative result")
    external = extract_h3(original_results, "The external cohort preserves a weak degree signal and no broker-transfer signal")
    robustness = extract_h3(original_results, "The boundary survives edge density and prevalence choices")
    simulation = extract_h3(original_results, "A known-truth simulation reproduces role instability when the graph is identical")
    metadata = extract_h3(original_results, "Metadata predictors have limited and non-independent support")
    pair = extract_h3(original_results, "Broker-like signal is concentrated in one heterogeneous platform pair")
    candidates = extract_h3(original_results, "Candidate brokers do not validate externally")

    degree = degree.replace(
        "individual estimates changed by up to 0.109.",
        "individual estimates changed by up to 0.109 (Table 4).",
    )
    betweenness = re.sub(r"\(0\.110;\s*Table 3\)", "(0.110)", betweenness)

    return f"""### Study-level benchmark across 43 rhizosphere networks

{benchmark}

*Position note: Table 1 and Fig. 1 are to be placed here.*

### External cohort locked before role estimation

{external_lock}

### Betweenness-based broker rank does not transfer across unrelated studies

{betweenness}

*Position note: Fig. 2 is to be placed here.*

### Degree centrality retains only a platform-bound and composition-linked signal

{degree}

*Position note: Tables 2 and 4 are to be placed here.*

### External data and equivalence tests bound the negative result

{external}

{equivalence}

*Position note: Tables 3 and 5, and Fig. 3, are to be placed here.*

### The boundary persists across network definitions and simulations

{robustness}

{simulation}

### Predictors and fixed candidate brokers do not rescue transfer

{metadata}

{pair}

{candidates}"""


def build_title_page_markdown() -> str:
    abstract_words = len(re.findall(r"\b[\w-]+\b", NEW_ABSTRACT))
    return f"""# {TITLE}

## Title Page

### Authors

{AUTHORS}

### Affiliations

1. {AFFILIATION_1}

2. {AFFILIATION_2}

### Corresponding author

{CORRESPONDING_AUTHOR}

### Co-author email addresses

{COAUTHOR_CONTACTS}

### Article information

| Item | Value |
| --- | --- |
| Article type | Original Research |
| Journal | World Journal of Microbiology and Biotechnology |
| Abstract | {abstract_words} words |
| Main figures | 3 |
| Main tables | 5 |
| Keywords | {KEYWORDS} |

### Acknowledgements

{ACKNOWLEDGEMENTS}

"""


def build_manuscript_markdown() -> str:
    original = EM_MANUSCRIPT.read_text(encoding="utf-8")
    _, sections = split_h2(original)
    methods = sections["Experimental Procedures"].strip()
    methods += f"""

### Use of AI-assisted technologies

{AI_METHOD_STATEMENT}

### Sequence data accessions

The nine external-cohort project accessions are PRJDB13616, PRJDB19884, PRJEB104640, PRJEB76879, PRJNA1044052, PRJNA1062967, PRJNA1082480, PRJNA1089842 and PRJNA1095845. PRJNA1005591 and PRJNA1015669 were excluded at the marker screen, and PRJEB98904 was excluded at the post-taxonomy genus-assignment gate. The 43 development-cohort accessions, external exclusion record and source-data inventory are listed in Online Resource 1."""
    results = build_results(sections["Results"])

    title_page = f"""# {TITLE}

## Title Page

{AUTHORS}

1. {AFFILIATION_1}

2. {AFFILIATION_2}

*Corresponding author: ZiWei Tao, taozw@gxust.edu.cn; ORCID 0000-0003-0310-748X.*"""

    return f"""{title_page}

[[PAGEBREAK]]
## Abstract

{NEW_ABSTRACT}

## Keywords

{KEYWORDS}

## Introduction

{NEW_INTRODUCTION}

## Materials and methods

{methods}

## Results

{results}

## Discussion

{NEW_DISCUSSION}

## Acknowledgements

{ACKNOWLEDGEMENTS}

[[PAGEBREAK]]
## References

{REFERENCES}

[[PAGEBREAK]]
## Statements and Declarations

{STATEMENTS}

[[PAGEBREAK]]
## Tables

{sections['Tables'].strip()}

[[PAGEBREAK]]
## Figure Legends

{FIGURE_LEGENDS}

[[PAGEBREAK]]
## Figures

### Fig. 1

[[FIGURE:1]]

[[PAGEBREAK]]
### Fig. 2

[[FIGURE:2]]

[[PAGEBREAK]]
### Fig. 3

[[FIGURE:3]]
"""


def build_cover_letter_markdown() -> str:
    return f"""# Cover Letter

Manuscript: {TITLE}

Manuscript type: Original Research

Dear Editors,

We submit our manuscript for consideration in World Journal of Microbiology and Biotechnology. The study asks a basic interpretive question for microbial co-occurrence networks: can a central or broker-like node role be reused as a taxon-level property in another study? It is a microbial ecology and network-methodology study. The maize, rice and wheat rhizospheres provide the biological origin of the data, but the paper does not evaluate an agricultural treatment, management recommendation or crop-yield outcome.

We reconstructed one network per study across four association estimators and evaluated transfer at the study or platform-cluster level. The external studies were fixed before role estimation and processed without retuning. The manuscript reports a role-specific boundary: degree rank has a weak, composition-linked within-platform signal, whereas betweenness-based broker rank does not transfer across unrelated studies. Equivalence testing and simulation separate a restricted network property from a transferable taxon-level biomarker. This result is relevant to readers who use network-derived taxa as hypotheses for microbiome function or biotechnology.

The manuscript is not under consideration elsewhere. All authors have read and approved the submitted version and agree to its submission. The work used public sequence data and did not involve human participants, animals or newly collected biological material. The authors have no relevant financial or non-financial interests to disclose, and no specific funding supported the work. The use of AI-assisted technologies is documented in Materials and methods.

Figures were generated with the custom Python and Matplotlib analysis workflow included in Online Resource 3. Processed data are supplied in Online Resource 2, and accessions, cohort gates and audit tables are supplied in Online Resource 1. The project repository is {DATA_REPOSITORY_URL}; it is private during review and can be made accessible to editors and reviewers.

Sincerely,

ZiWei Tao

Corresponding author

{AFFILIATION_1}

taozw@gxust.edu.cn

ORCID: 0000-0003-0310-748X
"""


def build_graphical_abstract_markdown() -> str:
    return f"""# Graphical Abstract

## Article title

{TITLE}

## Journal

World Journal of Microbiology and Biotechnology

## Authors

ZiWei Tao, Jian Xie, Fan Yang

## Summary

Co-occurrence networks often nominate central and broker-like rhizosphere bacteria. Across 43 development and nine pre-locked external studies, degree had only a weak platform-bound signal, whereas betweenness broker rank did not transfer across unrelated studies."""


def build_online_resource_markdown() -> str:
    appendix = EM_APPENDIX.read_text(encoding="utf-8")
    appendix = appendix.replace("# Appendix", "", 1).lstrip()
    return f"""# Online Resource 1

## Article information

Title: {TITLE}

Journal: World Journal of Microbiology and Biotechnology

Authors: ZiWei Tao, Jian Xie, Fan Yang

Corresponding author: ZiWei Tao, Guangxi University of Science and Technology, Liuzhou 545006, Guangxi, P.R. China. Email: taozw@gxust.edu.cn.

## Contents

This Online Resource contains development and external project accessions, outcome-blind cohort disposition, the same-platform audit, empirical-scale simulations, the fixed candidate benchmark and the source-data inventory.

{appendix}"""


def configure_wjmb_document(document: Document) -> None:
    em.FONT = "Times New Roman"
    em.configure_document(document, spacing=2.0, compact=True)
    normal = document.styles["Normal"]
    normal.font.size = Pt(10)
    normal.paragraph_format.line_spacing = 2.0
    for section in document.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.left_margin = Mm(30)
        section.right_margin = Mm(30)
        section.top_margin = Mm(25)
        section.bottom_margin = Mm(25)
        section.header_distance = Mm(12)
        section.footer_distance = Mm(12)


def save_docx(
    markdown: str,
    output: Path,
    *,
    title: str,
    page_breaks: bool,
    embedded_figures: dict[int, Path] | None = None,
    table_font_size: float = 8.5,
    double_spacing: bool = True,
) -> None:
    document = Document()
    configure_wjmb_document(document)
    em.PAGE_BREAK_BEFORE = set()
    em.render_markdown(
        document,
        markdown,
        page_breaks=page_breaks,
        table_font_size=table_font_size,
        embedded_figures=embedded_figures,
    )
    if embedded_figures:
        alt_texts = [
            "Cohort lock, quality gates and per-study network construction",
            "Cross-study transfer of degree, eigenvector and betweenness roles",
            "External cross-crop role transfer before and after abundance adjustment",
        ]
        for number, (shape, alt_text) in enumerate(
            zip(document.inline_shapes, alt_texts),
            start=1,
        ):
            shape._inline.docPr.set("descr", alt_text)
            shape._inline.docPr.set("title", f"Figure {number}")
    em.add_footer(document, "Page ")
    spacing = 2.0 if double_spacing else 1.15
    for paragraph in document.paragraphs:
        paragraph.paragraph_format.line_spacing = spacing
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    paragraph.paragraph_format.line_spacing = spacing
    em.clear_core_properties(document, title)
    output.parent.mkdir(parents=True, exist_ok=True)
    document.save(output)


def copy_figures() -> None:
    for number in (1, 2, 3):
        source_tiff = EM_FIGURES / f"Figure{number}.tiff"
        with Image.open(source_tiff) as image:
            dpi = tuple(round(value) for value in image.info.get("dpi", (600, 600)))
            image.convert("RGB").save(
                FIGURES / f"Fig{number}.tif",
                compression="tiff_lzw",
                dpi=dpi,
            )
        for suffix in ("pdf", "svg", "png"):
            shutil.copy2(
                EM_FIGURES / f"Figure{number}.{suffix}",
                FIGURES / f"Fig{number}.{suffix}",
            )


def create_graphical_abstract() -> None:
    width, height = 1800, 1000
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 64)
    body_font = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", 42)
    label_font = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 40)

    draw.rectangle((0, 0, width, 150), fill="#17365D")
    draw.text(
        (70, 36),
        "Do rhizosphere network roles transfer across studies?",
        font=title_font,
        fill="white",
    )
    draw.text((90, 205), "43 development networks", font=label_font, fill="#17365D")
    draw.text((1010, 205), "9 pre-locked external networks", font=label_font, fill="#17365D")
    draw.line((785, 225, 955, 225), fill="#17365D", width=10)
    draw.polygon([(955, 225), (920, 202), (920, 248)], fill="#17365D")

    draw.rounded_rectangle(
        (70, 310, 850, 445),
        radius=24,
        fill="#F8E7D4",
        outline="#C55A11",
        width=6,
    )
    draw.text((110, 355), "Degree: weak, abundance-linked signal", font=body_font, fill="#843C0C")
    draw.rounded_rectangle(
        (950, 310, 1730, 445),
        radius=24,
        fill="#F4D6D6",
        outline="#A61B1B",
        width=6,
    )
    draw.text((990, 355), "Broker rank: not transferable", font=body_font, fill="#7F1414")

    draw.rounded_rectangle(
        (165, 600, 1635, 760),
        radius=28,
        fill="#EDF3F9",
        outline="#5A7FA5",
        width=5,
    )
    draw.text(
        (215, 655),
        "Centrality is a network property, not a portable taxon trait",
        font=label_font,
        fill="#17365D",
    )
    draw.text(
        (205, 855),
        "Four estimators | study-level validation | pre-locked external cohort",
        font=body_font,
        fill="#333333",
    )

    image.save(
        GA / "Graphical_Abstract_WJMB.tiff",
        dpi=(600, 600),
        compression="tiff_lzw",
    )
    image.save(GA / "Graphical_Abstract_WJMB_preview.png", dpi=(600, 600))


def create_checked_author_checklist() -> Path:
    if not OFFICIAL_CHECKLIST.exists():
        raise FileNotFoundError(OFFICIAL_CHECKLIST)
    official_copy = GUIDE / "WJMB_Author_Checklist_official.docx"
    shutil.copy2(OFFICIAL_CHECKLIST, official_copy)
    output = CHECK / "Author_Checklist_WJMB_checked.docx"

    with zipfile.ZipFile(official_copy, "r") as source_zip:
        files = {name: source_zip.read(name) for name in source_zip.namelist()}
    document_xml = files["word/document.xml"].decode("utf-8")
    boxes = document_xml.count("\u2610")
    if boxes != 12:
        raise RuntimeError(f"Expected 12 checklist boxes, found {boxes}")
    files["word/document.xml"] = document_xml.replace("\u2610", "\u2612").encode("utf-8")
    for name in ("word/header1.xml", "word/header2.xml"):
        if name not in files:
            continue
        header = etree.fromstring(files[name])
        for node in header.xpath("//*[local-name()='docPr']"):
            object_name = node.get("name", "")
            if "Picture" in object_name:
                node.set("descr", "Springer.com")
                node.set("title", "Springer.com")
            else:
                node.set("descr", "Springer logo")
                node.set("title", "Springer logo")
        files[name] = etree.tostring(header, xml_declaration=True, encoding="UTF-8", standalone=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as target_zip:
        for name, payload in files.items():
            target_zip.writestr(name, payload)

    document = Document(output)
    document.add_page_break()
    document.add_paragraph("Manuscript title")
    document.add_paragraph(TITLE)
    document.add_paragraph("Journal")
    document.add_paragraph("World Journal of Microbiology and Biotechnology")
    document.add_paragraph("Corresponding author")
    document.add_paragraph("ZiWei Tao, taozw@gxust.edu.cn")
    document.add_paragraph("Signature: ________________________________")
    document.add_paragraph("Date: ______________________________________")
    em.add_footer(document, "Page ")
    props = document.core_properties
    props.author = ""
    props.last_modified_by = ""
    props.title = "WJMB Author Checklist"
    props.subject = ""
    props.comments = ""
    document.save(output)
    return output


def copy_source_data() -> Path:
    for source in sorted(EM_DATA.iterdir()):
        if source.is_file():
            shutil.copy2(source, DATA / source.name)
    readme = DATA / "README.md"
    write_text(
        readme,
        f"""# Source data for Online Resource 2

Article title: {TITLE}

Journal: World Journal of Microbiology and Biotechnology

Authors: ZiWei Tao, Jian Xie, Fan Yang

Corresponding author: ZiWei Tao, Guangxi University of Science and Technology, taozw@gxust.edu.cn

This archive contains processed source-data tables supporting the manuscript. Raw sequence reads remain in the public repositories listed in Online Resource 1.
""",
    )
    archive = SUPP / "Online_Resource_2.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as handle:
        for path in sorted(DATA.iterdir()):
            if path.is_file():
                handle.write(path, arcname=f"Online_Resource_2/{path.name}")
    return archive


def copy_source_code() -> Path:
    names = [
        "analyze_broker_role_transfer.py",
        "analyze_transfer_uncertainty.py",
        "audit_same_platform_pairs.py",
        "build_consensus_roles.py",
        "build_study_role_matrix.R",
        "combine_broker_role_shards.py",
        "evaluate_candidate_external.py",
        "make_routeC_figures.py",
        "model_role_transportability.py",
        "project_label_permutation.py",
        "revise_broker_transfer_statistics.py",
        "routeC_review_qc_sensitivity.py",
        "simulate_broker_role_transport_revision.py",
    ]
    readme = CODE / "README.md"
    write_text(
        readme,
        f"""# Analysis code for Online Resource 3

Article title: {TITLE}

Journal: World Journal of Microbiology and Biotechnology

Authors: ZiWei Tao, Jian Xie, Fan Yang

Corresponding author: ZiWei Tao, Guangxi University of Science and Technology, taozw@gxust.edu.cn

This archive contains the study-level network assembly, role-transfer, uncertainty, permutation, platform-pair audit, candidate-validation, simulation and figure-generation scripts used for the manuscript. Paths reflect the archived working project and may require relocation when rerun.
""",
    )
    archive = SUPP / "Online_Resource_3.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as handle:
        for name in names:
            source = PAPER / "脚本" / name
            if not source.exists():
                raise FileNotFoundError(source)
            handle.write(source, arcname=f"Online_Resource_3/{name}")
        handle.write(readme, arcname="Online_Resource_3/README.md")
    return archive


def write_guidelines_and_metadata() -> None:
    shutil.copy2(
        Path(r"C:\Users\hthome\.codex\attachments\f9fa1c4b-f594-4847-ba2b-2ea7da6593b4\已粘贴的文本.txt"),
        GUIDE / "WJMB_Author_Guidelines_transcript_20261201.txt",
    )
    write_text(
        GUIDE / "README.md",
        """# World Journal of Microbiology and Biotechnology author guidelines

Official journal page: https://link.springer.com/journal/11274/submission-guidelines

Checked: 2026-12-01.

The journal text supplied with the task was retained verbatim. The official Author Checklist was downloaded from the journal page on 2026-12-01 and is retained as WJMB_Author_Checklist_official.docx. The checked submission copy is kept in 09_Submission_Checklist.
""",
    )


def write_submission_files() -> None:
    write_text(
        PACKAGE / "SUBMISSION_FILES.csv",
        """Upload order,File,Designation
1,01_Manuscript/Manuscript_WJMB.docx,Main manuscript with Tables 1-5, figure legends and embedded Figures 1-3
2,02_Title_Page/Title_Page_WJMB.docx,Complete title page and declarations
3,03_Cover_Letter/Cover_Letter_WJMB.docx,Cover letter
4,03_Figures/Fig1.pdf,Figure 1 vector artwork
5,03_Figures/Fig2.pdf,Figure 2 vector artwork
6,03_Figures/Fig3.pdf,Figure 3 vector artwork
7,03_Figures/Fig1.tif,Figure 1 600-dpi TIFF
8,03_Figures/Fig2.tif,Figure 2 600-dpi TIFF
9,03_Figures/Fig3.tif,Figure 3 600-dpi TIFF
10,03_Graphical_Abstract/Graphical_Abstract_WJMB.tiff,Optional graphical abstract
11,05_Supplementary_Information/Online_Resource_1.pdf,Accessions and audit tables
12,05_Supplementary_Information/Online_Resource_2.zip,Processed source data
13,05_Supplementary_Information/Online_Resource_3.zip,Analysis and figure code
14,09_Submission_Checklist/Author_Checklist_WJMB_checked.docx,Official WJMB author checklist
""",
    )
    write_text(PACKAGE / "REPOSITORY_URL.txt", DATA_REPOSITORY_URL)


def write_readme(abstract_words: int, body_words: int, checklist_boxes: int) -> None:
    write_text(
        PACKAGE / "README.md",
        f"""# World Journal of Microbiology and Biotechnology submission package

This folder contains the WJMB-formatted manuscript and all supporting submission files.

## Main upload files

- 01_Manuscript/Manuscript_WJMB.docx: A4 manuscript with 10-point Times New Roman, double spacing, automatic page numbers, five tables, grouped figure legends and embedded Figures 1-3.
- 02_Title_Page/Title_Page_WJMB.docx: title page with authors, affiliations, corresponding contact and acknowledgements.
- 03_Cover_Letter/Cover_Letter_WJMB.docx: cover letter emphasizing the microbial network-methodology question and distinguishing it from an agricultural evaluation.
- 03_Figures: Fig1-Fig3 in PDF, SVG, PNG and RGB TIFF.
- 03_Graphical_Abstract: optional graphical abstract TIFF and editable text document.
- 05_Supplementary_Information: Online Resource 1 PDF, processed source data archive and code archive.
- 09_Submission_Checklist/Author_Checklist_WJMB_checked.docx: official checklist with all {checklist_boxes} substantive boxes checked. The signature and date remain for the corresponding author.

## Internal files

- 04_Source: editable Markdown and Online Resource DOCX.
- 08_Guidelines: supplied guidelines transcript and official checklist template.
- 09_Submission_Checklist: compliance, hygiene, visual QA and submission readiness records.
- 10_Internal: internal QA renders and provenance. Do not upload.
- SUBMISSION_FILES.csv: proposed upload order and designation.
- 文件清单_SHA256.csv: byte sizes and SHA-256 values for every package file.

## Editorial status

The abstract is {abstract_words} words. The Introduction, Materials and methods, Results and Discussion contain approximately {body_words} words. Results and Discussion are separate, and Discussion does not repeat the Results narrative. No statistical result or conclusion was changed during reformatting.
""",
    )


def write_revision_note() -> None:
    write_text(
        CHECK / "WJMB_改稿说明.md",
        """# WJMB 改稿说明

本轮只做期刊适配和论证重组，没有重新计算、替换数值或升级结论。

| 项目 | 处理 |
| --- | --- |
| 标题 | 使用规范的 16S rRNA 表述，保留 rhizosphere bacteria 的生物学来源 |
| 摘要 | 控制在 WJMB 要求的 150-250 词，并把“broker rank 不可迁移”置于结果段核心 |
| 关键词 | 从 7 个压缩为 6 个，并按字母顺序排列 |
| 引言 | 重写为“网络角色作为待检验假设”的四段式论证 |
| 方法 | 改名 Materials and methods；AI 使用说明移入该方法部分；增加序列 accession 段 |
| 结果 | 把 betweenness broker 不迁移提前，degree 作为较弱且有条件的结果；合并冗余小节 |
| 讨论 | 完全重写为解释、应用含义和证据边界，不逐项复述结果 |
| 图注 | 统一改为 WJMB 的 Fig. 编号格式，图注集中在图件前 |
| 表格 | 五表保留并可编辑；正文加入明确的图表安放说明 |
| 声明 | 按 Statements and Declarations 统一置于 References 之后 |
| 排版 | A4、15 cm 文本宽度、10 pt Times New Roman、全文双倍行距、自动页码 |
| 补充材料 | Appendix 转为 Online Resource 1 PDF；源数据与代码分别转为 Online Resource 2/3 |
| 检查表 | 使用 WJMB 官方 Author Checklist，并勾选 12 个实质检查项 |

WJMB 的官方 checklist 明确排除一般农业主题。本稿保留作物根际作为数据来源，但投稿定位严格限定为微生物网络角色的跨研究可重复性，不涉及农艺处理、产量或管理推荐。
""",
    )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_manifest() -> Path:
    output = PACKAGE / "文件清单_SHA256.csv"
    files = sorted(
        path
        for path in PACKAGE.rglob("*")
        if path.is_file() and path != output
    )
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["relative_path", "bytes", "sha256"])
        for path in files:
            writer.writerow([path.relative_to(PACKAGE).as_posix(), path.stat().st_size, sha256(path)])
    return output


def main() -> None:
    ensure_directories()
    title_page = build_title_page_markdown()
    manuscript = build_manuscript_markdown()
    cover_letter = build_cover_letter_markdown()
    ga_text = build_graphical_abstract_markdown()
    online_resource = build_online_resource_markdown()

    write_text(SOURCE / "Manuscript_WJMB.md", manuscript)
    write_text(SOURCE / "Title_Page_WJMB.md", title_page)
    write_text(SOURCE / "Cover_Letter_WJMB.md", cover_letter)
    write_text(SOURCE / "Graphical_Abstract_Text_WJMB.md", ga_text)
    write_text(SOURCE / "Online_Resource_1_WJMB.md", online_resource)

    copy_figures()
    create_graphical_abstract()
    copy_source_data()
    copy_source_code()
    write_guidelines_and_metadata()
    checklist = create_checked_author_checklist()
    write_submission_files()

    save_docx(
        manuscript,
        PACKAGE / "01_Manuscript" / "Manuscript_WJMB.docx",
        title=TITLE,
        page_breaks=True,
        embedded_figures={number: FIGURES / f"Fig{number}.png" for number in (1, 2, 3)},
    )
    save_docx(
        title_page,
        PACKAGE / "02_Title_Page" / "Title_Page_WJMB.docx",
        title=TITLE,
        page_breaks=False,
        table_font_size=8.5,
    )
    save_docx(
        cover_letter,
        PACKAGE / "03_Cover_Letter" / "Cover_Letter_WJMB.docx",
        title="Cover Letter",
        page_breaks=False,
        double_spacing=False,
    )
    save_docx(
        ga_text,
        GA / "Graphical_Abstract_Text_WJMB.docx",
        title="Graphical Abstract",
        page_breaks=False,
        double_spacing=False,
    )
    save_docx(
        online_resource,
        SOURCE / "Online_Resource_1_WJMB.docx",
        title="Online Resource 1",
        page_breaks=False,
        table_font_size=7.5,
        double_spacing=False,
    )

    abstract_match = re.search(r"(?ms)^## Abstract\s*$\n(.*?)(?=^## Keywords\s*$)", manuscript)
    if not abstract_match:
        raise RuntimeError("Abstract section missing")
    abstract_words = len(re.findall(r"\b[\w-]+\b", abstract_match.group(1)))
    body_match = re.search(
        r"(?ms)^## Introduction\s*$\n(.*?)(?=^## Acknowledgements\s*$)",
        manuscript,
    )
    body_words = len(re.findall(r"\b[\w-]+\b", body_match.group(1) if body_match else ""))
    if not 150 <= abstract_words <= 250:
        raise RuntimeError(f"Abstract outside 150-250 words: {abstract_words}")

    write_readme(abstract_words, body_words, 12)
    write_revision_note()
    manifest = write_manifest()

    summary = {
        "package": str(PACKAGE),
        "title": TITLE,
        "abstract_words": abstract_words,
        "body_words": body_words,
        "keywords": 6,
        "main_figures": 3,
        "main_tables": 5,
        "author_checklist": str(checklist),
        "manifest": str(manifest),
    }
    write_text(QA / "build_summary.json", json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
