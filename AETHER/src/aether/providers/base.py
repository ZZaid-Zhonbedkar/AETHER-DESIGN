from dataclasses import dataclass
from typing import Protocol


@dataclass
class ProviderResponse:
    content: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0


class AIProvider(Protocol):
    def complete(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> ProviderResponse:
        ...