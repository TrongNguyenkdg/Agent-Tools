"""Test doubles: a scripted chat model and deterministic embeddings. No model server is needed."""

import zlib
from types import SimpleNamespace

import numpy as np


def reply(content=None, tool_calls=None, tokens=10):
    """A chat completion with one message, as the OpenAI client returns it."""
    message = SimpleNamespace(content=content, tool_calls=tool_calls)
    return SimpleNamespace(choices=[SimpleNamespace(message=message)],
                           usage=SimpleNamespace(total_tokens=tokens))


def call(name: str, arguments: str, call_id: str = "call-1"):
    """One tool call requested by the model."""
    return SimpleNamespace(id=call_id, function=SimpleNamespace(name=name, arguments=arguments))


class ScriptedCompletions:
    """Returns the scripted replies in order and records every request it received."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.calls: list[dict] = []

    def create(self, model, messages, temperature=0, tools=None, **kwargs):
        # Record what the model received so tests can inspect the prompt and tool history.
        self.calls.append({"messages": messages, "tools": tools})
        if not self.replies:
            raise AssertionError("the model was called more often than the test scripted")
        next_reply = self.replies.pop(0)
        if isinstance(next_reply, Exception):
            raise next_reply
        return reply(content=next_reply) if isinstance(next_reply, str) else next_reply


class ScriptedLLM:
    """Expose the chat interface used by the writer, the verifier and the baseline."""

    def __init__(self, replies):
        self.completions = ScriptedCompletions(replies)
        self.chat = SimpleNamespace(completions=self.completions)


class FakeEmbeddings:
    """Bag-of-words vectors from a stable hash, so similar texts get similar vectors."""

    DIM = 256

    def create(self, model, input):
        # Use a stable hash so the same words map to the same vector dimensions in CI.
        rows = []
        for text in input:
            vector = np.zeros(self.DIM)
            for word in text.lower().split():
                vector[zlib.crc32(word.encode()) % self.DIM] += 1
            rows.append(SimpleNamespace(embedding=vector.tolist()))
        return SimpleNamespace(data=rows)


class FakeClient:
    """Expose only the embedding interface needed by the retriever."""

    embeddings = FakeEmbeddings()
