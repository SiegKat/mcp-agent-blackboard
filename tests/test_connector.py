import pytest

from mcp_research_collective.blackboard import Blackboard
from mcp_research_collective.connector import MCPConnector


def test_set_then_get_roundtrip():
    bb = Blackboard()
    mcp = MCPConnector(bb)
    mcp.call("blackboard.set", key="k", value="v", source="agent")
    got = mcp.call("blackboard.get", key="k")
    assert got["value"] == "v"
    assert got["source"] == "agent"


def test_get_missing_returns_none():
    mcp = MCPConnector(Blackboard())
    assert mcp.call("blackboard.get", key="absent") is None


def test_query_returns_list_of_dicts():
    bb = Blackboard()
    mcp = MCPConnector(bb)
    mcp.call("blackboard.set", key="x.1", value="alpha", source="a", tags=["t"])
    mcp.call("blackboard.set", key="x.2", value="beta",  source="a", tags=["t"])
    out = mcp.call("blackboard.query", pattern=r"^x\.", tag="t")
    assert isinstance(out, list)
    assert len(out) == 2
    assert all(isinstance(b, dict) for b in out)


def test_unknown_tool_raises():
    mcp = MCPConnector(Blackboard())
    with pytest.raises(NotImplementedError):
        mcp.call("blackboard.delete", key="k")
