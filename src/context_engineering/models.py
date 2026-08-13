"""Domain models for context candidates and assembled bundles."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from math import ceil
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator


def estimate_tokens(text: str) -> int:
    """Return a deterministic, dependency-free token estimate.

    The prototype uses four UTF-8 bytes per token. It is deliberately an estimate:
    production callers should supply ``estimated_tokens`` from the target model's
    tokenizer when exact accounting matters.
    """

    return max(1, ceil(len(text.encode("utf-8")) / 4))


class ContextKind(StrEnum):
    """The semantic role a context item plays."""

    INSTRUCTION = "instruction"
    MEMORY = "memory"
    DOCUMENT = "document"
    OBSERVATION = "observation"


class Provenance(BaseModel):
    """Where a context item came from and when it was captured."""

    model_config = ConfigDict(extra="forbid")

    source: str = Field(min_length=1)
    uri: str | None = None
    captured_at: datetime | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class ContextItem(BaseModel):
    """A candidate unit of context with ranking and provenance metadata."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    content: str = Field(min_length=1)
    kind: ContextKind = ContextKind.DOCUMENT
    provenance: Provenance
    priority: int = Field(default=50, ge=0, le=100)
    relevance: float = Field(default=0.5, ge=0.0, le=1.0)
    required: bool = False
    estimated_tokens: int | None = Field(default=None, ge=1)

    @computed_field
    @property
    def token_cost(self) -> int:
        """Token cost used by the assembler."""

        return self.estimated_tokens or estimate_tokens(self.content)


class ExclusionReason(StrEnum):
    """Why an item was not selected for a bundle."""

    DUPLICATE = "duplicate"
    TOKEN_BUDGET = "token_budget"


class ExcludedItem(BaseModel):
    """An audit record for an excluded candidate."""

    model_config = ConfigDict(extra="forbid")

    item_id: str
    reason: ExclusionReason
    token_cost: int = Field(ge=1)


class ContextBundle(BaseModel):
    """The selected context plus an audit trail for excluded candidates."""

    model_config = ConfigDict(extra="forbid")

    query: str = ""
    token_budget: int = Field(gt=0)
    items: list[ContextItem]
    excluded: list[ExcludedItem] = Field(default_factory=list)

    @computed_field
    @property
    def used_tokens(self) -> int:
        return sum(item.token_cost for item in self.items)

    @computed_field
    @property
    def remaining_tokens(self) -> int:
        return self.token_budget - self.used_tokens

    @model_validator(mode="after")
    def validate_budget(self) -> ContextBundle:
        if self.used_tokens > self.token_budget:
            msg = f"bundle uses {self.used_tokens} tokens with a budget of {self.token_budget}"
            raise ValueError(msg)
        return self

    def render(self) -> str:
        """Render selected items into a stable, source-labelled context block."""

        sections = []
        for item in self.items:
            header = (
                f"[context id={item.id!r} kind={item.kind.value!r} "
                f"source={item.provenance.source!r}]"
            )
            sections.append(f"{header}\n{item.content.strip()}")
        return "\n\n".join(sections)
