"""CrewAI agent definitions for note summarization."""

from __future__ import annotations

from crewai import Agent, LLM

from config.settings import settings


def create_note_summarizer_agent() -> Agent:
    """Return the single agent used to turn inbox text into clean notes."""
    llm_kwargs = {
        "model": settings.model_name,
        "provider": settings.llm_provider,
        "temperature": settings.llm_temperature,
    }

    if settings.llm_api_key:
        llm_kwargs["api_key"] = settings.llm_api_key

    if settings.llm_base_url:
        llm_kwargs["base_url"] = settings.llm_base_url

    llm = LLM(**llm_kwargs)

    return Agent(
        role="Second Brain Summarizer",
        goal="Turn raw inbox text into a concise, well-structured markdown note.",
        backstory=(
            "You are a careful knowledge-management assistant. "
            "You read unstructured text and convert it into clear notes "
            "that are easy to review later."
        ),
        llm=llm,
        allow_delegation=False,
        verbose=settings.crewai_verbose,
    )
