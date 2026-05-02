"""CLI entry point for sending requests through the shared workflow."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.schemas import AskRequest
from app.core.workflow import process_request


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Submit a regulated AI request to the sandboxed simulator."
    )
    parser.add_argument("--user-id", default="u1", help="User identifier for the request.")
    parser.add_argument(
        "--role",
        required=True,
        choices=["viewer", "advisor", "admin"],
        help="Role assigned to the requesting user.",
    )
    parser.add_argument("--query", required=True, help="Natural-language request to process.")
    return parser


def main() -> None:
    """Parse CLI input and print the structured workflow response."""
    args = build_parser().parse_args()
    request = AskRequest(user_id=args.user_id, role=args.role, query=args.query)
    response = process_request(request)
    print(json.dumps(response.model_dump(mode="json"), indent=2))


if __name__ == "__main__":
    main()
