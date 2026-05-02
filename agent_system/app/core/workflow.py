"""Shared request workflow used by both the FastAPI app and the CLI."""

from __future__ import annotations

from uuid import uuid4

from app.core.audit import AuditLogger
from app.core.llm import GrokLLMClient
from app.core.policy import PolicyEngine
from app.core.schemas import AskRequest, AskResponse

llm_client = GrokLLMClient()
policy_engine = PolicyEngine()
audit_logger = AuditLogger()


def process_request(request: AskRequest) -> AskResponse:
    """Run the complete Day 1 regulated request flow."""
    request_id = uuid4()
    ai_decision = llm_client.generate_structured_decision(request.query)
    reviewed_decision, policy_result = policy_engine.evaluate(request.role, ai_decision)
    audit_id = audit_logger.record(request_id, request, reviewed_decision, policy_result)

    return AskResponse(
        request_id=request_id,
        ai_decision=reviewed_decision,
        policy_decision=policy_result.status,
        message=policy_result.reason,
        audit_id=audit_id,
    )
