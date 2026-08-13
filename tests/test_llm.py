from types import SimpleNamespace

from openai import OpenAI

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


def test_real_client_uses_configured_base_url() -> None:
    settings = Settings(
        OPENAI_API_KEY="test-key",
        OPENAI_BASEURL="https://gateway.example.test/v1",
        _env_file=None,
    )

    client = OpenAIContextClient(settings)

    assert str(client._client.base_url) == "https://gateway.example.test/v1/"


def test_real_client_keeps_openai_default_when_base_url_is_unset(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_BASEURL", raising=False)
    settings = Settings(OPENAI_API_KEY="test-key", _env_file=None)

    client = OpenAIContextClient(settings)
    default_client = OpenAI(api_key="test-key")

    assert client._client.base_url == default_client.base_url
