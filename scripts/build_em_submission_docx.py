#!/usr/bin/env python
"""Build the Environmental Microbiology submission package."""

from __future__ import annotations

import csv
import json
import re
import shutil
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(r"D:\CodexWork\mic-re")
PAPER = ROOT / "论文6-broker预测"
GENERIC = PAPER / "投稿包_通用基础_20261113"
PACKAGE = PAPER / "EM投稿包"
SOURCE = PACKAGE / "04_Source"
DATA = PACKAGE / "06_Source_Data"
APPENDIX = PACKAGE / "05_Appendix"
FIGURES = PACKAGE / "03_Figures"
GA = PACKAGE / "03_Graphical_Abstract"
CODE = PACKAGE / "07_Code"
GUIDE = PACKAGE / "08_Guidelines"
CHECK = PACKAGE / "09_Submission_Checklist"
INTERNAL = PACKAGE / "10_Internal"

GENERIC_SOURCE = GENERIC / "04_Source" / "manuscript_generic_submission.md"
GENERIC_TITLE = GENERIC / "04_Source" / "title_page_template.md"
GENERIC_DATA = GENERIC / "05_Source_Data"
GENERIC_FIGURES = GENERIC / "03_Figures"
GUIDE_TRANSCRIPT = Path(
    r"C:\Users\hthome\.codex\attachments\2a5bab37-6ec6-40d1-b0b6-a2f0cc73ae44\已粘贴的文本.txt"
)

NEW_TITLE = (
    "Broker-like network roles of rhizosphere bacteria do not transfer across "
    "independent ribosomal ribonucleic acid gene amplicon studies"
)
RUNNING_TITLE = "Broker roles do not transfer across studies"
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
    "The authors declare that they have no known competing financial interests or "
    "personal relationships that could have appeared to influence the work reported "
    "in this paper."
)
FUNDING_STATEMENT = "This research currently has no funding support."
AI_STATEMENT = (
    "Generative AI tools were used to assist with language editing and translation "
    "during the preparation of this manuscript. All AI-assisted output was carefully "
    "reviewed, verified, and edited by the authors, who take full responsibility for "
    "the accuracy, originality, and integrity of the content."
)
DATA_REPOSITORY_URL = "https://github.com/Taozw410/rhizosphere-broker-role-transfer"
DATA_REPOSITORY_ACCESS = (
    "The code repository is private while the manuscript is under review. "
    "Editors and reviewers can be granted access, and processed source data and "
    "analysis code are also included with the submission."
)

NEW_ABSTRACT = """Co-occurrence networks are widely used to nominate central and broker-like microbial taxa, but whether node-level roles persist across studies is unclear. We reconstructed one network per study for 43 development and nine pre-locked external rhizosphere studies of maize, rice and wheat using four association estimators and degree-preserving nulls. No random sample split was used. Across 1,068 taxa and 21,113 taxon-level observations, degree rank was more concordant between studies from the same platform (mean Spearman rho, 0.248-0.363) than between cross-crop studies (0.017-0.058), but weakened after multiplicity correction and abundance adjustment. Betweenness-based broker rank did not generalize across unrelated studies: means were -0.043 to 0.203 for same-platform pairs and close to zero otherwise. In external studies, cross-crop betweenness transfer ranged from -0.030 to 0.031 and development-to-external transfer from -0.010 to 0.023. Development-cohort equivalence tests largely excluded absolute rho values of 0.10 or greater for unrelated-study broker transfer, whereas some external intervals remained imprecise. External SparCC degree transfer was 0.115 before and 0.014 after abundance adjustment. Simulations reproduced role instability under empirical sample sizes. Public 16S data provide a weak, composition-linked degree signal but no transferable broker-rank biomarker."""

FONT = "Times New Roman"
PAGE_BREAK_BEFORE = {"Tables", "Figure Legends", "Author contributions"}
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
CP = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DC = "http://purl.org/dc/elements/1.1/"

AFTER_LNNUMTYPE = (
    "w:pgNumType",
    "w:cols",
    "w:formProt",
    "w:vAlign",
    "w:noEndnote",
    "w:titlePg",
    "w:textDirection",
    "w:bidi",
    "w:rtlGutter",
    "w:docGrid",
    "w:printerSettings",
    "w:sectPrChange",
)


def ensure_directories() -> None:
    for path in (
        PACKAGE,
        PACKAGE / "01_Manuscript",
        PACKAGE / "02_Title_Page",
        PACKAGE / "03_Cover_Letter",
        FIGURES,
        GA,
        SOURCE,
        APPENDIX,
        DATA,
        CODE,
        GUIDE,
        CHECK,
        INTERNAL / "99_QA",
    ):
        path.mkdir(parents=True, exist_ok=True)


def split_level2(markdown: str) -> tuple[str, dict[str, str]]:
    title = ""
    sections: dict[str, str] = {}
    current: str | None = None
    buffer: list[str] = []
    for raw_line in markdown.splitlines():
        line = raw_line.rstrip()
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        match = re.match(r"^##\s+(.*)$", line)
        if match:
            if current is not None:
                sections[current] = "\n".join(buffer).strip()
            current = match.group(1).strip()
            buffer = []
            continue
        if current is not None:
            buffer.append(line)
    if current is not None:
        sections[current] = "\n".join(buffer).strip()
    return title, sections


def transform_manuscript(source_text: str) -> tuple[str, int, int]:
    _, sections = split_level2(source_text)
    renames = {
        "Methods": "Experimental Procedures",
        "Conclusion": "Conclusions",
        "Acknowledgements": "Acknowledgments",
        "Competing interests": "Conflict of Interest Statement",
        "Author contributions": "Author Contributions",
        "Data and code availability": "Data Availability Statement",
        "Figures": "Figure Legends",
    }
    collected: dict[str, str] = {}
    for key, value in sections.items():
        collected[renames.get(key, key)] = value
    collected["Abstract"] = NEW_ABSTRACT
    collected["Author Contributions"] = AUTHOR_CONTRIBUTIONS
    collected["Conflict of Interest Statement"] = CONFLICT_STATEMENT
    collected["Funding"] = FUNDING_STATEMENT
    collected["Generative AI use"] = AI_STATEMENT
    collected["Data Availability Statement"] = f"""Raw sequencing reads remain available from the original public repositories under the accessions listed in Appendix A1 and A2. The development corpus comprised 43 network-eligible maize, rice and wheat rhizosphere studies. The external cohort comprises PRJDB13616, PRJDB19884, PRJEB104640, PRJEB76879, PRJNA1044052, PRJNA1062967, PRJNA1082480, PRJNA1089842 and PRJNA1095845. PRJNA1005591 and PRJNA1015669 were excluded at the marker screen, and PRJEB98904 was excluded at the post-taxonomy genus-assignment gate. No new sequence data were generated in this study. Derived feature matrices, role matrices, pair-level transfer estimates, study-block bootstrap outputs, simulation outputs and figure source data are supplied with the submission as source-data files. Custom analysis code is supplied in the source-code archive. The project repository is {DATA_REPOSITORY_URL}. {DATA_REPOSITORY_ACCESS}"""
    figure_legends = collected["Figure Legends"]
    for number in (1, 2, 3):
        if number > 1:
            figure_legends = figure_legends.replace(
                f"### Figure {number}",
                f"[[PAGEBREAK]]\n### Figure {number}",
                1,
            )
        figure_legends = figure_legends.replace(
            f"### Figure {number}",
            f"### Figure {number}\n\n[[FIGURE:{number}]]",
            1,
        )
    collected["Figure Legends"] = figure_legends

    order = [
        "Abstract",
        "Keywords",
        "Introduction",
        "Experimental Procedures",
        "Results",
        "Discussion",
        "Conclusions",
        "Acknowledgments",
        "Data Availability Statement",
        "Conflict of Interest Statement",
        "Author Contributions",
        "Funding",
        "Ethics statement",
        "Generative AI use",
        "References",
        "Tables",
        "Figure Legends",
    ]
    missing = [key for key in order if key not in collected]
    if missing:
        raise RuntimeError(f"Missing manuscript sections: {missing}")

    output = [
        f"# {NEW_TITLE}",
        "",
        AUTHORS,
        "",
        f"1. {AFFILIATION_1}",
        "",
        f"2. {AFFILIATION_2}",
        "",
        "*Correspondence: ZiWei Tao, taozw@gxust.edu.cn; ORCID 0000-0003-0310-748X.",
        "",
    ]
    for key in order:
        output.extend([f"## {key}", "", collected[key].strip(), ""])
    transformed = "\n".join(output).rstrip() + "\n"
    abstract_words = len(re.findall(r"\b[\w-]+\b", collected["Abstract"]))
    body = "\n".join(collected[key] for key in ("Introduction", "Experimental Procedures", "Results", "Discussion", "Conclusions"))
    body_words = len(re.findall(r"\b[\w-]+\b", body))
    return transformed, abstract_words, body_words


def build_title_markdown(abstract_words: int) -> str:
    return f"""# {NEW_TITLE}

## Running title

{RUNNING_TITLE}

## Authors

{AUTHORS}

## Affiliations

1. {AFFILIATION_1}

2. {AFFILIATION_2}

## Corresponding author

{CORRESPONDING_AUTHOR}

## Co-author contact details

{COAUTHOR_CONTACTS}

## Article information

| Item | Value |
| --- | --- |
| Article type | Research Article |
| Abstract | {abstract_words} words |
| Main figures | 3 |
| Main tables | 5 |
| Appendix | Yes |
| Keywords | rhizosphere microbiome; co-occurrence network; network reproducibility; broker taxa; betweenness; 16S rRNA; cross-study generalization |

## Author contributions

{AUTHOR_CONTRIBUTIONS}

## Conflict of Interest Statement

{CONFLICT_STATEMENT}

## Funding

{FUNDING_STATEMENT}

## Ethics statement

This study used previously generated public microbial sequence data. No new human participants or animals were involved, and no new ethical approval was required.

## Data Availability Statement

Raw sequence data remain available from the original public repositories under the accessions listed in Appendix A1 and A2. The external cohort comprises PRJDB13616, PRJDB19884, PRJEB104640, PRJEB76879, PRJNA1044052, PRJNA1062967, PRJNA1082480, PRJNA1089842 and PRJNA1095845. The project repository is {DATA_REPOSITORY_URL}. {DATA_REPOSITORY_ACCESS}

## Generative AI use

{AI_STATEMENT}
"""


def build_cover_letter_markdown() -> str:
    return f"""# Cover Letter

{NEW_TITLE}

Authors: ZiWei Tao, Jian Xie, Fan Yang

Dear Editors,

We submit our manuscript, "{NEW_TITLE}", for consideration as a Research Article in Environmental Microbiology.

The study provides a pre-locked, study-level test of whether network-derived degree, eigenvector and betweenness roles transfer across independent rhizosphere studies. It shows that degree contains a weak, composition-linked signal while betweenness-based broker rank does not transfer across unrelated studies. This distinction separates a reproducible network property from a portable taxon-level biomarker and provides equivalence, precision and simulation evidence for the negative result.

On behalf of all authors, the corresponding author confirms that all reported work is original; that all authors have seen and approved the final submitted version; that all prevailing local, national and international regulations and conventions, and normal scientific ethical practices, have been respected; and that consent is given for publication in Environmental Microbiology if the manuscript is accepted. The manuscript is not under consideration elsewhere.

{CONFLICT_STATEMENT}

The project repository is {DATA_REPOSITORY_URL}. {DATA_REPOSITORY_ACCESS}

Sincerely,

ZiWei Tao

{AFFILIATION_1}

taozw@gxust.edu.cn

ORCID: 0000-0003-0310-748X
"""


def build_ga_text_markdown() -> str:
    return f"""# Graphical Abstract Text

## Article title

{NEW_TITLE}

## Authors

ZiWei Tao*, Jian Xie, Fan Yang

## Summary

Do network-derived broker roles persist across studies? We reconstructed 43 development and nine pre-locked external rhizosphere networks and compared taxon-level roles across platforms, crops and cohorts. Degree showed only a weak abundance-linked signal, whereas betweenness-based broker rank did not transfer across unrelated studies.
"""


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def md_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        cleaned = [str(value).replace("|", "/").replace("\n", " ") for value in row]
        lines.append("| " + " | ".join(cleaned) + " |")
    return "\n".join(lines)


def build_appendix_markdown() -> str:
    development = [
        path.stem
        for path in sorted((PAPER / "分析输出" / "study_networks").glob("*.rds"))
    ]
    if len(development) != 43:
        raise RuntimeError(f"Expected 43 development networks, found {len(development)}")

    external = read_csv_rows(PAPER / "路线C外部队列" / "03_screening" / "routeC_final_project_status.csv")
    external_rows = [
        [
            row["project"],
            row["crop"],
            row["platform_cluster"],
            row["samples"],
            row["decision"],
            row.get("probe_reason", ""),
        ]
        for row in external
    ]
    audit = read_csv_rows(GENERIC_DATA / "same_platform_pair_audit.csv")
    audit_rows = [
        [
            row["cluster"],
            row["crop"],
            f'{row["project_A"]} / {row["project_B"]}',
            row["primer_A"] or row["primer_B"] or "Not reported",
            row["amplicon_A"] or row["amplicon_B"] or "Not reported",
            row["platform_confidence"],
        ]
        for row in audit
    ]
    simulations = read_csv_rows(GENERIC_DATA / "simulation_summary_empirical_scaled.csv")
    simulation_rows = [
        [
            row["scenario"],
            row["method"],
            row["pairs"],
            f'{float(row["degree_mean"]):.3f} ({float(row["degree_q05"]):.3f} to {float(row["degree_q95"]):.3f})',
            f'{float(row["betweenness_mean"]):.3f} ({float(row["betweenness_q05"]):.3f} to {float(row["betweenness_q95"]):.3f})',
        ]
        for row in simulations
    ]
    candidates = read_csv_rows(GENERIC_DATA / "external_candidate_enrichment_summary.csv")
    candidate_rows = [
        [
            row["estimator"],
            row["metric"],
            row["projects"],
            f'{float(row["mean"]):.3f} ({float(row["bootstrap_ci_low"]):.3f} to {float(row["bootstrap_ci_high"]):.3f})',
        ]
        for row in candidates
    ]
    development_table = md_table(
        ["Number", "Development project accession"],
        [[str(i + 1), accession] for i, accession in enumerate(development)],
    )
    return f"""# Appendix

## Appendix A1. Development project accessions

The 43 accessions below correspond to the network-eligible development studies used for role estimation.

{development_table}

## Appendix A2. External cohort lock and project disposition

The external cohort was locked before external networks were constructed. Marker, sample and taxonomy gates were applied without inspecting external role-transfer outcomes.

{md_table(["Project", "Crop", "Platform cluster", "Samples", "Decision", "Reason"], external_rows)}

## Appendix A3. Audit of same-platform development pairs

Each pair classified as same-platform was checked for centre, site, year, production system, primer, amplicon length and sample count.

{md_table(["Cluster", "Crop", "Projects", "Primer", "Amplicon length", "Platform confidence"], audit_rows)}

## Appendix A4. Empirical-scale role-transfer simulations

Simulations used sample and node counts drawn from the observed development distribution. Intervals are the 5th to 95th percentile across simulated study pairs.

{md_table(["Scenario", "Method", "Pairs", "Degree mean (5th-95th)", "Betweenness mean (5th-95th)"], simulation_rows)}

## Appendix A5. External test of the fixed candidate list

The 18 development-derived candidates were fixed before external role calculation. Differences and top-20% fractions were evaluated within each external study and then summarized across projects.

{md_table(["Estimator", "Metric", "Projects", "Mean (95% bootstrap interval)"], candidate_rows)}

## Appendix A6. Source-data inventory

All processed source-data tables are supplied in the source-data folder. Raw sequence reads remain in the original public repositories listed in Appendix A1 and A2.
"""


def set_run_font(run, size: float | None = None, bold: bool | None = None) -> None:
    run.font.name = FONT
    rfonts = run._element.get_or_add_rPr().rFonts
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def strip_paragraph_borders(style) -> None:
    p_pr = style.element.get_or_add_pPr()
    for border in p_pr.findall(qn("w:pBdr")):
        p_pr.remove(border)


def configure_document(document: Document, spacing: float = 1.5, compact: bool = False) -> None:
    normal = document.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(10 if compact else 11)
    if normal.element.rPr is not None and normal.element.rPr.rFonts is not None:
        normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.line_spacing = spacing
    normal.paragraph_format.space_after = Pt(3 if compact else 5)
    normal.paragraph_format.widow_control = True

    styles = {
        "Title": (17 if compact else 18, True, 8 if compact else 10),
        "Heading 1": (12 if compact else 14, True, 7 if compact else 10),
        "Heading 2": (11 if compact else 12, True, 5 if compact else 7),
        "Heading 3": (10 if compact else 11, True, 4 if compact else 5),
    }
    for name, (size, bold, before) in styles.items():
        style = document.styles[name]
        strip_paragraph_borders(style)
        style.font.name = FONT
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.italic = False
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(5)
        style.paragraph_format.keep_with_next = name != "Title"
        if style.element.rPr is not None and style.element.rPr.rFonts is not None:
            style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    for section in document.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11)
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        section.header_distance = Inches(0.45)
        section.footer_distance = Inches(0.45)


def set_line_numbering(section) -> None:
    sect_pr = section._sectPr
    for old in sect_pr.findall(qn("w:lnNumType")):
        sect_pr.remove(old)
    line_number = OxmlElement("w:lnNumType")
    line_number.set(qn("w:countBy"), "1")
    line_number.set(qn("w:start"), "1")
    line_number.set(qn("w:restart"), "continuous")
    reference = None
    for child in sect_pr:
        if child.tag in tuple(qn(tag) for tag in AFTER_LNNUMTYPE):
            reference = child
            break
    if reference is None:
        sect_pr.append(line_number)
    else:
        reference.addprevious(line_number)


def add_page_field(paragraph, prefix: str = "") -> None:
    if prefix:
        run = paragraph.add_run(prefix)
        set_run_font(run, 8)
    run = paragraph.add_run()
    set_run_font(run, 8)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instruction)
    run._r.append(end)


def add_footer(document: Document, label: str) -> None:
    for section in document.sections:
        footer = section.footer
        footer.is_linked_to_previous = False
        paragraph = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in list(paragraph.runs):
            run._element.getparent().remove(run._element)
        add_page_field(paragraph, prefix=label)


def set_cell_border(cell, color: str = "D9D9D9", size: str = "4") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def shade_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = tc_pr.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        tc_pr.append(shading)
    shading.set(qn("w:fill"), fill)


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def keep_row_together(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*)")


def add_inline(paragraph, text: str, font_size: float | None = None) -> None:
    for piece in INLINE.split(text):
        if not piece:
            continue
        if piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
            run = paragraph.add_run(piece[2:-2])
            set_run_font(run, font_size, bold=True)
        elif piece.startswith("*") and piece.endswith("*") and len(piece) > 2:
            run = paragraph.add_run(piece[1:-1])
            set_run_font(run, font_size)
            run.italic = True
        else:
            run = paragraph.add_run(piece)
            set_run_font(run, font_size)


def split_row(line: str) -> list[str]:
    line = line.strip().strip("|")
    return [cell.strip() for cell in line.split("|")]


def is_separator(line: str) -> bool:
    cells = split_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells)


def add_table(document: Document, rows: list[list[str]], font_size: float = 9) -> None:
    table = document.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for row_index, row in enumerate(rows):
        for col_index in range(len(rows[0])):
            cell = table.cell(row_index, col_index)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell.margin_top = Inches(0.035)
            cell.margin_bottom = Inches(0.035)
            cell.margin_left = Inches(0.05)
            cell.margin_right = Inches(0.05)
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.0
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if col_index == 0 else WD_ALIGN_PARAGRAPH.CENTER
            value = row[col_index] if col_index < len(row) else ""
            add_inline(paragraph, value, font_size=font_size)
            set_cell_border(cell)
            if row_index == 0:
                shade_cell(cell, "1F4E79")
                for run in paragraph.runs:
                    run.font.color.rgb = RGBColor(255, 255, 255)
                    run.bold = True
            elif row_index % 2 == 0:
                shade_cell(cell, "F2F2F2")
        keep_row_together(table.rows[row_index])
    set_repeat_table_header(table.rows[0])
    document.add_paragraph()


def render_markdown(
    document: Document,
    markdown: str,
    *,
    page_breaks: bool,
    table_font_size: float = 9,
    embedded_figures: dict[int, Path] | None = None,
) -> None:
    lines = markdown.splitlines()
    index = 0
    first_title = True
    while index < len(lines):
        stripped = lines[index].strip()
        if not stripped:
            index += 1
            continue
        if stripped == "[[PAGEBREAK]]":
            document.add_page_break()
            index += 1
            continue
        figure_marker = re.fullmatch(r"\[\[FIGURE:(\d+)\]\]", stripped)
        if figure_marker:
            if not embedded_figures:
                raise RuntimeError("Figure marker found without embedded figure paths")
            number = int(figure_marker.group(1))
            figure_path = embedded_figures.get(number)
            if figure_path is None or not figure_path.exists():
                raise FileNotFoundError(figure_path)
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_before = Pt(8)
            paragraph.paragraph_format.space_after = Pt(8)
            paragraph.paragraph_format.keep_with_next = True
            paragraph.add_run().add_picture(str(figure_path), width=Inches(6.5))
            index += 1
            continue
        if stripped.startswith("|") and index + 1 < len(lines) and is_separator(lines[index + 1]):
            rows = [split_row(stripped)]
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                rows.append(split_row(lines[index]))
                index += 1
            add_table(document, rows, font_size=table_font_size)
            continue
        heading = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2).strip()
            if page_breaks and text in PAGE_BREAK_BEFORE:
                document.add_page_break()
            if level == 1:
                paragraph = document.add_paragraph(style="Title")
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                paragraph.paragraph_format.space_before = Pt(0 if first_title else 10)
                paragraph.paragraph_format.space_after = Pt(12)
                run = paragraph.add_run(text)
                set_run_font(run, 18, bold=True)
                first_title = False
            else:
                paragraph = document.add_paragraph(style=f"Heading {level - 1}")
                add_inline(paragraph, text)
            index += 1
            continue
        if stripped.startswith(("- ", "* ")):
            paragraph = document.add_paragraph(style="List Bullet")
            paragraph.paragraph_format.space_after = Pt(4)
            add_inline(paragraph, stripped[2:].strip())
            index += 1
            continue

        buffer = [stripped]
        index += 1
        while index < len(lines):
            next_line = lines[index].strip()
            if not next_line or next_line.startswith(("|", "#", "- ", "* ")):
                break
            buffer.append(next_line)
            index += 1
        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.space_after = Pt(5)
        add_inline(paragraph, " ".join(buffer))


def clear_core_properties(document: Document, title: str) -> None:
    props = document.core_properties
    props.author = ""
    props.last_modified_by = ""
    props.title = title
    props.subject = ""
    props.comments = ""
    props.category = ""
    props.keywords = ""
    props.revision = 1


def write_docx(markdown: str, output: Path, *, title: str, spacing: float, page_breaks: bool, line_numbers: bool, footer: str, table_font_size: float = 9, compact: bool = False) -> None:
    document = Document()
    configure_document(document, spacing=spacing, compact=compact)
    render_markdown(
        document,
        markdown,
        page_breaks=page_breaks,
        table_font_size=table_font_size,
        embedded_figures=(
            {number: FIGURES / f"Figure{number}.png" for number in (1, 2, 3)}
            if output.name == "Manuscript_EM.docx"
            else None
        ),
    )
    if line_numbers:
        for section in document.sections:
            set_line_numbering(section)
    add_footer(document, footer)
    clear_core_properties(document, title)
    output.parent.mkdir(parents=True, exist_ok=True)
    document.save(output)


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: tuple[int, int, int, int],
    font: ImageFont.FreeTypeFont,
    fill: str,
    align: str = "center",
) -> None:
    words = text.split()
    lines: list[str] = []
    current = ""
    max_width = box[2] - box[0]
    for word in words:
        candidate = f"{current} {word}".strip()
        width = draw.textbbox((0, 0), candidate, font=font)[2]
        if width <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    heights = [draw.textbbox((0, 0), line, font=font)[3] for line in lines]
    total_height = sum(heights) + max(0, len(lines) - 1) * 14
    y = box[1] + ((box[3] - box[1]) - total_height) // 2
    for line, height in zip(lines, heights):
        width = draw.textbbox((0, 0), line, font=font)[2]
        if align == "center":
            x = box[0] + (max_width - width) // 2
        else:
            x = box[0]
        draw.text((x, y), line, font=font, fill=fill)
        y += height + 14


def create_graphical_abstract() -> tuple[Path, Path]:
    width, height = 1181, 1417
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 58)
    body_font = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", 39)
    label_font = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 34)

    draw.rectangle((0, 0, width, 210), fill="#17365D")
    draw.text((70, 54), "Do broker roles", font=title_font, fill="white")
    draw.text((70, 122), "transfer across studies?", font=title_font, fill="white")

    boxes = [
        ((80, 285, 510, 470), "43 development\nnetworks", "#DCE6F1"),
        ((670, 285, 1100, 470), "9 pre-locked\nexternal networks", "#DCE6F1"),
    ]
    for box, text, fill in boxes:
        draw.rounded_rectangle(box, radius=28, fill=fill, outline="#17365D", width=5)
        draw_wrapped(draw, text.replace("\n", " "), (box[0] + 24, box[1] + 24, box[2] - 24, box[3] - 24), label_font, "#17365D")

    draw.line((510, 378, 670, 378), fill="#17365D", width=8)
    draw.polygon([(670, 378), (640, 358), (640, 398)], fill="#17365D")

    draw.text((84, 545), "Taxon-level roles tested", font=label_font, fill="#17365D")
    roles = ["degree", "eigenvector", "betweenness"]
    for i, role in enumerate(roles):
        x = 90 + i * 335
        draw.rounded_rectangle((x, 615, x + 280, 740), radius=22, fill="#EDF3F9", outline="#9FBAD5", width=4)
        draw.text((x + 30, 655), role, font=body_font, fill="#17365D")

    draw.rounded_rectangle((88, 830, 1093, 985), radius=30, fill="#F8E7D4", outline="#C55A11", width=5)
    draw.text((125, 865), "Degree: weak, abundance-linked signal", font=body_font, fill="#843C0C")

    draw.rounded_rectangle((88, 1050, 1093, 1205), radius=30, fill="#F4D6D6", outline="#A61B1B", width=5)
    draw.text((125, 1085), "Broker rank: not transferable", font=body_font, fill="#7F1414")

    draw.text((88, 1300), "Centrality is a network property, not a portable taxon trait", font=label_font, fill="#17365D")

    tiff = GA / "Graphical_Abstract_50x60mm_600dpi.tiff"
    png = GA / "Graphical_Abstract_50x60mm_preview.png"
    image.save(tiff, dpi=(600, 600), compression="tiff_lzw")
    image.save(png, dpi=(600, 600))
    return tiff, png


def create_source_code_archive() -> Path:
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
    archive_path = CODE / "EM_analysis_code.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in names:
            source = PAPER / "脚本" / name
            if not source.exists():
                raise FileNotFoundError(source)
            archive.write(source, arcname=f"EM_analysis_code/{name}")
        readme = CODE / "CODE_README.md"
        archive.write(readme, arcname="EM_analysis_code/CODE_README.md")
    return archive_path


def create_source_data_archive() -> Path:
    archive_path = PACKAGE / "06_Source_Data.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(DATA.iterdir()):
            if path.is_file() and path != archive_path:
                archive.write(path, arcname=f"EM_Source_Data/{path.name}")
    return archive_path


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def copy_inputs(abstract_words: int, title_markdown: str, cover_letter: str, ga_text: str, appendix: str, manuscript: str) -> None:
    write_text(SOURCE / "Manuscript_EM.md", manuscript)
    write_text(SOURCE / "Title_Page_EM.md", title_markdown)
    write_text(SOURCE / "Cover_Letter_EM.md", cover_letter)
    write_text(SOURCE / "Graphical_Abstract_Text_EM.md", ga_text)
    write_text(APPENDIX / "Appendix_EM.md", appendix)

    shutil.copy2(GUIDE_TRANSCRIPT, GUIDE / "EM_Author_Guidelines_transcript_20261113.txt")
    for source in GENERIC_DATA.iterdir():
        if source.is_file():
            shutil.copy2(source, DATA / source.name)
    for source in GENERIC_FIGURES.iterdir():
        if source.is_file():
            shutil.copy2(source, FIGURES / source.name)
    shutil.copytree(GENERIC, INTERNAL / "通用基础包_备份", dirs_exist_ok=True)
    for source_name in ("数据状态与复现说明.md", "README.md"):
        source = PAPER / source_name
        if source.exists():
            shutil.copy2(source, INTERNAL / f"项目_{source_name}")

    write_text(
        GUIDE / "README.md",
        f"""# Environmental Microbiology author guidelines

Official source: https://enviromicro-journals.onlinelibrary.wiley.com/hub/journal/14622920/homepage/forauthors.html

Access date: 2026-11-13.

The live Wiley page was protected by a Cloudflare verification page in the automated browser. The journal text supplied to this task was retained verbatim as EM_Author_Guidelines_transcript_20261113.txt and used as the controlling local transcript for formatting. The submission checklist identifies requirements that depend on current online-system fields.
""",
    )
    write_text(
        CODE / "CODE_README.md",
        """# Analysis code and reproducibility

This archive contains the study-level network assembly, role-transfer, uncertainty, permutation, platform-pair audit, candidate-validation, simulation and figure-generation scripts used for the manuscript.

The original public sequence read accessions are listed in Appendix A1 and A2. Processed source-data tables are provided separately. Paths in the analysis archive reflect the archived working project and may require relocation when rerun.
""",
    )
    write_text(
        PACKAGE / "SUBMISSION_FILES.csv",
        "Upload order,File,Designation\n"
        "1,01_Manuscript/Manuscript_EM.docx,Main document with embedded Tables 1-5 and Figures 1-3\n"
        "2,02_Title_Page/Title_Page_EM.docx,Title page\n"
        "3,03_Cover_Letter/Cover_Letter_EM.docx,Cover letter\n"
        "4,03_Figures/Figure1.tiff,Optional high-resolution Figure 1\n"
        "5,03_Figures/Figure2.tiff,Optional high-resolution Figure 2\n"
        "6,03_Figures/Figure3.tiff,Optional high-resolution Figure 3\n"
        "7,03_Graphical_Abstract/Graphical_Abstract_50x60mm_600dpi.tiff,Graphical abstract image\n"
        "8,03_Graphical_Abstract/Graphical_Abstract_Text_EM.docx,Graphical abstract text\n"
        "9,05_Appendix/Appendix_EM.docx,Appendix\n"
        "10,06_Source_Data.zip,Source data\n"
        "11,07_Code/EM_analysis_code.zip,Source-code archive\n",
    )
    write_text(PACKAGE / "REPOSITORY_URL.txt", f"{DATA_REPOSITORY_URL}\n")


def write_package_readme(abstract_words: int, body_words: int) -> None:
    write_text(
        PACKAGE / "README.md",
        f"""# Environmental Microbiology submission package

This folder contains the journal-formatted manuscript and all supporting files for submission to Environmental Microbiology.

## Upload files

- 01_Manuscript/Manuscript_EM.docx: complete main manuscript with line numbers, page numbers, five tables and Figures 1-3 embedded before their legends.
- 02_Title_Page/Title_Page_EM.docx: title page template with running title and all journal-required declarations.
- 03_Cover_Letter/Cover_Letter_EM.docx: cover letter addressing the six confirmations specified by the journal.
- 03_Figures: Figure 1-3 in TIFF, PDF, SVG and PNG.
- 03_Graphical_Abstract: a 50 x 60 mm, 600-dpi TIFF and a graphical-abstract text document.
- 05_Appendix/Appendix_EM.docx: Appendix A1-A6.
- 06_Source_Data: processed source-data tables.
- 06_Source_Data.zip: upload-ready archive of the processed source-data tables.
- 07_Code/EM_analysis_code.zip: custom analysis and figure code.
- 08_Guidelines: the controlling author-guideline transcript and source URL.

## Internal files

- 04_Source: editable Markdown sources.
- 09_Submission_Checklist: compliance, hygiene and submission checklists.
- 10_Internal: prior package materials and QA renders. Do not upload this folder.
- SUBMISSION_FILES.csv: proposed upload order and file designation.
- 文件清单_SHA256.csv: byte sizes and SHA-256 hashes for package integrity.

## Editorial status

The abstract is {abstract_words} words. The Introduction-to-Conclusions body is approximately {body_words} words. Author names, affiliations, contact details, ORCID, CRediT contributions, funding, competing-interest and generative-AI statements have been populated from the author-supplied submission information. The private review repository is {DATA_REPOSITORY_URL}.
""",
    )


def write_revision_note() -> None:
    write_text(
        CHECK / "EM_改稿说明.md",
        """# Environmental Microbiology 改稿说明

本轮只做期刊适配，没有重算、改写或新增研究结果。

| 修改项 | 处理 |
| --- | --- |
| 标题 | 删除题名中的缩写，改为完整的 ribosomal ribonucleic acid gene amplicon 表述 |
| 摘要 | 由 299 词压缩至 200 词，同时保留设计、关键效应、边界和结论 |
| 章节 | Results 前置，Methods 改名为 Experimental Procedures，Conclusion 改为 Conclusions，Figures 改为 Figure Legends |
| 声明顺序 | Acknowledgments、Data Availability、Conflict of Interest、Author Contributions、Funding、Ethics、Generative AI 置于 References 之前 |
| 图和表 | 5 个表格保留在主稿内；3 张主图嵌入 Figure Legends 部分，按图题、图件、图注排列，每张图独立起页 |
| 题名页 | 回填作者、单位、邮箱、通信作者、ORCID、CRediT、数据可用性、资助、利益冲突和 AI 使用声明 |
| Cover letter | 按指南写入标题、研究推进、原创性、全体作者批准、伦理合规和发表同意 |
| Graphical abstract | 新增 43 词、3 句的文字稿及 50 x 60 mm、600-dpi TIFF |
| Appendix | 新增 A1-A6，包括 43 个 development accession、外部队列处置、同平台审计、模拟和候选验证摘要 |
| 源数据与代码 | 新增上传用 ZIP，并保留可编辑 CSV 和源码 |
| 代码仓库 | 回填 {DATA_REPOSITORY_URL}；稿件、题名页和 cover letter 同时说明审稿期私有访问安排 |
| 参考文献 | 保留全稿一致的 Harvard 风格；指南的 free-format 政策允许自选统一格式 |

作者与声明信息回填自 D:\\CodexWork\\投稿信息.txt。数据可用性使用稿件已有的公开项目 accession、Appendix A1-A2 和随稿源数据说明；未虚构仓库 DOI。
""",
    )


def main() -> None:
    ensure_directories()
    original = GENERIC_SOURCE.read_text(encoding="utf-8")
    manuscript, abstract_words, body_words = transform_manuscript(original)
    if abstract_words > 200:
        raise RuntimeError(f"Abstract exceeds 200 words: {abstract_words}")
    if len(RUNNING_TITLE) > 50:
        raise RuntimeError(f"Running title exceeds 50 characters: {len(RUNNING_TITLE)}")

    title_markdown = build_title_markdown(abstract_words)
    cover_letter = build_cover_letter_markdown()
    ga_text = build_ga_text_markdown()
    appendix = build_appendix_markdown()
    copy_inputs(abstract_words, title_markdown, cover_letter, ga_text, appendix, manuscript)

    write_docx(
        manuscript,
        PACKAGE / "01_Manuscript" / "Manuscript_EM.docx",
        title=NEW_TITLE,
        spacing=1.5,
        page_breaks=True,
        line_numbers=True,
        footer="Page ",
    )
    write_docx(
        title_markdown,
        PACKAGE / "02_Title_Page" / "Title_Page_EM.docx",
        title=NEW_TITLE,
        spacing=1.0,
        page_breaks=True,
        line_numbers=False,
        footer="Title page | ",
        table_font_size=8,
        compact=True,
    )
    write_docx(
        cover_letter,
        PACKAGE / "03_Cover_Letter" / "Cover_Letter_EM.docx",
        title="Cover letter",
        spacing=1.2,
        page_breaks=False,
        line_numbers=False,
        footer="Cover letter | ",
    )
    write_docx(
        appendix,
        APPENDIX / "Appendix_EM.docx",
        title="Appendix",
        spacing=1.2,
        page_breaks=False,
        line_numbers=True,
        footer="Appendix | ",
        table_font_size=8,
    )
    write_docx(
        ga_text,
        GA / "Graphical_Abstract_Text_EM.docx",
        title="Graphical abstract text",
        spacing=1.2,
        page_breaks=False,
        line_numbers=False,
        footer="Graphical abstract | ",
    )
    create_graphical_abstract()
    create_source_data_archive()
    create_source_code_archive()
    write_package_readme(abstract_words, body_words)
    write_revision_note()

    (INTERNAL / "99_QA" / "build_summary.json").write_text(
        json.dumps(
            {
                "title": NEW_TITLE,
                "title_characters": len(NEW_TITLE),
                "running_title": RUNNING_TITLE,
                "running_title_characters": len(RUNNING_TITLE),
                "abstract_words": abstract_words,
                "body_words": body_words,
                "keywords": 7,
                "main_figures": 3,
                "main_tables": 5,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"package": str(PACKAGE), "abstract_words": abstract_words, "body_words": body_words}, ensure_ascii=False))


if __name__ == "__main__":
    main()
