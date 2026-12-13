"""Integration: the MCP server runs as a subprocess and answers through the MCP client."""

import asyncio

from mcp import Client

from companion.agent import SERVER, result_text


def run_with_server(fn):
    async def go():
        async with Client(SERVER) as mcp:
            return await fn(mcp)
    return asyncio.run(go())


def test_server_lists_the_four_tools():
    async def names(mcp):
        return sorted(t.name for t in (await mcp.list_tools()).tools)

    assert run_with_server(names) == ["get_course", "get_section", "search_courses", "search_regulations"]


def test_get_section_works_over_mcp():
    async def call(mcp):
        return await mcp.call_tool("get_section", {"section_id": "retake-exams#retake-fee"})

    text, is_error = result_text(run_with_server(call))
    assert is_error is False
    assert "free of charge" in text


def test_unknown_section_is_an_error_the_model_can_read():
    async def call(mcp):
        return await mcp.call_tool("get_section", {"section_id": "nope"})

    text, is_error = result_text(run_with_server(call))
    assert is_error is True
    assert "search_regulations" in text


def test_wrong_argument_name_is_reported_as_an_error():
    async def call(mcp):
        return await mcp.call_tool("get_section", {"id": "retake-exams#retake-fee"})

    _, is_error = result_text(run_with_server(call))
    assert is_error is True
