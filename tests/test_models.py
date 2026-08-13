from context_engineering import ContextItem, Provenance, estimate_tokens


def test_estimate_tokens_never_returns_zero() -> None:
    assert estimate_tokens("") == 1


def test_explicit_token_estimate_takes_precedence() -> None:
    candidate = ContextItem(
        id="known-cost",
        content="content",
        provenance=Provenance(source="test"),
        estimated_tokens=42,
    )

    assert candidate.token_cost == 42
