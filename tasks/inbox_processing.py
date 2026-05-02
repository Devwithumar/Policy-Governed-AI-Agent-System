"""CrewAI task definitions for inbox processing."""

from __future__ import annotations

from crewai import Agent, Task


def create_inbox_processing_task(agent: Agent) -> Task:
    """Build the single task that converts one file into one markdown note."""
    return Task(
        description=(
            "You are processing one file from a Second Brain inbox.\n\n"
            "Source file: {file_name}\n\n"
            "File content:\n{file_content}\n\n"
            "Create a clean markdown note using this exact structure:\n"
            "# <short title>\n\n"
            "## Source\n"
            "- File: {file_name}\n\n"
            "## Summary\n"
            "<2-4 sentence summary>\n\n"
            "## Key Points\n"
            "- <point 1>\n"
            "- <point 2>\n"
            "- <point 3 if needed>\n\n"
            "## Action Items\n"
            "- <action item or 'None'>\n\n"
            "## Tags\n"
            "- inbox\n"
            "- second-brain\n\n"
            "Keep the note faithful to the source text. "
            "Do not invent facts that are not present in the file."
        ),
        expected_output=(
            "A polished markdown note with a title, source section, summary, "
            "key points, action items, and tags."
        ),
        agent=agent,
    )
