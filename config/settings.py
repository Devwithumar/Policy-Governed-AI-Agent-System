"""Application settings and path configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


def get_first_env(*names: str, default: str = "") -> str:
    """Return the first non-empty environment variable value."""
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return default


@dataclass(frozen=True)
class Settings:
    """Central settings object for the application."""

    base_dir: Path = Path(__file__).resolve().parent.parent
    second_brain_dir: Path = base_dir / "data" / "SecondBrain"
    inbox_dir: Path = second_brain_dir / "Inbox"
    notes_dir: Path = second_brain_dir / "Notes"
    projects_dir: Path = second_brain_dir / "Projects"
    summaries_dir: Path = second_brain_dir / "Summaries"
    archive_dir: Path = second_brain_dir / "Archive"
    llm_provider: str = get_first_env("LLM_PROVIDER", default="openai")
    model_name: str = get_first_env(
        "LLM_MODEL",
        "OPENAI_MODEL_NAME",
        default="llama-3.3-70b-versatile",
    )
    llm_api_key: str = get_first_env(
        "LLM_API_KEY",
        "GROQ_API_KEY",
        "CEREBRAS_API_KEY",
        "OPENROUTER_API_KEY",
        "GEMINI_API_KEY",
        "OPENAI_API_KEY",
    )
    llm_base_url: str = get_first_env("LLM_BASE_URL")
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.2"))
    crewai_verbose: bool = os.getenv("CREWAI_VERBOSE", "false").lower() == "true"

    @property
    def required_directories(self) -> list[Path]:
        """Return every directory that should exist before processing."""
        return [
            self.second_brain_dir,
            self.inbox_dir,
            self.notes_dir,
            self.projects_dir,
            self.summaries_dir,
            self.archive_dir,
        ]


settings = Settings()
