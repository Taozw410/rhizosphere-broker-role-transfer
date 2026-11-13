#!/usr/bin/env python
"""Build the anonymous generic manuscript and title-page template."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(r"D:\CodexWork\mic-re")
PACKAGE = ROOT / "论文6-broker预测" / "投稿包_通用基础_20261113"
SOURCE = PACKAGE / "04_Source"
MANUSCRIPT_MD = SOURCE / "manuscript_generic_submission.md"
TITLE_MD = SOURCE / "title_page_template.md"
MANUSCRIPT_DOCX = PACKAGE / "01_Manuscript" / "Manuscript_Anonymous_Generic.docx"
TITLE_DOCX = PACKAGE / "02_Title_Page" / "Title_Page_Template.docx"

FONT = "Times New Roman"
TITLE = (
    "Broker-like network roles of rhizosphere taxa do not generalize "
    "across 16S rRNA gene studies"
)
PAGE_BREAK_BEFORE = {"Tables"}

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


def set_run_font(run, size: float | None = None, bold: bool | None = None) -> None:
    run.font.name = FONT
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), FONT)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), FONT)
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), FONT)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def strip_paragraph_borders(style) -> None:
    p_pr = style.element.get_or_add_pPr()
    for border in p_pr.findall(qn("w:pBdr")):
        p_pr.remove(border)


def configure_styles(document: Document, spacing: float = 1.5) -> None:
    normal = document.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(11)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.line_spacing = spacing
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.widow_control = True

    styles = {
        "Title": (18, True, 10),
        "Heading 1": (14, True, 10),
        "Heading 2": (12, True, 7),
        "Heading 3": (11, True, 5),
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


def add_footer(section, label: str) -> None:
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
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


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
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    line = line.replace("\\|", "\x00")
    return [cell.strip().replace("\x00", "|") for cell in line.split("|")]


def is_separator(line: str) -> bool:
    cells = split_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells)


def add_table(document: Document, rows: list[list[str]]) -> None:
    table = document.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for row_index, row in enumerate(rows):
        width = len(rows[0])
        for col_index in range(width):
            cell = table.cell(row_index, col_index)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.0
            paragraph.alignment = (
                WD_ALIGN_PARAGRAPH.LEFT if col_index == 0 else WD_ALIGN_PARAGRAPH.CENTER
            )
            value = row[col_index] if col_index < len(row) else ""
            add_inline(paragraph, value, font_size=9)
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


def add_list_paragraph(document: Document, text: str) -> None:
    paragraph = document.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.space_after = Pt(4)
    add_inline(paragraph, text)


def render_markdown(
    document: Document,
    markdown: str,
    *,
    page_breaks: bool,
    line_numbers: bool,
) -> None:
    lines = markdown.splitlines()
    index = 0
    first_title = True
    while index < len(lines):
        stripped = lines[index].strip()
        if not stripped:
            index += 1
            continue
        if stripped.startswith("|") and index + 1 < len(lines) and is_separator(lines[index + 1]):
            rows = [split_row(stripped)]
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                rows.append(split_row(lines[index]))
                index += 1
            add_table(document, rows)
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
            add_list_paragraph(document, stripped[2:].strip())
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

    if line_numbers:
        for section in document.sections:
            set_line_numbering(section)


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


def build_manuscript() -> None:
    markdown = MANUSCRIPT_MD.read_text(encoding="utf-8")
    document = Document()
    configure_styles(document, spacing=1.5)
    render_markdown(document, markdown, page_breaks=True, line_numbers=True)
    for section in document.sections:
        add_footer(section, "Page ")
    clear_core_properties(document, TITLE)
    MANUSCRIPT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    document.save(MANUSCRIPT_DOCX)


def build_title_page() -> None:
    markdown = TITLE_MD.read_text(encoding="utf-8")
    document = Document()
    configure_styles(document, spacing=1.2)
    render_markdown(document, markdown, page_breaks=False, line_numbers=False)
    for section in document.sections:
        add_footer(section, "Title page | ")
    clear_core_properties(document, TITLE)
    TITLE_DOCX.parent.mkdir(parents=True, exist_ok=True)
    document.save(TITLE_DOCX)


def main() -> None:
    build_manuscript()
    build_title_page()
    print(MANUSCRIPT_DOCX)
    print(TITLE_DOCX)


if __name__ == "__main__":
    main()
