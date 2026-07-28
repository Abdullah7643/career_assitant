from abc import ABC, abstractmethod


class LLMProvider(ABC):

    @abstractmethod
    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_new_tokens: int = 512,
        enable_thinking: bool = False,
    ) -> str:
        """
        Send chat messages to an LLM and return the generated text.
        """
        raise NotImplementedError