from types import SimpleNamespace

from context_engineering import ContextBundle, ContextItem, Provenance
from context_engineering.llm import OpenAIContextClient
from context_engineering.settings import Settings


class FakeResponses:
    def __init__(self) -> None:
        self.arguments = None

    def create(self, **kwargs):
        self.arguments = kwargs
        return SimpleNamespace(output_text="grounded answer")


def test_answer_uses_responses_api_and_configured_model() -> None:
    responses = FakeResponses()
    fake_client = SimpleNamespace(responses=responses)
    settings = Settings(
        OPENAI_API_KEY="test-key",
        OPENAI_MODEL="test-model",
        _env_file=None,
    )
    bundle = ContextBundle(
        query="What is the layout?",
        token_budget=20,
        items=[
            ContextItem(
                id="layout",
                content="The package uses a src layout.",
                provenance=Provenance(source="README.md"),
                estimated_tokens=8,
            )
        ],
    )

    answer = OpenAIContextClient(settings, client=fake_client).answer(bundle)

    assert answer == "grounded answer"
    assert responses.arguments["model"] == "test-model"
    assert "The package uses a src layout." in responses.arguments["input"]
