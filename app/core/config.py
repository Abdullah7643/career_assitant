import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "ollama",
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "gemma3:4b",
)

QWEN_API_URL = os.getenv(
    "QWEN_API_URL",
)

QWEN_API_KEY = os.getenv(
    "QWEN_API_KEY",
)