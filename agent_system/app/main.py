"""FastAPI entry point for the policy-governed AI agent system."""

from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="Policy-Governed AI Agent System",
    version="0.1.0",
    description="Sandboxed financial workflow simulator with structured AI decisions.",
)
app.include_router(router)
