"""Pydantic schemas used across the API, CLI, and internal workflow."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

Role = Literal["viewer", "advisor", "admin"]
Intent = Literal["query", "simulate", "analyze"]
RiskLevel = Literal["low", "medium", "high"]
PolicyStatus = Literal["approved", "denied", "modified"]


class AskRequest(BaseModel):
    """Inbound request submitted by an authenticated user."""

    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(min_length=1)
    role: Role
    query: str = Field(min_length=1)


class AIDecision(BaseModel):
    """Structured AI output used by the policy engine."""

    model_config = ConfigDict(extra="forbid")

    intent: Intent
    action: str = Field(min_length=1)
    parameters: dict[str, Any] = Field(default_factory=dict)
    risk_level: RiskLevel
    confidence: float = Field(ge=0.0, le=1.0)


class PolicyResult(BaseModel):
    """Outcome returned by the policy engine."""

    model_config = ConfigDict(extra="forbid")

    status: PolicyStatus
    reason: str = Field(min_length=1)


class AskResponse(BaseModel):
    """API and CLI response for a processed request."""

    model_config = ConfigDict(extra="forbid")

    request_id: UUID
    ai_decision: AIDecision
    policy_decision: PolicyStatus
    message: str
    audit_id: str


class HealthResponse(BaseModel):
    """Simple health check response."""

    model_config = ConfigDict(extra="forbid")

    status: str
    service: str


class AuditRecord(BaseModel):
    """Persistent audit entry stored in JSON for the MVP."""

    model_config = ConfigDict(extra="forbid")

    audit_id: str
    request_id: UUID
    timestamp: datetime
    input: AskRequest
    ai_decision: AIDecision
    policy: PolicyResult
