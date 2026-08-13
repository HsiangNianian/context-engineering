"""Deterministic context selection under a token budget."""

from __future__ import annotations

from collections.abc import Iterable

from context_engineering.models import (
    ContextBundle,
    ContextItem,
    ExcludedItem,
    ExclusionReason,
)


class ContextBudgetError(ValueError):
    """Raised when required context alone exceeds the available budget."""


def _rank(item: ContextItem) -> tuple[int, int, float, str]:
    return (-int(item.required), -item.priority, -item.relevance, item.id)


def _normalise(content: str) -> str:
    return " ".join(content.split()).casefold()


class ContextAssembler:
    """Deduplicate, rank, and select context with an auditable result."""

    def assemble(
        self,
        items: Iterable[ContextItem],
        *,
        token_budget: int,
        query: str = "",
    ) -> ContextBundle:
        if token_budget <= 0:
            raise ValueError("token_budget must be greater than zero")

        candidates = list(items)
        unique: dict[str, ContextItem] = {}
        excluded: list[ExcludedItem] = []

        for item in sorted(candidates, key=_rank):
            fingerprint = _normalise(item.content)
            if fingerprint in unique:
                excluded.append(
                    ExcludedItem(
                        item_id=item.id,
                        reason=ExclusionReason.DUPLICATE,
                        token_cost=item.token_cost,
                    )
                )
                continue
            unique[fingerprint] = item

        ranked = sorted(unique.values(), key=_rank)
        required_cost = sum(item.token_cost for item in ranked if item.required)
        if required_cost > token_budget:
            raise ContextBudgetError(
                f"required context needs {required_cost} tokens, but budget is {token_budget}"
            )

        selected: list[ContextItem] = []
        used = 0
        for item in ranked:
            if used + item.token_cost <= token_budget:
                selected.append(item)
                used += item.token_cost
            else:
                excluded.append(
                    ExcludedItem(
                        item_id=item.id,
                        reason=ExclusionReason.TOKEN_BUDGET,
                        token_cost=item.token_cost,
                    )
                )

        return ContextBundle(
            query=query,
            token_budget=token_budget,
            items=selected,
            excluded=excluded,
        )
