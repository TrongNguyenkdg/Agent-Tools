"""One place to configure the models. Every provider speaks the OpenAI-compatible API,
so switching provider means changing .env, never the code."""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
API_KEY = os.getenv("LLM_API_KEY", "ollama")
MODEL = os.getenv("LLM_MODEL", "qwen3:8b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
# qwen3 skips its reasoning step when this is in the prompt: much faster on a CPU.
NO_THINK = " /no_think"


def get_client() -> OpenAI:
    return OpenAI(base_url=BASE_URL, api_key=API_KEY, timeout=120)
