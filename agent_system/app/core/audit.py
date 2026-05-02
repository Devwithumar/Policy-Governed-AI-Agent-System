"""Audit logging for every request processed by the system."""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID, uuid4

from app.core.schemas import AIDecision, AskRequest, AuditRecord, PolicyResult

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOGS_DIR = PROJECT_ROOT / "logs"
AUDIT_JSON_PATH = LOGS_DIR / "audit.json"
AUDIT_LOG_PATH = LOGS_DIR / "audit.log"


def _build_audit_logger() -> logging.Logger:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("agent_system.audit")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.FileHandler(AUDIT_LOG_PATH, encoding="utf-8")
        formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


class AuditLogger:
    """Persist structured audit entries and append a human-readable log line."""

    def __init__(self) -> None:
        self.logger = _build_audit_logger()

    def record(
        self,
        request_id: UUID,
        request: AskRequest,
        ai_decision: AIDecision,
        policy_result: PolicyResult,
    ) -> str:
        audit_id = uuid4().hex
        entry = AuditRecord(
            audit_id=audit_id,
            request_id=request_id,
            timestamp=datetime.now(UTC),
            input=request,
            ai_decision=ai_decision,
            policy=policy_result,
        )

        records = self._load_records()
        records.append(entry.model_dump(mode="json"))
        AUDIT_JSON_PATH.write_text(json.dumps(records, indent=2), encoding="utf-8")

        self.logger.info(
            "audit_id=%s request_id=%s user_id=%s role=%s policy=%s",
            audit_id,
            request_id,
            request.user_id,
            request.role,
            policy_result.status,
        )
        return audit_id

    def _load_records(self) -> list[dict[str, object]]:
        if not AUDIT_JSON_PATH.exists():
            return []

        raw_text = AUDIT_JSON_PATH.read_text(encoding="utf-8").strip()
        if not raw_text:
            return []

        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError:
            return []

        return payload if isinstance(payload, list) else []
