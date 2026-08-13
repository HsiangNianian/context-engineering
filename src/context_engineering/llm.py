"""OpenAI Responses API adapter for assembled context."""

from __future__ import annotations

from typing import Any

from openai import OpenAI

from context_engineering.models import ContextBundle
from context_engineering.settings import Settings


class OpenAIContextClient:
    """Submit a context bundle and query through the OpenAI Responses API."""

    def __init__(self, settings: Settings, *, client: Any | None = None) -> None:
        self.settings = settings
        if client is not None:
            self._client = client
            return

        client_options = {"api_key": settings.require_api_key()}
        if settings.openai_base_url is not None:
            client_options["base_url"] = settings.openai_base_url
        self._client = OpenAI(**client_options)

    def answer(self, bundle: ContextBundle) -> str:
        """Return the response text for an assembled bundle."""

        prompt = (
            f"Question:\n{bundle.query.strip()}\n\n"
            f"Assembled context:\n{bundle.render() or '[no context selected]'}"
        )
        response = self._client.responses.create(
            model=self.settings.openai_model,
            instructions=(
                "Answer the question using the supplied context. Preserve uncertainty and "
                "do not invent facts that are absent from the context."
            ),
            input=prompt,
        )
        return response.output_text
