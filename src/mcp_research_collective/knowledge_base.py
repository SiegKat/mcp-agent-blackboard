"""Loads JSON knowledge files from the `kb/` directory.

Each file represents a single topic the ResearchAgent can answer about.
File schema (one JSON document per topic):

    {
      "key": "<topic id, dotted>",
      "what": ["fact 1", "fact 2", ...],
      "why":  ["fact 1", "fact 2", ...],
      "how":  ["fact 1", "fact 2", ...]
    }

Adding a new topic = drop a new JSON file in `kb/`. No code changes.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


KB_DIR = Path(__file__).parent / "kb"


def load_kb(kb_dir: Path = KB_DIR) -> dict[str, dict[str, Any]]:
    """Return `{key: {what, why, how}}` for every JSON file in `kb_dir`."""
    out: dict[str, dict[str, Any]] = {}
    for path in sorted(kb_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        key = data.get("key") or path.stem
        out[key] = {
            "what": data.get("what", []),
            "why": data.get("why", []),
            "how": data.get("how", []),
        }
    return out
