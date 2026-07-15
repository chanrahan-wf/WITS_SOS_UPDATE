from datetime import date
from pathlib import Path

from src.config import Settings
from src.docs_parser import ExtractedSection

PROMPT_TEMPLATE_PATH = Path("prompts/suggest-topics.md")


def write_library(
    sections: list[ExtractedSection],
    settings: Settings,
    skipped: list[str],
) -> tuple[Path, Path]:
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    library_path = settings.output_dir / "wits-update-library.md"
    prompt_path = settings.output_dir / "topic-prompt.md"

    lines = [
        "# WITS Update Library",
        f"> Compiled from {len(sections)} SOS Brief documents. "
        f"Last updated: {date.today().isoformat()}",
        "",
    ]

    if skipped:
        lines.extend(
            [
                f"> Skipped {len(skipped)} document(s) with missing or empty "
                f"'{settings.section_heading}' section.",
                "",
            ]
        )

    for section in sections:
        brief = section.brief
        lines.extend(
            [
                "---",
                "",
                f"## {brief.name}",
                f"[Source]({brief.web_view_link})",
                "",
                section.content,
                "",
            ]
        )

    library_path.write_text("\n".join(lines), encoding="utf-8")

    prompt_template = PROMPT_TEMPLATE_PATH.read_text(encoding="utf-8")
    generated_prompt = (
        f"{prompt_template}\n\n"
        f"---\n\n"
        f"Library file: `{library_path}`\n"
        f"Documents compiled: {len(sections)}\n"
        f"Documents skipped: {len(skipped)}\n"
    )
    prompt_path.write_text(generated_prompt, encoding="utf-8")

    return library_path, prompt_path
