"""Structured decision generation for user requests.

Day 1 uses a deterministic mock in place of a live Grok call so the
rest of the regulated workflow can be built and tested first.
"""

from __future__ import annotations

import logging
import os
import re

from app.core.schemas import AIDecision

logger = logging.getLogger(__name__)


class GrokLLMClient:
    """Placeholder wrapper for Grok-backed structured decisions."""

    def __init__(self) -> None:
        self.api_key = os.getenv("GROK_API_KEY")
        self.model = os.getenv("GROK_MODEL", "grok-3-mini")

    def generate_structured_decision(self, query: str) -> AIDecision:
        """Return a deterministic mock decision until live LLM calls ship."""
        if self.api_key:
            logger.info(
                "GROK_API_KEY detected, but live Grok integration is deferred until Day 2."
            )
        return self._build_mock_decision(query)

    def _build_mock_decision(self, query: str) -> AIDecision:
        normalized_query = query.strip().lower()
        parameters: dict[str, object] = {}

        percent_match = re.search(r"(\d+(?:\.\d+)?)\s*%", normalized_query)
        if percent_match:
            parameters["allocation_change_pct"] = float(percent_match.group(1))

        if "withdraw" in normalized_query:
            return AIDecision(
                intent="simulate",
                action="withdraw",
                parameters=parameters,
                risk_level="high",
                confidence=0.93,
            )

        if any(keyword in normalized_query for keyword in ("realloc", "rebalance", "shift allocation")):
            return AIDecision(
                intent="simulate",
                action="reallocate_portfolio",
                parameters=parameters,
                risk_level="medium",
                confidence=0.9,
            )

        if any(keyword in normalized_query for keyword in ("analyze", "analysis", "review", "explain")):
            return AIDecision(
                intent="analyze",
                action="analyze_portfolio",
                parameters=parameters,
                risk_level="low",
                confidence=0.95,
            )

        return AIDecision(
            intent="query",
            action="answer_question",
            parameters=parameters,
            risk_level="low",
            confidence=0.8,
        )
