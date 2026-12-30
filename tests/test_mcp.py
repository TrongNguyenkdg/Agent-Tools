"""Integration: the MCP server runs as a subprocess and answers through the MCP client."""

import asyncio
import json

from mcp import Client

from companion.agent import SERVER, result_text


def run_with_server(fn):
    """Use a real subprocess so the tests cover stdio transport and server startup."""
    async def go():
        async with Client(SERVER) as mcp:
            return await fn(mcp)
    return asyncio.run(go())


def test_server_lists_lecture_and_workshop_tools():
    # Check discovery because the agent builds its tool list from this response.
    async def names(mcp):
        return sorted(t.name for t in (await mcp.list_tools()).tools)

    assert run_with_server(names) == ["get_course", "get_section", "get_slide",
                                      "search_courses", "search_material", "search_questions", "search_regulations"]


def test_bank_search_over_mcp():
    # Check the real server's wire format and the citation a student can follow.
    async def call(mcp):
        return await mcp.call_tool("search_questions", {"query": "Explain mcp"})

    text, error = result_text(run_with_server(call))
    assert not error
    matches = json.loads(text)["result"]
    assert matches[0]["section_id"] == "agents-week-2#slide-4"
    assert "tools, data and prompts" in matches[0]["answer"]


def test_get_section_works_over_mcp():
    # The model needs the passage text, not just the section identifier.
    async def call(mcp):
        return await mcp.call_tool("get_section", {"section_id": "retake-exams#retake-fee"})

    text, is_error = result_text(run_with_server(call))
    assert is_error is False
    assert "free of charge" in text


def test_unknown_section_is_an_error_the_model_can_read():
    # A missing section should point the model back to search.
    async def call(mcp):
        return await mcp.call_tool("get_section", {"section_id": "nope"})

    text, is_error = result_text(run_with_server(call))
    assert is_error is True
    assert "search_regulations" in text


def test_wrong_argument_name_is_reported_as_an_error():
    # Verify the schema rejects a bad argument before the server runs the lookup.
    async def call(mcp):
        return await mcp.call_tool("get_section", {"id": "retake-exams#retake-fee"})

    _, is_error = result_text(run_with_server(call))
    assert is_error is True
