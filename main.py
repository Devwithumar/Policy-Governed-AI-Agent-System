"""Entry point for the Second Brain Automation System.

This script scans the inbox, summarizes each text file with CrewAI,
stores the generated markdown note, and archives the original file.
"""

from __future__ import annotations

import os
import logging
from pathlib import Path
from typing import Dict, List

import appdirs

# CrewAI initializes local storage paths at import time. Redirect them into
# the project folder so the app can run cleanly in restricted environments.
PROJECT_ROOT = Path(__file__).resolve().parent
CREWAI_LOCAL_DIR = PROJECT_ROOT / ".crewai_localappdata"
CREWAI_LOCAL_DIR.mkdir(parents=True, exist_ok=True)
os.environ["LOCALAPPDATA"] = str(CREWAI_LOCAL_DIR)
os.environ["APPDATA"] = str(CREWAI_LOCAL_DIR)
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")

_original_user_data_dir = appdirs.user_data_dir


def _workspace_user_data_dir(
    appname: str | None = None,
    appauthor: str | None = None,
    version: str | None = None,
    roaming: bool = False,
) -> str:
    """Keep CrewAI runtime data inside the project workspace."""
    path = CREWAI_LOCAL_DIR
    if appauthor:
        path = path / appauthor
    if appname:
        path = path / appname
    if version:
        path = path / version
    return str(path)


appdirs.user_data_dir = _workspace_user_data_dir

from crewai import Crew, Process

from agents.note_summarizer import create_note_summarizer_agent
from config.settings import settings
from tasks.inbox_processing import create_inbox_processing_task
from tools.file_manager import (
    archive_file,
    collect_inbox_files,
    ensure_data_directories,
    read_text_file,
    write_markdown_note,
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


def build_processing_crew() -> Crew:
    """Create the minimal crew used to summarize one inbox file at a time."""
    summarizer_agent = create_note_summarizer_agent()
    processing_task = create_inbox_processing_task(summarizer_agent)

    return Crew(
        agents=[summarizer_agent],
        tasks=[processing_task],
        process=Process.sequential,
        verbose=settings.crewai_verbose,
    )


def process_inbox() -> List[Dict[str, str]]:
    """Process every supported file found in the inbox."""
    ensure_data_directories()
    inbox_files = collect_inbox_files(settings.inbox_dir)

    if not inbox_files:
        logger.info("No files found in inbox: %s", settings.inbox_dir)
        return []

    logger.info("Found %s file(s) to process.", len(inbox_files))

    results: List[Dict[str, str]] = []

    for file_path in inbox_files:
        try:
            logger.info("Processing file: %s", file_path.name)
            file_content = read_text_file(file_path)

            crew = build_processing_crew()
            output = crew.kickoff(
                inputs={
                    "file_name": file_path.name,
                    "file_content": file_content,
                }
            )

            markdown_note = getattr(output, "raw", str(output)).strip()
            note_path = write_markdown_note(
                notes_dir=settings.notes_dir,
                source_file=file_path,
                markdown_content=markdown_note,
            )
            archived_path = archive_file(file_path, settings.archive_dir)

            results.append(
                {
                    "source_file": str(file_path),
                    "note_file": str(note_path),
                    "archived_file": str(archived_path),
                }
            )

            logger.info("Created note: %s", note_path.name)
            logger.info("Archived original: %s", archived_path.name)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Failed to process '%s': %s", file_path.name, exc)

    return results


def main() -> None:
    """Run the inbox-to-note automation flow."""
    processed_files = process_inbox()

    if not processed_files:
        print("No files were successfully processed.")
        return

    print(f"Processed {len(processed_files)} file(s):")
    for item in processed_files:
        print(f"- Note: {item['note_file']}")
        print(f"  Archived: {item['archived_file']}")


if __name__ == "__main__":
    main()
