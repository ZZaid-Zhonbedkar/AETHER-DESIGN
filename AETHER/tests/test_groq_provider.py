from types import SimpleNamespace

import pytest

from aether.providers import GroqProvider


class FakeGroqClient:
    def __init__(self):
        self.chat = SimpleNamespace(
            completions=SimpleNamespace(create=self.create)
        )

    def create(self, **kwargs):
        self.kwargs = kwargs

        return SimpleNamespace(
            model="test-model",
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content="AETHER online.")
                )
            ],
            usage=SimpleNamespace(
                prompt_tokens=10,
                completion_tokens=5,
            ),
        )


def test_provider_accepts_individual_api_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    client = FakeGroqClient()

    provider = GroqProvider(
        api_key="individual-test-key",
        model="test-model",
        client=client,
    )

    assert provider.model == "test-model"


def test_provider_rejects_missing_api_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(ValueError, match="API key missing"):
        GroqProvider(model="test-model")


def test_provider_returns_response(tmp_path, monkeypatch):
    monkeypatch.setenv("AETHER_CONFIG_DIR", str(tmp_path))

    client = FakeGroqClient()

    provider = GroqProvider(
        api_key="test-key",
        model="test-model",
        client=client,
    )

    result = provider.complete([
        {"role": "user", "content": "Hello"}
    ])

    assert result.content == "AETHER online."
    assert result.model == "test-model"
    assert result.prompt_tokens == 10
    assert result.completion_tokens == 5


def test_provider_rejects_empty_messages():
    provider = GroqProvider(
        api_key="test-key",
        model="test-model",
        client=FakeGroqClient(),
    )

    with pytest.raises(ValueError, match="cannot be empty"):
        provider.complete([])