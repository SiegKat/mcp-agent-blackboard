"""In-process MCP-style connector.

In a real deployment the orchestrator would talk to the FastMCP server
over STDIO. This connector exposes the same surface (set/get/query) but
calls the local Blackboard directly — useful for fast, deterministic
testing and notebook demos.
"""

from __future__ import annotations

from typing import Any

from mcp_research_collective.blackboard import Blackboard


class MCPConnector:
    def __init__(self, blackboard: Blackboard) -> None:
        self.blackboard = blackboard

    def call(self, tool: str, **kwargs: Any) -> Any:
        if tool == "blackboard.set":
            b = self.blackboard.upsert(
                key=kwargs["key"],
                value=kwargs["value"],
                source=kwargs.get("source", "mcp-client"),
                confidence=kwargs.get("confidence", 0.7),
                ttl=kwargs.get("ttl"),
                tags=kwargs.get("tags"),
                provenance=kwargs.get("provenance"),
            )
            return {"ok": True, "belief": b.to_dict()}

        if tool == "blackboard.get":
            b = self.blackboard.read(kwargs["key"])
            return None if b is None else b.to_dict()

        if tool == "blackboard.query":
            results = self.blackboard.query(
                kwargs.get("pattern"), tag=kwargs.get("tag")
            )
            return [b.to_dict() for b in results]

        raise NotImplementedError(f"Unknown tool: {tool}")
