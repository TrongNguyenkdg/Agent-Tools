"""The companion's knowledge as an MCP server. Any MCP host can use it; our agent reaches it
through the MCP client in companion/agent.py.

Run: uv run mcp dev companion/mcp_server.py   (MCP Inspector)
     uv run python -m companion.mcp_server    (stdio, started by the agent)
"""

import json
from functools import wraps

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError as MCPToolError
from mcp.types import CallToolResult, TextContent

from companion import tools
from companion.campus import ToolError
from companion.contracts import SectionHit

mcp = MCPServer(
    "scheldt-companion",
    instructions="Read-only search of DAI6 slides, saved questions and fictional workshop data.",
)


def expose(fn):
    """Register a tool. A ToolError becomes an MCP tool error, so the model sees the message."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except ToolError as err:
            raise MCPToolError(str(err)) from err

    return mcp.tool()(wrapper)


@mcp.tool()
def search_regulations(query: str, k: int = 4) -> CallToolResult:
    """Find full regulation sections by topic. Each result includes its ID and source text."""
    # Keep accounting in MCP metadata so the model sees only the validated search results.
    try:
        hits = tools.search_regulations(query, k)
    except ToolError as exc:
        # The tool rejects blank queries before calling the embedding provider.
        return CallToolResult(content=[TextContent(type="text", text=str(exc))],
                              is_error=True, meta={"embedding_tokens": 0})
    return search_result(hits, tools.retriever().embedding_tokens)


def search_result(hits: list[SectionHit], tokens: int | None) -> CallToolResult:
    """Return the same search contract for slides and regulations."""
    # The model receives the passages. The evaluator reads usage from metadata.
    payload = {"result": [hit.model_dump() for hit in hits]}
    return CallToolResult(
        content=[TextContent(type="text", text=json.dumps(payload, ensure_ascii=False))],
        structured_content=payload,
        meta={"embedding_tokens": tokens},
    )


@mcp.tool()
def search_material(query: str, k: int = tools.SLIDES_PER_SEARCH) -> CallToolResult:
    """Find DAI6 lecture slides by topic. Each result includes a slide ID and its text."""
    try:
        hits = tools.search_material(query, k)
    except ToolError as exc:
        # Input and missing-corpus errors occur before the first embedding call.
        return CallToolResult(content=[TextContent(type="text", text=str(exc))],
                              is_error=True, meta={"embedding_tokens": 0})
    return search_result(hits, tools.lecture_retriever().embedding_tokens)


# Keep plain lookups on the same error-handling path.
get_slide = expose(tools.get_slide)
search_questions = expose(tools.search_questions)
get_section = expose(tools.get_section)
search_courses = expose(tools.search_courses)
get_course = expose(tools.get_course)


if __name__ == "__main__":
    mcp.run()  # stdio transport: the agent starts this module as a subprocess
