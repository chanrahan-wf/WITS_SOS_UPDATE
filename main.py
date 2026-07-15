#!/usr/bin/env python3
"""Compile WITS Update sections from SOS Brief Google Docs."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.auth import get_credentials
from src.compiler import write_library
from src.config import Settings
from src.docs_parser import extract_section
from src.drive_client import DriveClient


def cmd_list(settings: Settings) -> int:
    creds = get_credentials(settings.google_client_secret, settings.google_token_path)
    client = DriveClient(creds, settings)
    matched, filtered_out = client.search_briefs()

    print(f"Found {len(matched)} matching SOS Brief document(s):\n")
    for brief in matched:
        print(f"  Wk{brief.week_number:02d} | {brief.name}")
        print(f"    {brief.web_view_link}\n")

    if filtered_out:
        print(f"Filtered out {len(filtered_out)} document(s) (name pattern mismatch):")
        for name in sorted(filtered_out):
            print(f"  - {name}")

    return 0


def cmd_compile(settings: Settings) -> int:
    creds = get_credentials(settings.google_client_secret, settings.google_token_path)
    client = DriveClient(creds, settings)
    matched, filtered_out = client.search_briefs()

    if not matched:
        print("No matching SOS Brief documents found.")
        if filtered_out:
            print(f"{len(filtered_out)} document(s) were filtered out by filename pattern.")
        return 1

    print(f"Fetching {len(matched)} document(s)...")
    documents = client.fetch_documents(matched)

    sections = []
    skipped: list[str] = []
    for brief, document in documents:
        section = extract_section(brief, document, settings.section_heading)
        if section:
            sections.append(section)
            print(f"  Extracted: {brief.name}")
        else:
            skipped.append(brief.name)
            print(f"  Skipped (no section): {brief.name}")

    library_path, prompt_path = write_library(sections, settings, skipped)
    print(f"\nWrote library: {library_path}")
    print(f"Wrote prompt:  {prompt_path}")
    print(f"Compiled {len(sections)} section(s), skipped {len(skipped)}.")
    return 0


def cmd_suggest() -> int:
    prompt_path = Path("prompts/suggest-topics.md")
    library_path = Path("output/wits-update-library.md")

    print("WITS Update topic suggestions — Cursor workflow\n")
    print("1. Refresh the library:")
    print("   python main.py compile\n")
    print("2. In Cursor chat, attach the compiled library:")
    print(f"   @{library_path}\n")
    print("3. Paste the prompt from:")
    print(f"   {prompt_path}\n")
    print("4. Ask for topic ideas, gaps, or follow-up angles.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile WITS Update sections from SOS Brief Google Docs."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List matching SOS Brief documents")
    subparsers.add_parser("compile", help="Extract sections and build the library")
    subparsers.add_parser("suggest", help="Show Cursor topic suggestion workflow")

    args = parser.parse_args()
    settings = Settings.from_env()

    if args.command == "list":
        return cmd_list(settings)
    if args.command == "compile":
        return cmd_compile(settings)
    if args.command == "suggest":
        return cmd_suggest()

    return 1


if __name__ == "__main__":
    sys.exit(main())
