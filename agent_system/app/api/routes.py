"""API route definitions."""

from __future__ import annotations

from fastapi import APIRouter

from app.core.schemas import AskRequest, AskResponse, HealthResponse
from app.core.workflow import process_request

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Return a simple service health signal."""
    return HealthResponse(
        status="ok",
        service="policy-governed-ai-agent-system",
    )


@router.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    """Process a regulated user request through the shared workflow."""
    return process_request(request)
