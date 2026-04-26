"""Specialized agents that share state via the blackboard.

- PlannerAgent decomposes the user prompt into research subtasks.
- ResearchAgent fetches facts from the knowledge base for each subtask.
- ReasonerAgent reads the published beliefs and synthesizes a final answer.

Each agent only knows about the connector — never about the other agents.
That decoupling is the point of the blackboard pattern.
"""

from __future__ import annotations

import re
from typing import Any, Iterable, Optional

from mcp_research_collective.connector import MCPConnector
from mcp_research_collective.knowledge_base import load_kb


WHY_RE = re.compile(r"why|benefit|advantage", re.I)
HOW_RE = re.compile(r"how|implement|build|design", re.I)


class Agent:
    def __init__(self, name: str, mcp: MCPConnector) -> None:
        self.name = name
        self.mcp = mcp

    def say(self, key: str, value: Any, **kw: Any) -> None:
        self.mcp.call("blackboard.set", key=key, value=value, source=self.name, **kw)

    def recall(self, key: str) -> Optional[dict]:
        return self.mcp.call("blackboard.get", key=key)

    def query(
        self, pattern: Optional[str] = None, tag: Optional[str] = None
    ) -> list[dict]:
        return self.mcp.call("blackboard.query", pattern=pattern, tag=tag)


class PlannerAgent(Agent):
    def plan(self, user_prompt: str) -> list[str]:
        wants_why = WHY_RE.search(user_prompt) is not None
        wants_how = HOW_RE.search(user_prompt) is not None
        tasks = ["define.what"]
        if wants_why:
            tasks.append("explain.why")
        if wants_how:
            tasks.append("explain.how")
        self.say("task.list", tasks, tags=["task"])
        return tasks


class ResearchAgent(Agent):
    def __init__(self, name: str, mcp: MCPConnector, *, topic_key: str) -> None:
        super().__init__(name, mcp)
        self.topic_key = topic_key
        self._kb = load_kb()

    def research(self, tasks: list[str]) -> None:
        doc = self._kb.get(self.topic_key, {})
        if "define.what" in tasks and doc.get("what"):
            self.say("belief.what", doc["what"], tags=["what"])
        if "explain.why" in tasks and doc.get("why"):
            self.say("belief.why", doc["why"], tags=["why"])
        if "explain.how" in tasks and doc.get("how"):
            self.say("belief.how", doc["how"], tags=["how"])


class ReasonerAgent(Agent):
    def synthesize(self) -> str:
        what = (self.recall("belief.what") or {"value": []}).get("value", [])
        why = (self.recall("belief.why") or {"value": []}).get("value", [])
        how = (self.recall("belief.how") or {"value": []}).get("value", [])

        def bullets(items: Iterable[str]) -> str:
            return "\n".join(f"- {s}" for s in items) if items else "_(no findings)_"

        sections: list[str] = ["# Synthesized Answer\n"]
        sections.append(f"**What it is**\n{bullets(what)}\n")
        if why:
            sections.append(f"**Why it matters**\n{bullets(why)}\n")
        if how:
            sections.append(f"**How it works**\n{bullets(how)}\n")

        answer = "\n".join(sections).strip()
        self.say("answer.v1", answer, tags=["final"])
        return answer
