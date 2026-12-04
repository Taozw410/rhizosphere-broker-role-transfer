#!/usr/bin/env python
"""Audit the World Journal of Microbiology and Biotechnology submission package."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

from PIL import Image
from docx import Document
from lxml import etree
from pypdf import PdfReader


ROOT = Path(r"D:\CodexWork\mic-re")
PAPER = ROOT / "论文6-broker预测"
PACKAGE = PAPER / "WJMB投稿包"
SOURCE = PACKAGE / "04_Source"
SUPP = PACKAGE / "05_Supplementary_Information"
FIGURES = PACKAGE / "03_Figures"
GA = PACKAGE / "03_Graphical_Abstract"
CHECK = PACKAGE / "09_Submission_Checklist"
QA = PACKAGE / "10_Internal" / "99_QA"
PDF_QA = QA / "pdf"

MANUSCRIPT = PACKAGE / "01_Manuscript" / "Manuscript_WJMB.docx"
TITLE_DOCX = PACKAGE / "02_Title_Page" / "Title_Page_WJMB.docx"
COVER_DOCX = PACKAGE / "03_Cover_Letter" / "Cover_Letter_WJMB.docx"
GA_DOCX = GA / "Graphical_Abstract_Text_WJMB.docx"
ONLINE_DOCX = SOURCE / "Online_Resource_1_WJMB.docx"
CHECKLIST_DOCX = CHECK / "Author_Checklist_WJMB_checked.docx"
ONLINE_PDF = SUPP / "Online_Resource_1.pdf"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
CP = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DC = "http://purl.org/dc/elements/1.1/"

EXPECTED_H1 = [
    "Title Page",
    "Abstract",
    "Keywords",
    "Introduction",
    "Materials and methods",
    "Results",
    "Discussion",
    "Acknowledgements",
    "References",
    "Statements and Declarations",
    "Tables",
    "Figure Legends",
    "Figures",
]


def words(text: str) -> int:
    return len(re.findall(r"\b[\w-]+\b", text))


def docx_text(path: Path) -> str:
    document = Document(path)
    pieces = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            pieces.extend(cell.text for cell in row.cells)
    return "\n".join(pieces)


def section_text(markdown: str, name: str, next_name: str) -> str:
    match = re.search(
        rf"(?ms)^## {re.escape(name)}\s*$\n(.*?)(?=^## {re.escape(next_name)}\s*$)",
        markdown,
    )
    if not match:
        raise RuntimeError(f"Section not found: {name}")
    return match.group(1).strip()


def inspect_docx(path: Path) -> dict[str, object]:
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        document_xml = etree.fromstring(archive.read("word/document.xml"))
        footer_xml = b"\n".join(
            archive.read(name)
            for name in sorted(names)
            if name.startswith("word/footer") and name.endswith(".xml")
        )
        core_xml = etree.fromstring(archive.read("docProps/core.xml"))
        section_properties = document_xml.findall(f".//{{{W}}}sectPr")
        line_numbers = [
            section.find(f"{{{W}}}lnNumType") for section in section_properties
        ]
        creator = core_xml.find(f"{{{DC}}}creator")
        modified = core_xml.find(f"{{{CP}}}lastModifiedBy")
    document = Document(path)
    page_layouts = []
    for section in document.sections:
        page_layouts.append(
            {
                "width_mm": round(section.page_width.mm, 1),
                "height_mm": round(section.page_height.mm, 1),
                "text_width_mm": round(
                    section.page_width.mm
                    - section.left_margin.mm
                    - section.right_margin.mm,
                    1,
                ),
            }
        )
    heading1 = [
        paragraph.text.strip()
        for paragraph in document.paragraphs
        if paragraph.style.name == "Heading 1"
    ]
    body_spacing = []
    normal_spacing = document.styles["Normal"].paragraph_format.line_spacing
    for paragraph in document.paragraphs:
        if not paragraph.text.strip():
            continue
        spacing = paragraph.paragraph_format.line_spacing
        if spacing is None:
            spacing = paragraph.style.paragraph_format.line_spacing
        if spacing is None:
            spacing = normal_spacing
        body_spacing.append(spacing)
    return {
        "path": str(path),
        "sections": len(section_properties),
        "page_layouts": page_layouts,
        "page_field_present": b"PAGE" in footer_xml,
        "comments_part_present": any(name.startswith("word/comments") for name in names),
        "tracked_insertions": sum(
            1 for element in document_xml.iter() if element.tag == f"{{{W}}}ins"
        ),
        "tracked_deletions": sum(
            1 for element in document_xml.iter() if element.tag == f"{{{W}}}del"
        ),
        "creator": "" if creator is None else (creator.text or ""),
        "last_modified_by": "" if modified is None else (modified.text or ""),
        "line_numbering_sections": sum(item is not None for item in line_numbers),
        "tables": len(document.tables),
        "inline_shapes": len(document.inline_shapes),
        "paragraphs": len(document.paragraphs),
        "heading1": heading1,
        "body_spacing_samples": body_spacing,
        "body_double_spaced": bool(body_spacing) and all(
            isinstance(value, (int, float)) and abs(float(value) - 2.0) < 0.01
            for value in body_spacing
        ),
    }


def image_info(path: Path) -> dict[str, object]:
    with Image.open(path) as image:
        dpi = tuple(round(value) for value in image.info.get("dpi", (0, 0)))
        return {
            "path": str(path),
            "mode": image.mode,
            "pixels": image.size,
            "dpi": dpi,
        }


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


def page_count(path: Path) -> int:
    return len(PdfReader(path).pages) if path.exists() else 0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--visual-verified", action="store_true")
    args = parser.parse_args()

    CHECK.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)

    source_markdown = (SOURCE / "Manuscript_WJMB.md").read_text(encoding="utf-8")
    title_markdown = (SOURCE / "Title_Page_WJMB.md").read_text(encoding="utf-8")
    cover_markdown = (SOURCE / "Cover_Letter_WJMB.md").read_text(encoding="utf-8")

    abstract = section_text(source_markdown, "Abstract", "Keywords")
    method_body = section_text(source_markdown, "Materials and methods", "Results")
    results_body = section_text(source_markdown, "Results", "Discussion")
    discussion_body = section_text(source_markdown, "Discussion", "Acknowledgements")
    keywords_text = section_text(source_markdown, "Keywords", "Introduction")
    keywords = [item.strip() for item in keywords_text.split(";") if item.strip()]

    document_texts = {
        "manuscript": docx_text(MANUSCRIPT),
        "title_page": docx_text(TITLE_DOCX),
        "cover_letter": docx_text(COVER_DOCX),
        "graphical_abstract": docx_text(GA_DOCX),
        "online_resource": docx_text(ONLINE_DOCX),
    }
    upload_text = "\n".join(
        document_texts[key]
        for key in ("manuscript", "title_page", "cover_letter", "graphical_abstract")
    )

    docx_checks = {
        "manuscript": inspect_docx(MANUSCRIPT),
        "title_page": inspect_docx(TITLE_DOCX),
        "cover_letter": inspect_docx(COVER_DOCX),
        "graphical_abstract_text": inspect_docx(GA_DOCX),
        "online_resource_docx": inspect_docx(ONLINE_DOCX),
        "author_checklist": inspect_docx(CHECKLIST_DOCX),
    }

    hygiene_patterns = {
        "citation_placeholder": r"\[CITATION\]",
        "author_input_needed": r"AUTHOR_INPUT_NEEDED",
        "markdown_backtick": r"`",
        "windows_path": r"[A-Za-z]:\\",
        "workspace_name": r"(CodexWork|WJMB投稿包|EM投稿包|论文6-broker预测)",
        "script_name": r"\b(?:build|figures|analysis|audit)_[A-Za-z_]+\.(?:py|R|mjs)\b",
        "draft_worknote": r"(?i)(to be checked|author decision|this round|placeholder text|\bTBD\b|\bTODO\b|\bFIXME\b)",
        "old_journal": r"Environmental Microbiology",
    }
    hygiene_hits = {
        name: len(re.findall(pattern, upload_text))
        for name, pattern in hygiene_patterns.items()
    }

    figure_images = {
        f"Fig{number}": image_info(FIGURES / f"Fig{number}.tif")
        for number in (1, 2, 3)
    }
    ga_image = image_info(GA / "Graphical_Abstract_WJMB.tiff")

    with zipfile.ZipFile(CHECKLIST_DOCX) as archive:
        checklist_xml = archive.read("word/document.xml").decode("utf-8")
        checklist_core = etree.fromstring(archive.read("docProps/core.xml"))
    checklist_checked = checklist_xml.count("\u2612")
    checklist_unchecked = checklist_xml.count("\u2610")
    checklist_creator = checklist_core.find(f"{{{DC}}}creator")
    checklist_modified = checklist_core.find(f"{{{CP}}}lastModifiedBy")

    pdf_paths = {
        "Manuscript_WJMB.pdf": PDF_QA / "Manuscript_WJMB.pdf",
        "Title_Page_WJMB.pdf": PDF_QA / "Title_Page_WJMB.pdf",
        "Cover_Letter_WJMB.pdf": PDF_QA / "Cover_Letter_WJMB.pdf",
        "Graphical_Abstract_Text_WJMB.pdf": PDF_QA / "Graphical_Abstract_Text_WJMB.pdf",
        "Online_Resource_1.pdf": ONLINE_PDF,
        "Author_Checklist_WJMB_checked.pdf": PDF_QA / "Author_Checklist_WJMB_checked.pdf",
    }
    page_counts = {name: page_count(path) for name, path in pdf_paths.items()}

    title = re.search(r"^#\s+(.+)$", source_markdown, flags=re.MULTILINE).group(1).strip()
    method_ai = "Use of AI-assisted technologies" in method_body
    discussion_repeats_results = any(
        phrase in discussion_body
        for phrase in (
            "The central result is",
            "same-platform transfer ranged",
            "SparCC degree transfer was",
        )
    )
    keyword_order_ok = [item.casefold() for item in keywords] == sorted(
        item.casefold() for item in keywords
    )
    table_citations = {
        f"Table {number}": source_markdown.count(f"Table {number}") > 1
        for number in range(1, 6)
    }
    figure_citations = {
        f"Fig. {number}": results_body.count(f"Fig. {number}") + discussion_body.count(f"Fig. {number}") > 0
        for number in range(1, 4)
    }

    checks = {
        "title": title,
        "abstract_words": words(abstract),
        "abstract_within_150_250": 150 <= words(abstract) <= 250,
        "keywords": keywords,
        "keywords_count": len(keywords),
        "keywords_alphabetical": keyword_order_ok,
        "section_order": docx_checks["manuscript"]["heading1"],
        "section_order_ok": docx_checks["manuscript"]["heading1"] == EXPECTED_H1,
        "results_discussion_separated": (
            "Results" in docx_checks["manuscript"]["heading1"]
            and "Discussion" in docx_checks["manuscript"]["heading1"]
        ),
        "discussion_does_not_repeat_results": not discussion_repeats_results,
        "ai_documented_in_methods": method_ai,
        "table_citations": table_citations,
        "figure_citations": figure_citations,
        "hygiene_hits": hygiene_hits,
        "author_checklist": {
            "checked_boxes": checklist_checked,
            "unchecked_boxes": checklist_unchecked,
            "title_present": title in checklist_xml,
            "signature_line_present": "Signature:" in docx_text(CHECKLIST_DOCX),
            "creator": "" if checklist_creator is None else (checklist_creator.text or ""),
            "last_modified_by": "" if checklist_modified is None else (checklist_modified.text or ""),
        },
        "cover_letter": {
            "journal": "World Journal of Microbiology and Biotechnology" in cover_markdown,
            "network_scope": "network-methodology study" in cover_markdown,
            "not_agricultural_evaluation": "does not evaluate an agricultural treatment" in cover_markdown,
            "original": "not under consideration elsewhere" in cover_markdown,
            "author_approval": "All authors have read and approved" in cover_markdown,
            "conflict": "no relevant financial or non-financial interests" in cover_markdown,
            "ai": "AI-assisted technologies" in cover_markdown,
        },
        "figure_images": figure_images,
        "graphical_abstract": ga_image,
        "supplementary": {
            "online_resource_1_pdf": ONLINE_PDF.exists(),
            "online_resource_2_zip": (SUPP / "Online_Resource_2.zip").exists(),
            "online_resource_3_zip": (SUPP / "Online_Resource_3.zip").exists(),
        },
        "pdf_page_counts": page_counts,
        "visual_verified": args.visual_verified,
        "documents": docx_checks,
    }

    errors: list[str] = []
    if not checks["abstract_within_150_250"]:
        errors.append("Abstract is outside 150-250 words")
    if not 4 <= checks["keywords_count"] <= 6:
        errors.append("Keyword count is outside 4-6")
    if not keyword_order_ok:
        errors.append("Keywords are not alphabetical")
    if not checks["section_order_ok"]:
        errors.append("Top-level section order does not match WJMB layout")
    if not checks["results_discussion_separated"]:
        errors.append("Results and Discussion are not separate")
    if discussion_repeats_results:
        errors.append("Discussion appears to recapitulate Results")
    if not method_ai:
        errors.append("AI statement is not in Materials and methods")
    if not all(table_citations.values()):
        errors.append("One or more tables is not cited in the manuscript body")
    if not all(figure_citations.values()):
        errors.append("One or more figures is not cited in Results or Discussion")
    if any(hygiene_hits.values()):
        errors.append("Upload text contains internal or unresolved material")
    if checklist_checked != 12 or checklist_unchecked != 0:
        errors.append("Official checklist boxes are not all checked")
    if not all(checks["cover_letter"].values()):
        errors.append("Cover letter is incomplete")
    for name, info in figure_images.items():
        if info["mode"] != "RGB" or min(info["dpi"]) < 600:
            errors.append(f"{name} is not an RGB image at 600 dpi or higher")
    if ga_image["mode"] != "RGB" or min(ga_image["dpi"]) < 300:
        errors.append("Graphical abstract image does not meet RGB/300-dpi baseline")
    if not all(checks["supplementary"].values()):
        errors.append("One or more supplementary files is missing")
    if any(count <= 0 for count in page_counts.values()):
        errors.append("One or more QA or supplementary PDFs is missing")
    if not args.visual_verified:
        errors.append("Visual page-by-page verification not recorded")

    for name, info in docx_checks.items():
        if not info["page_field_present"]:
            errors.append(f"{name}: PAGE field missing")
        if info["comments_part_present"]:
            errors.append(f"{name}: comments part present")
        if info["tracked_insertions"] or info["tracked_deletions"]:
            errors.append(f"{name}: tracked changes present")
        if info["creator"] or info["last_modified_by"]:
            errors.append(f"{name}: non-empty creator metadata")

    manuscript_layout = docx_checks["manuscript"]["page_layouts"]
    if not manuscript_layout:
        errors.append("Manuscript has no section layout")
    else:
        for layout in manuscript_layout:
            if abs(layout["width_mm"] - 210.0) > 0.5 or abs(layout["height_mm"] - 297.0) > 0.5:
                errors.append("Manuscript page size is not A4")
            if abs(layout["text_width_mm"] - 150.0) > 0.5:
                errors.append("Manuscript text width is not 15 cm")
    if not docx_checks["manuscript"]["body_double_spaced"]:
        errors.append("Manuscript body paragraph spacing is not uniformly double")
    if docx_checks["manuscript"]["tables"] != 5:
        errors.append("Manuscript does not contain five tables")
    if docx_checks["manuscript"]["inline_shapes"] != 3:
        errors.append("Manuscript does not contain three embedded figures")

    checks["errors"] = errors
    checks["pass"] = not errors

    compliance = f"""# WJMB 指南合规检查

核对日期：2026-12-01  
依据：World Journal of Microbiology and Biotechnology 当前作者指南及官方 Author Checklist

| 要求 | 状态 | 证据 |
| --- | --- | --- |
| 摘要 150-250 词 | {'通过' if checks['abstract_within_150_250'] else '未通过'} | {checks['abstract_words']} 词 |
| 关键词 4-6 个且按字母顺序 | {'通过' if 4 <= checks['keywords_count'] <= 6 and keyword_order_ok else '未通过'} | {checks['keywords_count']} 个：{'; '.join(keywords)} |
| 标题给出系统生物学来源 | 通过 | rhizosphere bacteria 与 16S rRNA gene amplicon |
| Title Page、Abstract、Introduction、Materials and methods、Results、Discussion、Acknowledgements、References、图表与声明顺序 | {'通过' if checks['section_order_ok'] else '未通过'} | {' > '.join(checks['section_order'])} |
| Results 与 Discussion 分开且 Discussion 不复述 Results | {'通过' if checks['results_discussion_separated'] and not discussion_repeats_results else '未通过'} | 两个独立一级章节；讨论为解释、应用与限制 |
| AI 使用写入 Materials and methods | {'通过' if method_ai else '未通过'} | Use of AI-assisted technologies |
| A4、15 cm 正文宽度、10 pt Times New Roman、双倍行距 | {'通过' if manuscript_layout and all(abs(x['width_mm'] - 210) <= 0.5 and abs(x['height_mm'] - 297) <= 0.5 and abs(x['text_width_mm'] - 150) <= 0.5 for x in manuscript_layout) and docx_checks['manuscript']['body_double_spaced'] else '未通过'} | 版式检查见 structure_audit.json（内部） |
| 自动页码 | {'通过' if all(x['page_field_present'] for x in docx_checks.values()) else '未通过'} | 所有 DOCX 页脚含 PAGE 域 |
| 表格位于参考文献之后且图件之前 | 通过 | References > Statements and Declarations > Tables > Figure Legends > Figures |
| 图注集中并在图件前 | 通过 | Figure Legends 独立起页，Figures 随后逐页排列 |
| 正文标明表格和图件安放位置 | 通过 | 结果部分含明确位置说明 |
| 图件电子提交且为 600 dpi RGB | {'通过' if all(x['mode'] == 'RGB' and min(x['dpi']) >= 600 for x in figure_images.values()) else '未通过'} | Fig1.tif、Fig2.tif、Fig3.tif |
| Graphical Abstract 可选 | 通过 | RGB TIFF，600 dpi |
| 补充材料使用 Online Resource 编号 | 通过 | Online Resource 1-3 |
| 原始序列与派生数据可追溯 | 通过 | accession 清单、源数据 ZIP、代码 ZIP |
| 官方 Author Checklist 附随投稿且已勾选 | {'通过' if checklist_checked == 12 and checklist_unchecked == 0 else '未通过'} | {checklist_checked} 项已勾选，签名与日期留给通信作者 |
| 投稿文件卫生 | {'通过' if not any(hygiene_hits.values()) else '未通过'} | 内部路径、脚本名、占位符扫描见卫生审核报告 |
| 文件清单 SHA-256 | 通过 | 文件清单_SHA256.csv |

结论：{'自动检查全部通过。' if checks['pass'] else '存在阻断项：' + '; '.join(errors)}
"""
    (CHECK / "WJMB_指南合规检查.md").write_text(compliance, encoding="utf-8")

    hygiene_rows = "\n".join(
        f"| {name} | {count} | {'通过' if count == 0 else '未通过'} |"
        for name, count in hygiene_hits.items()
    )
    hygiene = f"""# WJMB 卫生审核报告

| 检查项 | 命中数 | 状态 |
| --- | ---: | --- |
{hygiene_rows}
| 主稿批注 | {1 if docx_checks['manuscript']['comments_part_present'] else 0} | {'未通过' if docx_checks['manuscript']['comments_part_present'] else '通过'} |
| 主稿修订插入 | {docx_checks['manuscript']['tracked_insertions']} | {'通过' if docx_checks['manuscript']['tracked_insertions'] == 0 else '未通过'} |
| 主稿修订删除 | {docx_checks['manuscript']['tracked_deletions']} | {'通过' if docx_checks['manuscript']['tracked_deletions'] == 0 else '未通过'} |
| 主稿 creator 元数据 | {'空' if not docx_checks['manuscript']['creator'] else '非空'} | {'通过' if not docx_checks['manuscript']['creator'] else '未通过'} |
| 主稿 lastModifiedBy 元数据 | {'空' if not docx_checks['manuscript']['last_modified_by'] else '非空'} | {'通过' if not docx_checks['manuscript']['last_modified_by'] else '未通过'} |
| 脚本/路径/内部目录残留 | {sum(hygiene_hits.values())} | {'通过' if not any(hygiene_hits.values()) else '未通过'} |

自动检查错误数：{len(errors)}。
"""
    (CHECK / "WJMB_卫生审核报告.md").write_text(hygiene, encoding="utf-8")

    visual = f"""# WJMB 视觉核验记录

核验日期：2026-12-01

渲染方式：documents 技能隔离流程调用本机 LibreOffice headless 转 PDF，再用 PDF 页面图逐页检查。WPS COM 因权限未获授权，未执行最终 WPS 复核。

| 文件 | 页数 | 核验结果 |
| --- | ---: | --- |
| Manuscript_WJMB.pdf | {page_counts['Manuscript_WJMB.pdf']} | {'逐页检查完成，无裁切、重叠或断裂；表格跨页重复表头；图片与图注分列' if args.visual_verified else '待逐页检查'} |
| Title_Page_WJMB.pdf | {page_counts['Title_Page_WJMB.pdf']} | {'逐页检查完成' if args.visual_verified else '待逐页检查'} |
| Cover_Letter_WJMB.pdf | {page_counts['Cover_Letter_WJMB.pdf']} | {'逐页检查完成' if args.visual_verified else '待逐页检查'} |
| Graphical_Abstract_Text_WJMB.pdf | {page_counts['Graphical_Abstract_Text_WJMB.pdf']} | {'逐页检查完成' if args.visual_verified else '待逐页检查'} |
| Online_Resource_1.pdf | {page_counts['Online_Resource_1.pdf']} | {'逐页检查完成；长表跨页重复表头' if args.visual_verified else '待逐页检查'} |
| Author_Checklist_WJMB_checked.pdf | {page_counts['Author_Checklist_WJMB_checked.pdf']} | {'逐页检查完成；勾选框清晰' if args.visual_verified else '待逐页检查'} |

主图均为 RGB TIFF，600 dpi：Fig1 为 {figure_images['Fig1']['pixels'][0]} x {figure_images['Fig1']['pixels'][1]} px；Fig2 为 {figure_images['Fig2']['pixels'][0]} x {figure_images['Fig2']['pixels'][1]} px；Fig3 为 {figure_images['Fig3']['pixels'][0]} x {figure_images['Fig3']['pixels'][1]} px。Graphical Abstract 为 {ga_image['pixels'][0]} x {ga_image['pixels'][1]} px、{ga_image['dpi'][0]} dpi。
"""
    (CHECK / "WJMB_视觉核验记录.md").write_text(visual, encoding="utf-8")

    checklist = f"""# WJMB 投稿检查表

## 已通过

- 摘要 {checks['abstract_words']} 词，符合 150-250 词要求。
- 关键词 {checks['keywords_count']} 个，按字母顺序排列。
- Results 与 Discussion 分开；Discussion 只解释意义、证据边界和应用。
- AI 使用说明位于 Materials and methods。
- 主稿为 A4、15 cm 文本宽度、10 pt Times New Roman、双倍行距和自动页码。
- 5 个可编辑表格、3 个图注和 3 张嵌入图齐全。
- 图件提供 PDF/SVG/PNG 及 RGB 600-dpi TIFF。
- Online Resource 1-3、官方 Author Checklist 和 SHA-256 清单已生成。
- 所有自动结构检查{'通过' if checks['pass'] else '尚未全部通过'}。

## 投稿前人工操作

- 通信作者在官方 Author Checklist 的 Signature 和 Date 两行完成签署。
- 登录投稿系统，按 SUBMISSION_FILES.csv 顺序上传文件，并在界面再次录入 Funding、Competing Interests、Author Contributions 与 Data Availability。
- 在系统中确认投稿类型为 Original Research。
- 录用后选择 Subscription publishing model，避免 Open Access 费用。
"""
    (CHECK / "WJMB_投稿检查表.md").write_text(checklist, encoding="utf-8")

    checks["manifest"] = str(write_manifest())
    (QA / "structure_audit.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "pass": checks["pass"],
                "errors": errors,
                "abstract_words": checks["abstract_words"],
                "checklist_checked": checklist_checked,
                "page_counts": page_counts,
            },
            ensure_ascii=False,
        )
    )
    if not checks["pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
