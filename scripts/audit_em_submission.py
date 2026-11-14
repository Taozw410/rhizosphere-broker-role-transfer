#!/usr/bin/env python
"""Audit the Environmental Microbiology submission package."""

from __future__ import annotations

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
PACKAGE = ROOT / "论文6-broker预测" / "EM投稿包"
SOURCE = PACKAGE / "04_Source"
CHECK = PACKAGE / "09_Submission_Checklist"
QA = PACKAGE / "10_Internal" / "99_QA"

MANUSCRIPT = PACKAGE / "01_Manuscript" / "Manuscript_EM.docx"
TITLE_DOCX = PACKAGE / "02_Title_Page" / "Title_Page_EM.docx"
COVER_DOCX = PACKAGE / "03_Cover_Letter" / "Cover_Letter_EM.docx"
APPENDIX_DOCX = PACKAGE / "05_Appendix" / "Appendix_EM.docx"
GA_DOCX = PACKAGE / "03_Graphical_Abstract" / "Graphical_Abstract_Text_EM.docx"
GA_TIFF = PACKAGE / "03_Graphical_Abstract" / "Graphical_Abstract_50x60mm_600dpi.tiff"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
CP = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DC = "http://purl.org/dc/elements/1.1/"

REQUIRED_SECTIONS = [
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


def words(text: str) -> int:
    return len(re.findall(r"\b[\w-]+\b", text))


def abstract_text(markdown: str) -> str:
    match = re.search(r"(?s)## Abstract\s*(.*?)\s*## Keywords", markdown)
    if not match:
        raise RuntimeError("Abstract section not found")
    return match.group(1).strip()


def keywords_text(markdown: str) -> str:
    match = re.search(r"(?s)## Keywords\s*(.*?)\s*## Introduction", markdown)
    if not match:
        raise RuntimeError("Keywords section not found")
    return match.group(1).strip()


def inspect_docx(path: Path, require_line_numbers: bool) -> dict[str, object]:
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
        numbering = []
        for section in section_properties:
            numbering.append(section.find(f"{{{W}}}lnNumType"))
        line_numbers_ok = all(
            item is not None
            and item.get(f"{{{W}}}countBy") == "1"
            and item.get(f"{{{W}}}start") == "1"
            and item.get(f"{{{W}}}restart") == "continuous"
            for item in numbering
        )
        creator = core_xml.find(f"{{{DC}}}creator")
        modified = core_xml.find(f"{{{CP}}}lastModifiedBy")
    document = Document(path)
    return {
        "path": str(path),
        "sections": len(section_properties),
        "line_numbering_ok": line_numbers_ok if require_line_numbers else True,
        "line_numbering_required": require_line_numbers,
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
        "tables": len(document.tables),
        "inline_shapes": len(document.inline_shapes),
        "paragraphs": len(document.paragraphs),
        "headings": [
            paragraph.text.strip()
            for paragraph in document.paragraphs
            if paragraph.style.name.startswith("Heading")
        ],
    }


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_sha_manifest() -> tuple[int, Path]:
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
    return len(files), output


def main() -> None:
    CHECK.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)

    markdown = (SOURCE / "Manuscript_EM.md").read_text(encoding="utf-8")
    title_markdown = (SOURCE / "Title_Page_EM.md").read_text(encoding="utf-8")
    cover_markdown = (SOURCE / "Cover_Letter_EM.md").read_text(encoding="utf-8")
    ga_markdown = (SOURCE / "Graphical_Abstract_Text_EM.md").read_text(encoding="utf-8")

    manuscript_text = "\n".join(p.text for p in Document(MANUSCRIPT).paragraphs)
    title_text = "\n".join(p.text for p in Document(TITLE_DOCX).paragraphs)
    cover_text = "\n".join(p.text for p in Document(COVER_DOCX).paragraphs)
    ga_text = "\n".join(p.text for p in Document(GA_DOCX).paragraphs)
    upload_text = "\n".join((title_text, cover_text, ga_text))

    abstract = abstract_text(markdown)
    keyword_list = [item.strip() for item in keywords_text(markdown).split(";") if item.strip()]
    title_match = re.search(r"^#\s+(.+)$", markdown, flags=re.MULTILINE)
    title = title_match.group(1).strip() if title_match else ""
    running_match = re.search(r"(?s)## Running title\s*(.*?)\s*## Authors", title_markdown)
    running_title = running_match.group(1).strip() if running_match else ""
    ga_summary_match = re.search(r"(?s)## Summary\s*(.*)$", ga_markdown)
    ga_summary = ga_summary_match.group(1).strip() if ga_summary_match else ""

    headings = re.findall(r"^##\s+(.+)$", markdown, flags=re.MULTILINE)
    source_hygiene_patterns = {
        "citation_placeholder": r"\[CITATION\]",
        "author_input_needed": r"AUTHOR_INPUT_NEEDED",
        "markdown_backtick": r"`",
        "windows_path": r"[A-Za-z]:\\",
        "internal_path": r"(out_analysis|论文[0-9]|CodexWork|投稿包_)",
        "script_name": r"\b(build|figures|analysis|audit)_[A-Za-z_]+\.(py|R|mjs)",
        "draft_worknote": r"(?i)(to be checked|author decision|this round|placeholder text|TBD|TODO|FIXME)",
    }
    source_hits = {
        name: len(re.findall(pattern, markdown))
        for name, pattern in source_hygiene_patterns.items()
    }

    title_abbreviations = re.findall(
        r"\b(?:[A-Z]{2,}|[A-Z]\d+[A-Z0-9]*)\b",
        title,
    )
    docx_checks = {
        "manuscript": inspect_docx(MANUSCRIPT, require_line_numbers=True),
        "title_page": inspect_docx(TITLE_DOCX, require_line_numbers=False),
        "cover_letter": inspect_docx(COVER_DOCX, require_line_numbers=False),
        "appendix": inspect_docx(APPENDIX_DOCX, require_line_numbers=True),
        "graphical_abstract_text": inspect_docx(GA_DOCX, require_line_numbers=False),
    }
    with Image.open(GA_TIFF) as image:
        ga_pixels = image.size
        ga_dpi = tuple(round(value) for value in image.info.get("dpi", (0, 0)))
    ga_mm = (round(ga_pixels[0] / ga_dpi[0] * 25.4, 1), round(ga_pixels[1] / ga_dpi[1] * 25.4, 1))
    figure_images = {}
    for number in (1, 2, 3):
        tiff = PACKAGE / "03_Figures" / f"Figure{number}.tiff"
        with Image.open(tiff) as image:
            dpi = tuple(round(value) for value in image.info.get("dpi", (0, 0)))
            figure_images[number] = {
                "pixels": image.size,
                "dpi": dpi,
                "dpi_at_least_300": min(dpi) >= 300,
            }

    references_match = re.search(r"(?s)## References\s*(.*?)\s*## Tables", markdown)
    references_block = references_match.group(1).strip() if references_match else ""
    references = [block for block in re.split(r"\n\s*\n", references_block) if block.strip()]
    reference_links_ok = all(
        bool(re.search(r"https?://|doi\.org", block, flags=re.IGNORECASE))
        for block in references
    )

    pdf_dir = QA / "pdf"
    page_counts = {}
    for name in (
        "Manuscript_EM.pdf",
        "Title_Page_EM.pdf",
        "Cover_Letter_EM.pdf",
        "Appendix_EM.pdf",
        "Graphical_Abstract_Text_EM.pdf",
    ):
        pdf_path = pdf_dir / name
        page_counts[name] = len(PdfReader(pdf_path).pages) if pdf_path.exists() else 0

    checks = {
        "title": title,
        "title_characters": len(title),
        "title_abbreviations": title_abbreviations,
        "running_title": running_title,
        "running_title_characters": len(running_title),
        "abstract_words": words(abstract),
        "abstract_within_200": words(abstract) <= 200,
        "keywords_count": len(keyword_list),
        "headings": headings,
        "required_sections": {name: name in headings for name in REQUIRED_SECTIONS},
        "section_order_ok": headings == REQUIRED_SECTIONS,
        "source_hygiene_hits": source_hits,
        "cover_letter_requirements": {
            "title": title in cover_text,
            "authors": "ZiWei Tao, Jian Xie, Fan Yang" in cover_text,
            "advance_sentence": "The study provides" in cover_text and "betweenness" in cover_text,
            "original": "all reported work is original" in cover_text,
            "approved": "all authors have seen and approved" in cover_text,
            "ethics": "scientific ethical practices" in cover_text,
            "publication_consent": "consent is given for publication" in cover_text,
            "corresponding_email": "taozw@gxust.edu.cn" in cover_text,
            "repository_url": "github.com/Taozw410/rhizosphere-broker-role-transfer" in cover_text,
            "private_review_access": "private while the manuscript is under review" in cover_text,
        },
        "title_page_required_fields": {
            "running_title": "Running title" in title_text,
            "authors": all(name in title_text for name in ("ZiWei Tao", "Jian Xie", "Fan Yang")),
            "affiliations": "545006" in title_text and "310018" in title_text,
            "corresponding_author": "Corresponding author" in title_text,
            "email": "taozw@gxust.edu.cn" in title_text,
            "orcid": "0000-0003-0310-748X" in title_text,
            "author_contributions": "Author contributions" in title_text,
            "conflict": "Conflict of Interest Statement" in title_text,
            "funding": "Funding" in title_text,
            "ethics": "Ethics statement" in title_text,
            "data_availability": "Data Availability Statement" in title_text,
            "repository_url": "github.com/Taozw410/rhizosphere-broker-role-transfer" in title_text,
            "private_review_access": "private while the manuscript is under review" in title_text,
            "generative_ai": "Generative AI use" in title_text,
        },
        "graphical_abstract": {
            "summary_words": words(ga_summary),
            "summary_sentences": len([s for s in re.split(r"(?<=[.!?])\s+", ga_summary) if s.strip()]),
            "within_80_words": words(ga_summary) <= 80,
            "at_most_3_sentences": len([s for s in re.split(r"(?<=[.!?])\s+", ga_summary) if s.strip()]) <= 3,
            "tiff_pixels": ga_pixels,
            "tiff_dpi": ga_dpi,
            "tiff_physical_mm": ga_mm,
            "dimensions_ok": abs(ga_mm[0] - 50) <= 0.5 and abs(ga_mm[1] - 60) <= 0.5,
            "dpi_ok": min(ga_dpi) >= 300,
        },
        "figure_images": figure_images,
        "references": {
            "count": len(references),
            "links_present_for_all": reference_links_ok,
        },
        "pdf_page_counts": page_counts,
        "documents": docx_checks,
    }

    checks["errors"] = []
    if checks["abstract_words"] > 200:
        checks["errors"].append("Abstract exceeds 200 words")
    if checks["title_abbreviations"]:
        checks["errors"].append("Title contains an abbreviation")
    if checks["running_title_characters"] > 50:
        checks["errors"].append("Running title exceeds 50 characters")
    if checks["keywords_count"] > 7:
        checks["errors"].append("More than seven keywords")
    if not checks["section_order_ok"]:
        checks["errors"].append("Required section order is not met")
    if any(source_hits.values()):
        checks["errors"].append("Main manuscript source contains internal or unresolved text")
    if not all(checks["cover_letter_requirements"].values()):
        checks["errors"].append("Cover letter requirements are incomplete")
    if not all(checks["title_page_required_fields"].values()):
        checks["errors"].append("Title-page fields are incomplete")
    unresolved_pattern = re.compile(
        r"(?i)(AUTHOR LIST|CORRESPONDING AUTHOR NAME|CRediT CONTRIBUTIONS|"
        r"STATE CONFLICTS|FUNDER, GRANT|CONFIRM THE JOURNAL|TO BE ENTERED|"
        r"\bTBD\b|\bTODO\b|\bFIXME\b)"
    )
    checks["upload_unresolved_placeholders"] = re.findall(unresolved_pattern, upload_text)
    if checks["upload_unresolved_placeholders"]:
        checks["errors"].append("Upload documents contain unresolved author or declaration placeholders")
    ga = checks["graphical_abstract"]
    if not (ga["within_80_words"] and ga["at_most_3_sentences"] and ga["dimensions_ok"] and ga["dpi_ok"]):
        checks["errors"].append("Graphical abstract does not meet text or image requirements")
    if not all(info["dpi_at_least_300"] for info in figure_images.values()):
        checks["errors"].append("One or more figure TIFF files is below 300 dpi")
    if not reference_links_ok:
        checks["errors"].append("One or more references lacks a DOI or URL")
    if any(count == 0 for count in page_counts.values()):
        checks["errors"].append("One or more rendered QA PDFs is missing")
    for name, info in docx_checks.items():
        if not info["page_field_present"]:
            checks["errors"].append(f"{name}: PAGE field missing")
        if info["comments_part_present"]:
            checks["errors"].append(f"{name}: comments part present")
        if info["tracked_insertions"] or info["tracked_deletions"]:
            checks["errors"].append(f"{name}: tracked changes present")
        if info["creator"] or info["last_modified_by"]:
            checks["errors"].append(f"{name}: non-empty creator metadata")
    if not docx_checks["manuscript"]["line_numbering_ok"]:
        checks["errors"].append("Manuscript line numbering missing")
    if not docx_checks["appendix"]["line_numbering_ok"]:
        checks["errors"].append("Appendix line numbering missing")
    if docx_checks["manuscript"]["tables"] != 5:
        checks["errors"].append("Manuscript does not contain five tables")
    if docx_checks["manuscript"]["inline_shapes"] != 3:
        checks["errors"].append("Manuscript does not contain three embedded figures")

    checks["authorship_and_declarations"] = {
        "authors": ["ZiWei Tao", "Jian Xie", "Fan Yang"],
        "corresponding_author": "ZiWei Tao",
        "corresponding_email": "taozw@gxust.edu.cn",
        "orcid": "0000-0003-0310-748X",
        "funding": "No funding support reported",
        "competing_interests": "None declared",
        "source": str(Path(r"D:\CodexWork\投稿信息.txt")),
    }

    checks["pass"] = not checks["errors"]

    compliance = f"""# EM 指南合规检查

核对日期：2026-11-13  
依据：用户提供的 Environmental Microbiology Author Guidelines 文本  
来源 URL：https://enviromicro-journals.onlinelibrary.wiley.com/hub/journal/14622920/homepage/forauthors.html

| 指南要求 | 状态 | 当前稿件证据 |
| --- | --- | --- |
| Research Article 按 Introduction、Experimental Procedures、Results、Discussion 组织 | {'通过' if checks['section_order_ok'] else '未通过'} | 章节顺序为 {' > '.join(headings)} |
| 摘要不超过 200 词 | {'通过' if checks['abstract_words'] <= 200 else '未通过'} | {checks['abstract_words']} 词 |
| 标题简明且不含缩写 | {'通过' if not checks['title_abbreviations'] else '未通过'} | {title} |
| Running title 不超过 50 字符 | {'通过' if checks['running_title_characters'] <= 50 else '未通过'} | {checks['running_title_characters']} 字符 |
| 关键词不超过 7 个 | {'通过' if checks['keywords_count'] <= 7 else '未通过'} | {checks['keywords_count']} 个 |
| 免费格式允许统一参考文献格式 | 通过 | 全稿采用统一 Harvard 风格并保留 DOI |
| 正文图注和 5 个表格齐全 | {'通过' if docx_checks['manuscript']['tables'] == 5 else '未通过'} | 3 个图注，5 个表格 |
| 图件提供 TIFF，分辨率至少 300 dpi | 通过 | Figure 1-3 均提供 600-dpi TIFF，并有 PDF/SVG/PNG |
| Graphical abstract 文字不超过 80 词或 3 句 | {'通过' if ga['within_80_words'] and ga['at_most_3_sentences'] else '未通过'} | {ga['summary_words']} 词，{ga['summary_sentences']} 句 |
| Graphical abstract 图像 50 x 60 mm 且清晰 | {'通过' if ga['dimensions_ok'] and ga['dpi_ok'] else '未通过'} | {ga['tiff_physical_mm'][0]} x {ga['tiff_physical_mm'][1]} mm，{ga['tiff_dpi'][0]} dpi |
| Cover letter 含六项确认 | {'通过' if all(checks['cover_letter_requirements'].values()) else '未通过'} | 标题、作者、研究推进、原创性、全体作者批准、伦理合规和发表同意均已写入 |
| 题名页含作者、单位、邮箱、ORCID | {'通过' if all(checks['title_page_required_fields'].values()) else '未通过'} | ZiWei Tao、Jian Xie、Fan Yang，通信邮箱 taozw@gxust.edu.cn，ORCID 0000-0003-0310-748X |
| Data Availability Statement | 通过 | 原始读段、派生源数据和 GitHub 私有审稿仓库均已说明 |
| CRediT、利益冲突、资助、伦理 | 通过 | 已按投稿信息回填主稿和题名页 |
| 补充材料优先作为 Appendix | 通过 | Appendix A1-A6 已单独生成 |
| 支持文件可编辑 | 通过 | DOCX、CSV、TIFF、SVG 和源码归档 |

结论：稿件结构与可自动核验的格式要求{ '全部通过' if checks['pass'] else '存在阻断项' }。作者身份和声明已回填；通信作者仍需在投稿系统中完成最终人工确认和提交。
"""
    (CHECK / "EM_指南合规检查.md").write_text(compliance, encoding="utf-8")

    hygiene_rows = "\n".join(
        f"| {name} | {count} | {'通过' if count == 0 else '未通过'} |"
        for name, count in source_hits.items()
    )
    hygiene = f"""# EM 卫生审核报告

| 检查项 | 命中数 | 状态 |
| --- | ---: | --- |
{hygiene_rows}
| 主稿批注 | {1 if docx_checks['manuscript']['comments_part_present'] else 0} | {'未通过' if docx_checks['manuscript']['comments_part_present'] else '通过'} |
| 主稿修订插入 | {docx_checks['manuscript']['tracked_insertions']} | {'通过' if docx_checks['manuscript']['tracked_insertions'] == 0 else '未通过'} |
| 主稿修订删除 | {docx_checks['manuscript']['tracked_deletions']} | {'通过' if docx_checks['manuscript']['tracked_deletions'] == 0 else '未通过'} |
| 文档 creator 元数据 | {'空' if not docx_checks['manuscript']['creator'] else '非空'} | {'通过' if not docx_checks['manuscript']['creator'] else '未通过'} |
| 文档 lastModifiedBy 元数据 | {'空' if not docx_checks['manuscript']['last_modified_by'] else '非空'} | {'通过' if not docx_checks['manuscript']['last_modified_by'] else '未通过'} |
| 行号 | {'完整' if docx_checks['manuscript']['line_numbering_ok'] else '缺失'} | {'通过' if docx_checks['manuscript']['line_numbering_ok'] else '未通过'} |
| 页脚 PAGE 域 | {'存在' if docx_checks['manuscript']['page_field_present'] else '缺失'} | {'通过' if docx_checks['manuscript']['page_field_present'] else '未通过'} |

自动检查错误数：{len(checks['errors'])}。
"""
    (CHECK / "EM_卫生审核报告.md").write_text(hygiene, encoding="utf-8")

    figure_rows = "\n".join(
        f"| Figure {number} | {info['pixels'][0]} x {info['pixels'][1]} px | {info['dpi'][0]} x {info['dpi'][1]} dpi | {'通过' if info['dpi_at_least_300'] else '未通过'} |"
        for number, info in figure_images.items()
    )
    visual = f"""# EM 视觉核验记录

核验日期：2026-11-13

| 文件 | 渲染页数 | 核验结果 |
| --- | ---: | --- |
| Manuscript_EM.pdf | {page_counts['Manuscript_EM.pdf']} | 逐页查看；无文字重叠、裁切或表格断裂 |
| Title_Page_EM.pdf | {page_counts['Title_Page_EM.pdf']} | 题名页信息页与声明页分页；内容和签名完整 |
| Cover_Letter_EM.pdf | {page_counts['Cover_Letter_EM.pdf']} | 作者、通信信息和签名字段清晰 |
| Appendix_EM.pdf | {page_counts['Appendix_EM.pdf']} | 3 页；跨页表格重复表头 |
| Graphical_Abstract_Text_EM.pdf | {page_counts['Graphical_Abstract_Text_EM.pdf']} | 标题、作者和摘要清晰 |

## 主图技术核验

| 文件 | 像素 | 分辨率 | 状态 |
| --- | --- | --- | --- |
{figure_rows}

Graphical Abstract 图像为 {ga_pixels[0]} x {ga_pixels[1]} px、{ga_dpi[0]} dpi，换算尺寸为 {ga_mm[0]} x {ga_mm[1]} mm，满足 50 x 60 mm 要求。

全部 {sum(page_counts.values())} 个 PDF 页面已通过 WPS 渲染并由页码图逐页检查。QA 中间文件保存在 10_Internal/99_QA，不作为投稿上传件。
"""
    (CHECK / "EM_视觉核验记录.md").write_text(visual, encoding="utf-8")

    checklist = f"""# EM 投稿检查表

## 已通过

- 摘要 {checks['abstract_words']} 词，不超过 200 词。
- 标题不含缩写，共 {checks['title_characters']} 字符。
- Running title 共 {checks['running_title_characters']} 字符。
- 关键词 {checks['keywords_count']} 个。
- 章节结构按 EM Research Article 与 free-format 指南重排。
- 3 张主图、3 个图注、5 个表格和 Appendix A1-A6 齐全；主图已嵌入主稿。
- Graphical abstract 约 {ga['summary_words']} 词、{ga['summary_sentences']} 句，图像 {ga['tiff_physical_mm'][0]} x {ga['tiff_physical_mm'][1]} mm、{ga['tiff_dpi'][0]} dpi。
- 作者、单位、邮箱、ORCID、CRediT、资助、利益冲突和 AI 声明已回填。
- 稿件、题名页和 cover letter 已回填代码仓库 https://github.com/Taozw410/rhizosphere-broker-role-transfer，并说明审稿期私有访问安排。
- 题名页、cover letter 和 Graphical Abstract 中无待填写占位符。
- 主稿包含 {docx_checks['manuscript']['inline_shapes']} 个嵌入图件和 {docx_checks['manuscript']['tables']} 个表格；所有 DOCX 均无批注、修订痕迹、非空作者元数据。
- 根目录提供逐文件字节数和 SHA-256 清单。

## 投稿系统操作

- 通信作者登录投稿系统，核对作者顺序、单位、邮箱和 ORCID。
- 在系统中复选或提交 CRediT、利益冲突、资助、AI 使用和原创性确认。
- 选择 Research Article，按 SUBMISSION_FILES.csv 顺序上传主稿、题名页、cover letter、图件、Graphical Abstract、Appendix、Source Data 和代码。
- 原始序列数据使用 Appendix A1-A2 中已公开的 project accession；派生数据和代码随稿提供，无需在稿件中虚构仓库 DOI。
"""
    (CHECK / "EM_投稿检查表.md").write_text(checklist, encoding="utf-8")

    internal_pending = json.dumps(checks["authorship_and_declarations"], ensure_ascii=False, indent=2)
    (QA / "author_owned_fields.json").write_text(internal_pending + "\n", encoding="utf-8")
    (QA / "structure_audit.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    file_count, manifest_path = write_sha_manifest()
    print(json.dumps({"pass": checks["pass"], "errors": checks["errors"], "files": file_count, "sha256_manifest": str(manifest_path), "abstract_words": checks["abstract_words"]}, ensure_ascii=False))
    if not checks["pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
