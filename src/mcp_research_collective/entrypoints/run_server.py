"""Run the MCP server over STDIO.

Usage:
    python -m mcp_research_collective.entrypoints.run_server
"""

from __future__ import annotations

from mcp_research_collective.mcp_server import serve


if __name__ == "__main__":
    serve()
