#!/usr/bin/env python
"""Structural and content audit for the generic manuscript package."""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

from docx import Document
from lxml import etree


ROOT = Path(r"D:\CodexWork\mic-re")
PACKAGE = ROOT / "论文6-broker预测" / "投稿包_通用基础_20261113"
MANUSCRIPT = PACKAGE / "01_Manuscript" / "Manuscript_Anonymous_Generic.docx"
TITLE = PACKAGE / "02_Title_Page" / "Title_Page_Template.docx"
SOURCE_MD = PACKAGE / "04_Source" / "manuscript_generic_submission.md"
OUT = (
    ROOT
    / "论文6-broker预测"
    / "稿件"
    / "_qa_generic_submission_20261113"
    / "structure_audit.json"
)

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
CP = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DC = "http://purl.org/dc/elements/1.1/"


def abstract_words(markdown: str) -> int:
    match = re.search(r"(?s)## Abstract\s*(.*?)\s*## Keywords", markdown)
    if not match:
        return -1
    return len(re.findall(r"\b[\w-]+\b", match.group(1)))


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
        line_numbering = [
            section.find(f"{{{W}}}lnNumType")
            for section in section_properties
        ]
        line_numbering_ok = all(
            item is not None
            and item.get(f"{{{W}}}countBy") == "1"
            and item.get(f"{{{W}}}start") == "1"
            and item.get(f"{{{W}}}restart") == "continuous"
            for item in line_numbering
        )
        creator = core_xml.find(f"{{{DC}}}creator")
        modified = core_xml.find(f"{{{CP}}}lastModifiedBy")
        return {
            "path": str(path),
            "sections": len(section_properties),
            "line_numbering_ok": line_numbering_ok,
            "page_field_present": b"PAGE" in footer_xml,
            "comments_part_present": any(
                name.startswith("word/comments") for name in names
            ),
            "tracked_insertions": sum(
                1
                for element in document_xml.iter()
                if element.tag == f"{{{W}}}ins"
            ),
            "tracked_deletions": sum(
                1
                for element in document_xml.iter()
                if element.tag == f"{{{W}}}del"
            ),
            "creator": "" if creator is None else (creator.text or ""),
            "last_modified_by": "" if modified is None else (modified.text or ""),
            "document_tables": len(Document(path).tables),
            "document_paragraphs": len(Document(path).paragraphs),
        }


def main() -> None:
    markdown = SOURCE_MD.read_text(encoding="utf-8")
    manuscript = inspect_docx(MANUSCRIPT, require_line_numbers=True)
    title_page = inspect_docx(TITLE, require_line_numbers=False)
    text = "\n".join(paragraph.text for paragraph in Document(MANUSCRIPT).paragraphs)

    checks = {
        "abstract_word_count": abstract_words(markdown),
        "citation_placeholders": len(re.findall(r"\[CITATION\]", markdown)),
        "author_input_tokens": len(re.findall(r"AUTHOR_INPUT_NEEDED", markdown)),
        "backticks": markdown.count("`"),
        "internal_paths": len(
            re.findall(r"(out_analysis|[A-Z]:\\CodexWork|论文[0-9])", markdown)
        ),
        "required_declarations": {
            name: name in text
            for name in (
                "Ethics statement",
                "Author contributions",
                "Competing interests",
                "Funding",
                "Data and code availability",
            )
        },
        "manuscript": manuscript,
        "title_page": title_page,
    }
    checks["pass"] = (
        150 <= checks["abstract_word_count"] <= 300
        and checks["citation_placeholders"] == 0
        and checks["author_input_tokens"] == 0
        and checks["backticks"] == 0
        and checks["internal_paths"] == 0
        and all(checks["required_declarations"].values())
        and manuscript["line_numbering_ok"]
        and manuscript["page_field_present"]
        and not manuscript["comments_part_present"]
        and manuscript["tracked_insertions"] == 0
        and manuscript["tracked_deletions"] == 0
        and manuscript["creator"] == ""
        and manuscript["last_modified_by"] == ""
        and title_page["creator"] == ""
        and title_page["last_modified_by"] == ""
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(checks, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(checks, ensure_ascii=False, indent=2))
    if not checks["pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
