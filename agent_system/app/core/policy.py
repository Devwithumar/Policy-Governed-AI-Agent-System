"""Policy rules that govern whether an AI-produced request may proceed."""

from __future__ import annotations

from app.core.schemas import AIDecision, PolicyResult, Role


class PolicyEngine:
    """Small rule engine for the Day 1 prototype."""

    def evaluate(self, role: Role, ai_decision: AIDecision) -> tuple[AIDecision, PolicyResult]:
        """Approve, deny, or modify a request before any execution step."""
        reviewed_decision = ai_decision.model_copy(deep=True)

        if reviewed_decision.action == "withdraw":
            return reviewed_decision, PolicyResult(
                status="denied",
                reason="Withdraw actions are not supported in this simulation environment.",
            )

        if role == "viewer" and reviewed_decision.intent != "analyze":
            return reviewed_decision, PolicyResult(
                status="denied",
                reason="Viewer access is limited to analysis-only requests.",
            )

        if reviewed_decision.risk_level == "high" and role != "admin":
            return reviewed_decision, PolicyResult(
                status="denied",
                reason="High-risk requests require admin approval in this simulator.",
            )

        if reviewed_decision.intent == "simulate" and not reviewed_decision.action.startswith("simulate_"):
            reviewed_decision.action = f"simulate_{reviewed_decision.action}"
            return reviewed_decision, PolicyResult(
                status="modified",
                reason="Action rewritten to a sandbox-only simulation command.",
            )

        return reviewed_decision, PolicyResult(
            status="approved",
            reason="Request approved for regulated sandbox processing.",
        )
