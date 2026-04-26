"""FastMCP server exposing blackboard tools (and a few math demos).

Run from the CLI:
    python -m mcp_research_collective.entrypoints.run_server

Or wire into Claude Desktop via `claude_desktop_config.json` — see the
README's "Use with Claude Desktop" section.
"""

from __future__ import annotations

import logging
from typing import Any

from mcp.server.fastmcp import FastMCP

from mcp_research_collective.blackboard import Blackboard


logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s",
)
logger = logging.getLogger("mcp-research-collective")


# Single process-wide blackboard. In production you'd back this with
# Postgres / Redis / a file; for the demo, in-memory is enough.
_BLACKBOARD = Blackboard()
mcp = FastMCP("mcp-research-collective")


@mcp.tool()
def blackboard_set(
    key: str,
    value: Any,
    source: str = "mcp-client",
    confidence: float = 0.7,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Publish a belief to the shared blackboard.

    Returns the stored belief as a dict (with timestamp + provenance).
    """
    b = _BLACKBOARD.upsert(
        key=key,
        value=value,
        source=source,
        confidence=confidence,
        tags=tags,
    )
    logger.info("blackboard.set key=%s source=%s", key, source)
    return b.to_dict()


@mcp.tool()
def blackboard_get(key: str) -> dict[str, Any] | None:
    """Read a single belief by key. Returns None if absent or expired."""
    b = _BLACKBOARD.read(key)
    return None if b is None else b.to_dict()


@mcp.tool()
def blackboard_query(
    pattern: str | None = None, tag: str | None = None
) -> list[dict[str, Any]]:
    """Query beliefs by regex pattern (over key or string value) and/or tag."""
    return [b.to_dict() for b in _BLACKBOARD.query(pattern, tag=tag)]


@mcp.tool()
def blackboard_dump() -> dict[str, Any]:
    """Return the full (non-expired) blackboard state."""
    return _BLACKBOARD.dump()


# --- Math demo tools (kept from the original Ex7 simple-server case) ---

@mcp.tool()
def add(a: float, b: float) -> float:
    """Sum two numbers."""
    return a + b


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    return a - b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide a by b. Raises if b == 0."""
    if b == 0:
        raise ValueError("Division by zero is not allowed.")
    return a / b


def serve() -> None:
    """Entry point used by the CLI script and the entrypoints module."""
    logger.info("Starting mcp-research-collective MCP server (STDIO)")
    mcp.run(transport="stdio")
