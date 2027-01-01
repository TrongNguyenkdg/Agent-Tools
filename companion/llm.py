"""One place for the model settings and for reading a model's JSON reply. Every provider speaks
the OpenAI-compatible API, so switching provider means changing .env, never the code."""

import json
import os
import re

from dotenv import load_dotenv
from openai import OpenAI

# Load local settings once so the writer and MCP server use the same provider.
load_dotenv()

BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
API_KEY = os.getenv("LLM_API_KEY", "ollama")
MODEL = os.getenv("LLM_MODEL", "qwen3:8b")
# JUDGE_MODEL can name another model, because the same model can repeat the writer's mistake.
JUDGE_MODEL = os.getenv("JUDGE_MODEL", MODEL)
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")


def chat_options(model: str) -> dict:
    """Keep the same generation settings for the agent and the baseline."""
    # Ollama supports a direct switch for Qwen3. With the older /no_think suffix the model
    # still wrote hundreds of reasoning tokens on our computer.
    if model.startswith("qwen3:"):
        return {"reasoning_effort": "none"}
    return {}


def get_client() -> OpenAI:
    """Use the configured endpoint and a timeout to bound each model request."""
    return OpenAI(base_url=BASE_URL, api_key=API_KEY, timeout=120)


def parse_json(text: str | None) -> dict | None:
    """Models often wrap JSON in prose. Take the first {...} block, or give up."""
    match = re.search(r"\{.*\}", text or "", re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None
