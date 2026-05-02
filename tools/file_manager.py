"""Filesystem helpers for the Second Brain Automation System."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil
import re
from typing import Iterable, List

from config.settings import settings


TEXT_ENCODINGS: Iterable[str] = ("utf-8", "utf-8-sig", "cp1252")
SUPPORTED_EXTENSIONS = {
    ".txt",
    ".md",
    ".markdown",
    ".log",
    ".csv",
}


def ensure_data_directories() -> None:
    """Create the data folders used by the automation if they do not exist."""
    for directory in settings.required_directories:
        directory.mkdir(parents=True, exist_ok=True)


def collect_inbox_files(inbox_dir: Path) -> List[Path]:
    """Return supported files from the inbox directory."""
    files = [
        path
        for path in sorted(inbox_dir.iterdir())
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    ]
    return files


def read_text_file(file_path: Path) -> str:
    """Read a text file using a small set of safe encoding fallbacks."""
    for encoding in TEXT_ENCODINGS:
        try:
            return file_path.read_text(encoding=encoding).strip()
        except UnicodeDecodeError:
            continue

    raise ValueError(
        f"Could not decode file '{file_path.name}'. "
        "Only supported text files should be placed in the Inbox folder."
    )


def write_markdown_note(notes_dir: Path, source_file: Path, markdown_content: str) -> Path:
    """Write the generated note to the Notes directory."""
    note_path = build_unique_note_path(notes_dir, source_file)
    note_path.write_text(markdown_content + "\n", encoding="utf-8")
    return note_path


def archive_file(source_file: Path, archive_dir: Path) -> Path:
    """Move the original source file into the Archive directory."""
    archive_path = archive_dir / build_archive_filename(source_file)
    shutil.move(str(source_file), str(archive_path))
    return archive_path


def build_note_filename(source_file: Path) -> str:
    """Create a safe markdown filename based on the source file name."""
    safe_stem = slugify(source_file.stem)
    return f"{safe_stem}.md"


def build_unique_note_path(notes_dir: Path, source_file: Path) -> Path:
    """Return a non-conflicting markdown output path."""
    candidate = notes_dir / build_note_filename(source_file)

    if not candidate.exists():
        return candidate

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_stem = slugify(source_file.stem)
    return notes_dir / f"{safe_stem}_{timestamp}.md"


def build_archive_filename(source_file: Path) -> str:
    """Create an archive filename that preserves the original extension."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_stem = slugify(source_file.stem)
    return f"{safe_stem}_{timestamp}{source_file.suffix.lower()}"


def slugify(value: str) -> str:
    """Convert a string into a simple filesystem-safe slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower())
    cleaned = cleaned.strip("-")
    return cleaned or "note"
