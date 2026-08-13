from context_engineering import (
    ContextAssembler,
    ContextBudgetError,
    ContextItem,
    ExclusionReason,
    Provenance,
)


def item(
    item_id: str,
    *,
    content: str | None = None,
    tokens: int = 10,
    priority: int = 50,
    relevance: float = 0.5,
    required: bool = False,
) -> ContextItem:
    return ContextItem(
        id=item_id,
        content=content or item_id,
        estimated_tokens=tokens,
        priority=priority,
        relevance=relevance,
        required=required,
        provenance=Provenance(source="test"),
    )


def test_assemble_prioritises_required_then_ranked_items() -> None:
    bundle = ContextAssembler().assemble(
        [
            item("low", priority=10),
            item("required", priority=0, required=True),
            item("high", priority=90),
        ],
        token_budget=20,
        query="What matters?",
    )

    assert [candidate.id for candidate in bundle.items] == ["required", "high"]
    assert bundle.used_tokens == 20
    assert bundle.remaining_tokens == 0
    assert [(entry.item_id, entry.reason) for entry in bundle.excluded] == [
        ("low", ExclusionReason.TOKEN_BUDGET)
    ]


def test_assemble_deduplicates_normalised_content() -> None:
    bundle = ContextAssembler().assemble(
        [
            item("winner", content="Same fact", priority=90),
            item("duplicate", content=" same   FACT ", priority=10),
        ],
        token_budget=20,
    )

    assert [candidate.id for candidate in bundle.items] == ["winner"]
    assert [(entry.item_id, entry.reason) for entry in bundle.excluded] == [
        ("duplicate", ExclusionReason.DUPLICATE)
    ]


def test_required_context_must_fit() -> None:
    try:
        ContextAssembler().assemble(
            [item("required", tokens=11, required=True)],
            token_budget=10,
        )
    except ContextBudgetError as error:
        assert "required context needs 11 tokens" in str(error)
    else:
        raise AssertionError("expected ContextBudgetError")
