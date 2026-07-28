from app.core.config import (
    LLM_PROVIDER,
    OLLAMA_MODEL,
    QWEN_API_KEY,
    QWEN_API_URL,
)

from app.services.llm.base import LLMProvider
from app.services.llm.ollama_provider import OllamaProvider
from app.services.llm.remote_qwen_provider import RemoteQwenProvider


def create_llm_provider() -> LLMProvider:

    if LLM_PROVIDER == "ollama":
        return OllamaProvider(
            model_name=OLLAMA_MODEL,
        )

    if LLM_PROVIDER == "remote_qwen":
        if not QWEN_API_URL:
            raise ValueError(
                "QWEN_API_URL is required when "
                "LLM_PROVIDER=remote_qwen"
            )

        if not QWEN_API_KEY:
            raise ValueError(
                "QWEN_API_KEY is required when "
                "LLM_PROVIDER=remote_qwen"
            )

        return RemoteQwenProvider(
            base_url=QWEN_API_URL,
            api_key=QWEN_API_KEY,
        )

    raise ValueError(
        f"Unsupported LLM provider: {LLM_PROVIDER}"
    )


llm_provider = create_llm_provider()