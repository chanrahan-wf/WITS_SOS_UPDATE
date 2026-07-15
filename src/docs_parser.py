import re
from dataclasses import dataclass

from src.drive_client import BriefDocument

HEADING_LEVELS = {
    "HEADING_1": 1,
    "HEADING_2": 2,
    "HEADING_3": 3,
    "HEADING_4": 4,
    "HEADING_5": 5,
    "HEADING_6": 6,
}


@dataclass(frozen=True)
class DocumentBlock:
    style: str
    text: str
    heading_level: int | None


@dataclass(frozen=True)
class ExtractedSection:
    brief: BriefDocument
    content: str


def _paragraph_text(paragraph: dict) -> str:
    parts: list[str] = []
    for element in paragraph.get("elements", []):
        text_run = element.get("textRun")
        if text_run:
            parts.append(text_run.get("content", ""))
    return "".join(parts).strip()


def _heading_level(paragraph: dict) -> int | None:
    style = paragraph.get("paragraphStyle", {}).get("namedStyleType", "NORMAL_TEXT")
    return HEADING_LEVELS.get(style)


def _iter_blocks(document: dict) -> list[DocumentBlock]:
    blocks: list[DocumentBlock] = []
    for element in document.get("body", {}).get("content", []):
        paragraph = element.get("paragraph")
        if not paragraph:
            continue
        text = _paragraph_text(paragraph)
        if not text:
            continue
        style = paragraph.get("paragraphStyle", {}).get(
            "namedStyleType", "NORMAL_TEXT"
        )
        blocks.append(
            DocumentBlock(
                style=style,
                text=text,
                heading_level=_heading_level(paragraph),
            )
        )
    return blocks


def _normalize_heading(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip()).lower()


def extract_section(
    brief: BriefDocument, document: dict, section_heading: str
) -> ExtractedSection | None:
    blocks = _iter_blocks(document)
    target = _normalize_heading(section_heading)

    start_index = None
    start_level = None
    for i, block in enumerate(blocks):
        if _normalize_heading(block.text) == target:
            start_index = i
            start_level = block.heading_level
            break

    if start_index is None:
        return None

    content_lines: list[str] = []
    for block in blocks[start_index + 1 :]:
        if block.heading_level is not None:
            if start_level is None or block.heading_level <= start_level:
                break
        content_lines.append(block.text)

    content = "\n\n".join(line for line in content_lines if line).strip()
    if not content:
        return None

    return ExtractedSection(brief=brief, content=content)
