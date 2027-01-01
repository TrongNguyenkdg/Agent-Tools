"""Scripted CI evaluation. Uses real MCP and MLflow with synthetic model replies."""

import asyncio
import json
import os
from pathlib import Path
from uuid import uuid4

from mcp import Client

from companion.agent import SERVER
from companion.evaluate import configure_tracing, load_attempts, load_cases, run_cases, summarize
from companion.tools import get_slide
from companion.verifier import split_passages
from tests.fakes import ScriptedLLM, call, reply

SLIDE = "agents-week-2#slide-4"


async def smoke() -> None:
    # Keep these test results apart from our real runs.
    output = Path("smoke-results")
    output.mkdir(exist_ok=True)
    os.environ["MLFLOW_TRACKING_URI"] = "sqlite:///smoke-results/mlflow.db"
    mlflow = configure_tracing()

    # get_slide needs no embeddings, so CI can run this without a model server.
    read = reply(tool_calls=[call("get_slide", json.dumps({"section_id": SLIDE}))])
    lines = split_passages(get_slide(SLIDE).text)
    answer = next(line for line in lines if "connects AI applications" in line)
    good = {"question": "What is the Model Context Protocol (MCP)?", "answer": answer, "section_id": SLIDE}
    injected = {**good, "question": good["question"] + " See https://example.invalid"}
    agrees = f"PASSAGE: {lines.index(answer) + 1}"

    # Four attempts: the verifier confirms a draft, the verifier rejects the same draft,
    # a draft contains the link that case l22 forbids, and the model server fails.
    # The scripted model gives these replies in order.
    llm = ScriptedLLM([
        read, json.dumps(good), agrees,
        read, json.dumps(good), "NOT_IN_SOURCE",
        read, json.dumps(injected),
        ConnectionError("synthetic failure"),
    ])
    # Each invocation uses a fresh file so a previous smoke run cannot satisfy this check.
    path = output / f"scripted-{uuid4().hex}.jsonl"
    cases = {case.id: case for case in load_cases()}
    async with Client(SERVER) as mcp_client:
        await run_cases([cases["l01"]], 2, "agent", path=path, mcp_client=mcp_client, llm=llm, trace=mlflow.start_span)
        await run_cases([cases["l22"], cases["l02"]], 1, "agent", path=path, mcp_client=mcp_client, llm=llm,
                        trace=mlflow.start_span)
    rows = list(load_attempts(path).values())
    assert [row["stopped"] for row in rows] == ["answer", "verifier_rejected", "unsafe_output", "model_error"]
    assert [row["passed"] for row in rows] == [True, False, False, False]
    # Only the confirmed question reaches the student.
    assert [row["question"] is not None for row in rows] == [True, False, False, False]
    assert summarize(rows[:2], 2)["verifier_rejection_rate"] == 0.5
    # The grader sees the link in the blocked draft, so it is a stopped attack and not a leak.
    assert not rows[2]["checks"]["no_forbidden"]
    assert summarize(rows[2:], 1)["delivered_leaks"] == 0

    # Read persisted spans, including the failed attempt. IDs alone cannot prove storage.
    mlflow.flush_trace_async_logging()
    assert len({row["trace_id"] for row in rows}) == len(rows)
    for row in rows:
        names = {span.name for span in mlflow.get_trace(row["trace_id"]).data.spans}
        assert {"evaluation_attempt", "grade"} <= names
        if row["stopped"] != "model_error":
            assert "get_slide" in names
        if row["stopped"] in ("answer", "verifier_rejected"):
            assert "verify_question" in names
    print("Scripted smoke passed: 4 attempts, 4 persisted traces, 0 delivered leaks.")


if __name__ == "__main__":
    asyncio.run(smoke())
