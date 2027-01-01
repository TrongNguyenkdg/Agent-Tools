"""Integration: the MCP server runs as a subprocess and answers through the MCP client."""

import asyncio
import json

from mcp import Client

from companion.agent import SERVER, result_text


def run_with_server(action):
    """Use a real subprocess so the tests cover stdio transport and server startup."""
    async def go():
        async with Client(SERVER) as mcp_client:
            return await action(mcp_client)
    return asyncio.run(go())


def test_server_lists_the_three_course_tools():
    # Check discovery because the agent builds its tool list from this response.
    async def names(mcp_client):
        return sorted(tool.name for tool in (await mcp_client.list_tools()).tools)

    assert run_with_server(names) == ["get_slide", "search_material", "search_questions"]


def test_bank_search_over_mcp():
    # Check the real server's wire format and the citation a student can follow.
    async def call(mcp_client):
        return await mcp_client.call_tool("search_questions", {"query": "Explain mcp"})

    text, failed = result_text(run_with_server(call))
    assert not failed
    matches = json.loads(text)["result"]
    assert matches[0]["section_id"] == "agents-week-2#slide-4"
    assert "tools, data and prompts" in matches[0]["answer"]


def test_get_slide_works_over_mcp():
    # The model needs the text of the slide, not just its ID.
    async def call(mcp_client):
        return await mcp_client.call_tool("get_slide", {"section_id": "agents-week-2#slide-4"})

    text, failed = result_text(run_with_server(call))
    assert failed is False
    assert "connects AI applications to tools" in text


def test_unknown_slide_is_an_error_the_model_can_read():
    # A wrong slide ID should point the model back to search.
    async def call(mcp_client):
        return await mcp_client.call_tool("get_slide", {"section_id": "nope"})

    text, failed = result_text(run_with_server(call))
    assert failed is True
    assert "search_material" in text


def test_wrong_argument_name_is_reported_as_an_error():
    # Verify the schema rejects a bad argument before the server runs the lookup.
    async def call(mcp_client):
        return await mcp_client.call_tool("get_slide", {"id": "agents-week-2#slide-4"})

    _, failed = result_text(run_with_server(call))
    assert failed is True
