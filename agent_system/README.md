# Policy-Governed AI Agent System

Production-style prototype for a sandboxed financial workflow simulator. The MVP is designed to feel like regulated AI infrastructure: every request is transformed into structured JSON, evaluated by policy, and written to an audit trail before any future execution layer is allowed to run.

## Day 1 Scope

- FastAPI API with `/health` and `/ask`
- Shared request workflow used by both the API and CLI
- Deterministic mock AI decision layer in place of the live Grok call
- Policy engine that can approve, deny, or modify requests
- JSON audit trail stored in `logs/audit.json`
- Mock portfolio data stored in `app/data/portfolio.json`

## Project Layout

```text
agent_system/
├── app/
│   ├── api/
│   │   └── routes.py
│   ├── core/
│   │   ├── audit.py
│   │   ├── executor.py
│   │   ├── llm.py
│   │   ├── policy.py
│   │   ├── schemas.py
│   │   └── workflow.py
│   ├── data/
│   │   └── portfolio.json
│   ├── cli.py
│   └── main.py
├── logs/
│   ├── audit.json
│   └── audit.log
├── tests/
├── requirements.txt
└── README.md
```

## API Contract

### `POST /ask`

Request body:

```json
{
  "user_id": "u1",
  "role": "advisor",
  "query": "simulate reallocating 10% bonds"
}
```

Response body:

```json
{
  "request_id": "uuid",
  "ai_decision": {
    "intent": "simulate",
    "action": "simulate_reallocate_portfolio",
    "parameters": {
      "allocation_change_pct": 10.0
    },
    "risk_level": "medium",
    "confidence": 0.9
  },
  "policy_decision": "modified",
  "message": "Action rewritten to a sandbox-only simulation command.",
  "audit_id": "string"
}
```

### `GET /health`

Returns:

```json
{
  "status": "ok",
  "service": "policy-governed-ai-agent-system"
}
```

## Local Usage

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the API from the `agent_system` folder:

```bash
uvicorn app.main:app --reload
```

Run the CLI from the `agent_system` folder:

```bash
python app/cli.py --role advisor --query "simulate reallocating 10% bonds"
```

## Policy Rules Included

- `viewer` can only submit analysis requests
- `withdraw` actions are always denied
- `high` risk requests require `admin`
- simulation actions are rewritten into sandbox-only actions

## Day 2 Preparation

The codebase already isolates the AI, policy, and audit layers so a live Grok integration can slot into `app/core/llm.py` without changing the API or CLI contracts.

## Day 3 Preparation

`app/core/executor.py` is intentionally a placeholder for the future sandbox execution engine.
