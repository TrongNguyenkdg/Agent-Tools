"""The companion's knowledge as an MCP server. Any MCP host can use it. Our agent starts it over
stdio, through the MCP client in companion/agent.py.

The MCP Inspector shows the tools in a browser (it needs Node.js):

    npx @modelcontextprotocol/inspector uv run --locked python -m companion.mcp_server
"""

import json
from functools import wraps

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError as MCPToolError
from mcp.types import CallToolResult, TextContent

from companion import tools
from companion.contracts import Slide
from companion.tools import ToolError

mcp = MCPServer(
    "course-companion",
    instructions="Read-only search of the DAI6 lecture slides and saved practice questions.",
    # The agent starts this server in the student's terminal. Without this line every search
    # prints a log message between the steps.
    log_level="WARNING",
)


def expose(function):
    """Register a tool. A ToolError becomes an MCP tool error, so the model sees the message."""

    @wraps(function)
    def wrapper(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except ToolError as err:
            raise MCPToolError(str(err)) from err

    return mcp.tool()(wrapper)


def search_result(slides: list[Slide], tokens: int | None) -> CallToolResult:
    """Pack the slides for the model and put the token count where only our code reads it."""
    payload = {"result": [slide.model_dump() for slide in slides]}
    return CallToolResult(
        content=[TextContent(type="text", text=json.dumps(payload, ensure_ascii=False))],
        structured_content=payload,
        meta={"embedding_tokens": tokens},
    )


@mcp.tool()
def search_material(query: str, k: int = tools.SLIDES_PER_SEARCH) -> CallToolResult:
    """Find DAI6 lecture slides by topic. Each result includes a slide ID and its text."""
    try:
        slides = tools.search_material(query, k)
    except ToolError as err:
        # An empty query or a missing lecture folder fails before the first embedding call.
        return CallToolResult(content=[TextContent(type="text", text=str(err))],
                              is_error=True, meta={"embedding_tokens": 0})
    return search_result(slides, tools.lecture_retriever().embedding_tokens)


# These two tools need no token count, so the wrapper above is enough.
get_slide = expose(tools.get_slide)
search_questions = expose(tools.search_questions)


if __name__ == "__main__":
    mcp.run()  # stdio transport: the agent starts this module as a subprocess
