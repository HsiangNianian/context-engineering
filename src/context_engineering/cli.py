"""Command-line interface for context assembly and model calls."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from pydantic import TypeAdapter, ValidationError

from context_engineering.assembler import ContextAssembler, ContextBudgetError
from context_engineering.llm import OpenAIContextClient
from context_engineering.models import ContextItem
from context_engineering.settings import Settings


def _load_items(path: Path) -> list[ContextItem]:
    payload: Any = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, dict):
        payload = payload.get("items")
    return TypeAdapter(list[ContextItem]).validate_python(payload)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="context-engineering",
        description="Assemble provenance-aware context under a token budget.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    for name in ("assemble", "ask"):
        command = subparsers.add_parser(name)
        command.add_argument("input", type=Path, help="JSON file containing context items")
        command.add_argument("--query", required=True, help="Question the context should support")
        command.add_argument("--budget", required=True, type=int, help="Context token budget")

    subparsers.choices["assemble"].add_argument(
        "--output",
        type=Path,
        help="Write the bundle JSON to a file instead of stdout",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        items = _load_items(args.input)
        bundle = ContextAssembler().assemble(
            items,
            token_budget=args.budget,
            query=args.query,
        )
        if args.command == "assemble":
            output = bundle.model_dump_json(indent=2)
            if args.output:
                args.output.write_text(f"{output}\n", encoding="utf-8")
            else:
                print(output)
            return

        print(OpenAIContextClient(Settings()).answer(bundle))
    except (
        OSError,
        json.JSONDecodeError,
        ValidationError,
        ValueError,
        ContextBudgetError,
    ) as error:
        parser.error(str(error))
