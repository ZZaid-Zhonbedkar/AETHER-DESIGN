import os

from groq import Groq

from aether.config import load_config
from aether.providers.base import ProviderResponse


class GroqProvider:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        client=None,
    ):
        # Explicit key takes priority. This supports individual agent keys.
        resolved_key = api_key or os.getenv("GROQ_API_KEY")

        if client is None and not resolved_key:
            raise ValueError(
                "Groq API key missing. Set GROQ_API_KEY or provide api_key."
            )

        self._client = client or Groq(api_key=resolved_key)

        config = load_config()

        self.model = (
            model
            or os.getenv("GROQ_MODEL")
            or config.get("provider", {}).get("default_model")
            or None
        )

    def complete(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> ProviderResponse:

        if not self.model:
            raise ValueError(
                "No Groq model configured. Set GROQ_MODEL or "
                "provider.default_model in aether.toml."
            )

        if not messages:
            raise ValueError("Messages cannot be empty.")

        for message in messages:
            if (
                not isinstance(message, dict)
                or not isinstance(message.get("role"), str)
                or not isinstance(message.get("content"), str)
            ):
                raise ValueError(
                    "Each message must contain string role and content fields."
                )

        if not 0 <= temperature <= 2:
            raise ValueError("Temperature must be between 0 and 2.")

        if max_tokens < 1:
            raise ValueError("max_tokens must be greater than zero.")

        response = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        choice = response.choices[0]
        usage = response.usage

        return ProviderResponse(
            content=choice.message.content or "",
            model=response.model,
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
        )