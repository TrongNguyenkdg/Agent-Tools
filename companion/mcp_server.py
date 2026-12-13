"""The companion's knowledge as an MCP server. Any MCP host can use it; our agent reaches it
through the MCP client in companion/agent.py.

Run: uv run mcp dev companion/mcp_server.py   (MCP Inspector)
     uv run python -m companion.mcp_server    (stdio, started by the agent)
"""

from functools import wraps

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError as MCPToolError

from companion import tools
from companion.campus import ToolError

mcp = MCPServer(
    "scheldt-companion",
    instructions="Study regulations and course catalogue of the fictional Scheldt Polytechnic. Read-only.",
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


search_regulations = expose(tools.search_regulations)
get_section = expose(tools.get_section)
search_courses = expose(tools.search_courses)
get_course = expose(tools.get_course)


if __name__ == "__main__":
    mcp.run()  # stdio transport: the agent starts this module as a subprocess
