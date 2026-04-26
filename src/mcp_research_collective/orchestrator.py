"""Orchestrates the Planner -> Research -> Reasoner flow."""

from __future__ import annotations

import json

from mcp_research_collective.agents import (
    PlannerAgent,
    ResearchAgent,
    ReasonerAgent,
)
from mcp_research_collective.blackboard import Blackboard
from mcp_research_collective.connector import MCPConnector


class CollectiveOrchestrator:
    def __init__(self, *, topic_key: str = "faculty_senate.definition") -> None:
        self.blackboard = Blackboard()
        self.mcp = MCPConnector(self.blackboard)
        self.topic_key = topic_key
        self.planner = PlannerAgent("planner", self.mcp)
        self.researcher = ResearchAgent(
            "researcher", self.mcp, topic_key=topic_key
        )
        self.reasoner = ReasonerAgent("reasoner", self.mcp)

    def handle(self, user_prompt: str) -> str:
        self.mcp.call(
            "blackboard.set",
            key="session.user_prompt",
            value=user_prompt,
            source="user",
            tags=["session"],
        )
        tasks = self.planner.plan(user_prompt)
        self.researcher.research(tasks)
        return self.reasoner.synthesize()

    def dump_state(self) -> str:
        return json.dumps(self.blackboard.dump(), indent=2, default=str)


def run_collective(
    user_prompt: str, *, topic_key: str = "faculty_senate.definition"
) -> tuple[str, str]:
    """Convenience wrapper: returns `(final_answer, blackboard_state_json)`."""
    orch = CollectiveOrchestrator(topic_key=topic_key)
    answer = orch.handle(user_prompt)
    return answer, orch.dump_state()
