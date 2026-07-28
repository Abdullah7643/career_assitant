from ollama import chat

from app.services.llm.base import LLMProvider


class OllamaProvider(LLMProvider):

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_new_tokens: int = 512,
        enable_thinking: bool = False,
    ) -> str:
        response = chat(
            model=self.model_name,
            messages=messages,
            options={
                "temperature": temperature,
                "num_predict": max_new_tokens,
            },
        )

        return response.message.content